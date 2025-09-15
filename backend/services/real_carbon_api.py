#!/usr/bin/env python3
"""
Real Carbon Intensity API Integration
Integrates with ElectricityMaps and WattTime APIs for real carbon data
"""
import os
import requests
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json
from dataclasses import dataclass
import time

logger = logging.getLogger(__name__)

@dataclass
class CarbonData:
    region: str
    intensity: float
    timestamp: str
    source: str
    units: str = "gCO2/kWh"

class ElectricityMapsAPI:
    """ElectricityMaps API Client"""
    
    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token or os.getenv('ELECTRICITYMAPS_API_TOKEN')
        self.base_url = "https://api.electricitymaps.com/v3"
        self.session = requests.Session()
        if self.api_token:
            self.session.headers.update({'auth-token': self.api_token})
    
    def get_carbon_intensity(self, zone: str) -> Optional[CarbonData]:
        """Get current carbon intensity for a zone"""
        try:
            url = f"{self.base_url}/carbon-intensity/latest"
            params = {'zone': zone}
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return CarbonData(
                    region=zone,
                    intensity=data.get('carbonIntensity', 0),
                    timestamp=data.get('datetime', datetime.utcnow().isoformat()),
                    source='ElectricityMaps',
                    units='gCO2/kWh'
                )
            else:
                logger.warning(f"ElectricityMaps API error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error fetching from ElectricityMaps: {e}")
            return None
    
    def get_historical_data(self, zone: str, start_time: str, end_time: str) -> List[CarbonData]:
        """Get historical carbon intensity data"""
        try:
            url = f"{self.base_url}/carbon-intensity/history"
            params = {
                'zone': zone,
                'datetime': start_time
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                history = data.get('history', [])
                
                results = []
                for entry in history:
                    results.append(CarbonData(
                        region=zone,
                        intensity=entry.get('carbonIntensity', 0),
                        timestamp=entry.get('datetime'),
                        source='ElectricityMaps',
                        units='gCO2/kWh'
                    ))
                return results
            else:
                logger.warning(f"ElectricityMaps history API error {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error fetching history from ElectricityMaps: {e}")
            return []

class WattTimeAPI:
    """WattTime API Client"""
    
    def __init__(self, username: Optional[str] = None, password: Optional[str] = None):
        self.username = username or os.getenv('WATTTIME_USERNAME')
        self.password = password or os.getenv('WATTTIME_PASSWORD')
        self.base_url = "https://api.watttime.org"
        self.session = requests.Session()
        self.token = None
        self.token_expires = None
    
    def authenticate(self) -> bool:
        """Authenticate with WattTime API"""
        try:
            if not self.username or not self.password:
                logger.warning("WattTime credentials not provided")
                return False
            
            url = f"{self.base_url}/login"
            response = self.session.get(url, auth=(self.username, self.password), timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.token = data.get('token')
                self.token_expires = datetime.utcnow() + timedelta(minutes=25)  # Tokens expire in 30 min
                self.session.headers.update({'Authorization': f'Bearer {self.token}'})
                logger.info("WattTime authentication successful")
                return True
            else:
                logger.error(f"WattTime authentication failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"WattTime authentication error: {e}")
            return False
    
    def ensure_authenticated(self) -> bool:
        """Ensure we have a valid token"""
        if not self.token or (self.token_expires and datetime.utcnow() >= self.token_expires):
            return self.authenticate()
        return True
    
    def get_region_from_location(self, latitude: float, longitude: float) -> Optional[str]:
        """Get WattTime region from latitude/longitude"""
        try:
            if not self.ensure_authenticated():
                return None
            
            url = f"{self.base_url}/v3/region-from-loc"
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'signal_type': 'co2_moer'
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('region')
            else:
                logger.warning(f"WattTime region lookup error {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting WattTime region: {e}")
            return None
    
    def get_signal_index(self, region: str) -> Optional[CarbonData]:
        """Get current carbon signal index (0-100 percentile)"""
        try:
            if not self.ensure_authenticated():
                return None
            
            url = f"{self.base_url}/v3/signal-index"
            params = {
                'region': region,
                'signal_type': 'co2_moer'
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('data'):
                    entry = data['data'][0]
                    return CarbonData(
                        region=region,
                        intensity=entry.get('value', 0),
                        timestamp=entry.get('point_time'),
                        source='WattTime',
                        units='percentile'
                    )
                return None
            else:
                logger.warning(f"WattTime signal index error {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error fetching WattTime signal: {e}")
            return None
    
    def get_forecast(self, region: str, horizon_hours: int = 24) -> List[CarbonData]:
        """Get carbon intensity forecast"""
        try:
            if not self.ensure_authenticated():
                return []
            
            url = f"{self.base_url}/v3/forecast"
            params = {
                'region': region,
                'signal_type': 'co2_moer',
                'horizon_hours': horizon_hours
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                forecast_data = data.get('data', [])
                
                results = []
                for entry in forecast_data:
                    results.append(CarbonData(
                        region=region,
                        intensity=entry.get('value', 0),
                        timestamp=entry.get('point_time'),
                        source='WattTime',
                        units='lbs_co2_per_mwh'
                    ))
                return results
            else:
                logger.warning(f"WattTime forecast error {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error fetching WattTime forecast: {e}")
            return []

class RealCarbonDataService:
    """Unified service for real carbon intensity data"""
    
    # Cloud region to zone/region mappings
    REGION_MAPPINGS = {
        # AWS regions to ElectricityMaps zones
        'us-east-1': {'em_zone': 'US-VA', 'wt_lat': 38.13, 'wt_lon': -78.45},  # Virginia
        'us-west-2': {'em_zone': 'US-NW-PACW', 'wt_lat': 45.87, 'wt_lon': -119.69},  # Oregon
        'eu-west-1': {'em_zone': 'IE', 'wt_lat': 53.41, 'wt_lon': -8.24},  # Ireland
        'eu-north-1': {'em_zone': 'SE', 'wt_lat': 60.13, 'wt_lon': 18.64},  # Sweden
        'ap-southeast-2': {'em_zone': 'AUS-NSW', 'wt_lat': -33.87, 'wt_lon': 151.21},  # Sydney
        
        # GCP regions
        'us-central1': {'em_zone': 'US-MIDW-MISO', 'wt_lat': 41.26, 'wt_lon': -95.94},  # Iowa
        'europe-west1': {'em_zone': 'BE', 'wt_lat': 50.85, 'wt_lon': 4.35},  # Belgium
        'asia-southeast1': {'em_zone': 'SG', 'wt_lat': 1.35, 'wt_lon': 103.87},  # Singapore
        
        # Azure regions
        'eastus': {'em_zone': 'US-VA', 'wt_lat': 38.13, 'wt_lon': -78.45},  # Virginia
        'westeurope': {'em_zone': 'NL', 'wt_lat': 52.37, 'wt_lon': 4.90},  # Netherlands
    }
    
    def __init__(self):
        self.em_api = ElectricityMapsAPI()
        self.wt_api = WattTimeAPI()
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes
    
    def get_carbon_intensity_all_regions(self) -> Dict[str, CarbonData]:
        """Get carbon intensity for all supported regions"""
        results = {}
        
        for region, mapping in self.REGION_MAPPINGS.items():
            # Try ElectricityMaps first
            carbon_data = self._get_cached_or_fetch(region, 'em')
            
            if not carbon_data:
                # Fallback to WattTime
                carbon_data = self._get_cached_or_fetch(region, 'wt')
            
            if carbon_data:
                results[region] = carbon_data
            else:
                # Use fallback mock data if APIs fail
                results[region] = self._get_fallback_data(region)
        
        return results
    
    def _get_cached_or_fetch(self, region: str, source: str) -> Optional[CarbonData]:
        """Get data from cache or fetch from API"""
        cache_key = f"{region}_{source}"
        now = time.time()
        
        # Check cache
        if cache_key in self.cache:
            cached_data, timestamp = self.cache[cache_key]
            if now - timestamp < self.cache_ttl:
                return cached_data
        
        # Fetch new data
        mapping = self.REGION_MAPPINGS.get(region)
        if not mapping:
            return None
        
        carbon_data = None
        
        if source == 'em' and mapping.get('em_zone'):
            carbon_data = self.em_api.get_carbon_intensity(mapping['em_zone'])
        elif source == 'wt' and mapping.get('wt_lat') and mapping.get('wt_lon'):
            # Get WattTime region first
            wt_region = self.wt_api.get_region_from_location(mapping['wt_lat'], mapping['wt_lon'])
            if wt_region:
                carbon_data = self.wt_api.get_signal_index(wt_region)
                # Convert percentile to approximate gCO2/kWh
                if carbon_data and carbon_data.units == 'percentile':
                    # Simple conversion: 0-100 percentile to 100-600 gCO2/kWh range
                    carbon_data.intensity = 100 + (carbon_data.intensity * 5)
                    carbon_data.units = 'gCO2/kWh'
        
        # Cache the result
        if carbon_data:
            self.cache[cache_key] = (carbon_data, now)
        
        return carbon_data
    
    def _get_fallback_data(self, region: str) -> CarbonData:
        """Fallback mock data when APIs are unavailable"""
        fallback_intensities = {
            'us-east-1': 450,
            'us-west-2': 320,
            'eu-west-1': 280,
            'eu-north-1': 150,
            'ap-southeast-2': 380,
            'us-central1': 400,
            'europe-west1': 250,
            'asia-southeast1': 420,
            'eastus': 450,
            'westeurope': 270,
        }
        
        return CarbonData(
            region=region,
            intensity=fallback_intensities.get(region, 350),
            timestamp=datetime.utcnow().isoformat() + "Z",
            source='Fallback',
            units='gCO2/kWh'
        )
    
    def get_forecast_data(self, region: str, hours: int = 24) -> List[CarbonData]:
        """Get forecast data for a region"""
        mapping = self.REGION_MAPPINGS.get(region)
        if not mapping:
            return []
        
        # Try WattTime forecast first
        if mapping.get('wt_lat') and mapping.get('wt_lon'):
            wt_region = self.wt_api.get_region_from_location(mapping['wt_lat'], mapping['wt_lon'])
            if wt_region:
                forecast = self.wt_api.get_forecast(wt_region, hours)
                if forecast:
                    return forecast
        
        # Fallback to mock forecast
        base_intensity = self._get_fallback_data(region).intensity
        forecast = []
        for i in range(hours):
            future_time = datetime.utcnow() + timedelta(hours=i)
            # Add some variation to the forecast
            variation = (i % 6 - 3) * 20  # ±60 variation
            intensity = max(50, base_intensity + variation)
            
            forecast.append(CarbonData(
                region=region,
                intensity=intensity,
                timestamp=future_time.isoformat() + "Z",
                source='Forecast',
                units='gCO2/kWh'
            ))
        
        return forecast
    
    def get_best_region(self, regions: List[str] = None) -> Tuple[str, float]:
        """Get the region with lowest carbon intensity"""
        if not regions:
            regions = list(self.REGION_MAPPINGS.keys())
        
        carbon_data = self.get_carbon_intensity_all_regions()
        
        best_region = None
        lowest_intensity = float('inf')
        
        for region in regions:
            if region in carbon_data:
                intensity = carbon_data[region].intensity
                if intensity < lowest_intensity:
                    lowest_intensity = intensity
                    best_region = region
        
        return best_region, lowest_intensity

# Global instance
real_carbon_service = RealCarbonDataService()
