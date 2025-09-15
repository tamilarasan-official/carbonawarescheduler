"""
Carbon Data Service for integrating with carbon intensity APIs
"""
import os
import requests
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import time

logger = logging.getLogger(__name__)

class CarbonDataService:
    """Service for fetching carbon intensity data from various APIs"""
    
    def __init__(self):
        self.electricity_maps_api_key = os.getenv('ELECTRICITY_MAPS_API_KEY')
        self.watttime_api_key = os.getenv('WATTTIME_API_KEY')
        self.watttime_username = os.getenv('WATTTIME_USERNAME')
        self.watttime_password = os.getenv('WATTTIME_PASSWORD')
        
        # API endpoints
        self.electricity_maps_base_url = "https://api.electricitymap.org/v3"
        self.watttime_base_url = "https://api.watttime.org/v2"
        
        # Rate limiting
        self.last_request_time = {}
        self.min_request_interval = 1  # seconds
    
    def _rate_limit(self, api_name: str):
        """Implement rate limiting for API calls"""
        current_time = time.time()
        if api_name in self.last_request_time:
            time_since_last = current_time - self.last_request_time[api_name]
            if time_since_last < self.min_request_interval:
                time.sleep(self.min_request_interval - time_since_last)
        
        self.last_request_time[api_name] = time.time()
    
    def get_carbon_intensity(self, region_name: str) -> Optional[Dict]:
        """Get current carbon intensity for a region"""
        try:
            # Try ElectricityMaps first
            carbon_data = self._get_electricity_maps_data(region_name)
            if carbon_data:
                return carbon_data
            
            # Fallback to WattTime
            carbon_data = self._get_watttime_data(region_name)
            if carbon_data:
                return carbon_data
            
            # Fallback to mock data
            logger.warning(f"Using mock data for region: {region_name}")
            return self._get_mock_data(region_name)
            
        except Exception as e:
            logger.error(f"Error getting carbon intensity for {region_name}: {str(e)}")
            return self._get_mock_data(region_name)
    
    def _get_electricity_maps_data(self, region_name: str) -> Optional[Dict]:
        """Get carbon intensity data from ElectricityMaps API"""
        if not self.electricity_maps_api_key:
            return None
        
        try:
            self._rate_limit('electricity_maps')
            
            # Map region names to ElectricityMaps zone codes
            zone_mapping = {
                'us-east-1': 'US-VA',
                'us-west-2': 'US-OR',
                'us-west-1': 'US-CA',
                'eu-west-1': 'IE',
                'eu-central-1': 'DE',
                'ap-southeast-1': 'SG',
                'ap-northeast-1': 'JP',
                'ca-central-1': 'CA-ON',
                'sa-east-1': 'BR',
                'ap-south-1': 'IN'
            }
            
            zone_code = zone_mapping.get(region_name)
            if not zone_code:
                return None
            
            url = f"{self.electricity_maps_base_url}/carbon-intensity/latest"
            headers = {
                'auth-token': self.electricity_maps_api_key
            }
            params = {
                'zone': zone_code
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'carbon_intensity': data.get('carbonIntensity', 0),
                'renewable_percentage': data.get('renewablePercentage', 0),
                'fossil_percentage': data.get('fossilPercentage', 0),
                'nuclear_percentage': data.get('nuclearPercentage', 0),
                'data_source': 'electricity_maps',
                'confidence_level': 0.9,
                'timestamp': datetime.utcnow()
            }
            
        except Exception as e:
            logger.error(f"Error fetching ElectricityMaps data: {str(e)}")
            return None
    
    def _get_watttime_data(self, region_name: str) -> Optional[Dict]:
        """Get carbon intensity data from WattTime API"""
        if not self.watttime_api_key or not self.watttime_username or not self.watttime_password:
            return None
        
        try:
            self._rate_limit('watttime')
            
            # Map region names to WattTime regions
            region_mapping = {
                'us-east-1': 'PJM',
                'us-west-2': 'BPA',
                'us-west-1': 'CAISO',
                'eu-west-1': 'EIRGRID',
                'eu-central-1': 'ENTSOE',
                'ap-southeast-1': 'SPP',
                'ap-northeast-1': 'JEPX',
                'ca-central-1': 'IESO',
                'sa-east-1': 'ONS',
                'ap-south-1': 'POSOCO'
            }
            
            region_code = region_mapping.get(region_name)
            if not region_code:
                return None
            
            # Get authentication token
            auth_url = f"{self.watttime_base_url}/login/"
            auth_data = {
                'username': self.watttime_username,
                'password': self.watttime_password
            }
            
            auth_response = requests.post(auth_url, data=auth_data, timeout=10)
            auth_response.raise_for_status()
            
            token = auth_response.json().get('token')
            if not token:
                return None
            
            # Get carbon intensity data
            url = f"{self.watttime_base_url}/index/"
            headers = {
                'Authorization': f'Bearer {token}'
            }
            params = {
                'region': region_code
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'carbon_intensity': data.get('moer', 0),  # Marginal Operating Emissions Rate
                'renewable_percentage': data.get('renewable_percentage', 0),
                'fossil_percentage': data.get('fossil_percentage', 0),
                'data_source': 'watttime',
                'confidence_level': 0.8,
                'timestamp': datetime.utcnow()
            }
            
        except Exception as e:
            logger.error(f"Error fetching WattTime data: {str(e)}")
            return None
    
    def _get_mock_data(self, region_name: str) -> Dict:
        """Get mock carbon intensity data for testing"""
        # Mock data based on typical regional carbon intensities
        mock_data = {
            'us-east-1': {'carbon_intensity': 300, 'renewable_percentage': 25},
            'us-west-2': {'carbon_intensity': 150, 'renewable_percentage': 60},
            'us-west-1': {'carbon_intensity': 200, 'renewable_percentage': 45},
            'eu-west-1': {'carbon_intensity': 250, 'renewable_percentage': 40},
            'eu-central-1': {'carbon_intensity': 400, 'renewable_percentage': 30},
            'ap-southeast-1': {'carbon_intensity': 500, 'renewable_percentage': 15},
            'ap-northeast-1': {'carbon_intensity': 450, 'renewable_percentage': 20},
            'ca-central-1': {'carbon_intensity': 100, 'renewable_percentage': 80},
            'sa-east-1': {'carbon_intensity': 350, 'renewable_percentage': 35},
            'ap-south-1': {'carbon_intensity': 600, 'renewable_percentage': 10}
        }
        
        data = mock_data.get(region_name, {'carbon_intensity': 400, 'renewable_percentage': 30})
        
        return {
            'carbon_intensity': data['carbon_intensity'],
            'renewable_percentage': data['renewable_percentage'],
            'fossil_percentage': 100 - data['renewable_percentage'],
            'nuclear_percentage': 0,
            'data_source': 'mock',
            'confidence_level': 0.5,
            'timestamp': datetime.utcnow()
        }
    
    def get_carbon_forecast(self, region_name: str, hours: int = 24) -> List[Dict]:
        """Get carbon intensity forecast for a region"""
        try:
            # Try ElectricityMaps forecast
            forecast_data = self._get_electricity_maps_forecast(region_name, hours)
            if forecast_data:
                return forecast_data
            
            # Fallback to WattTime forecast
            forecast_data = self._get_watttime_forecast(region_name, hours)
            if forecast_data:
                return forecast_data
            
            # Fallback to mock forecast
            return self._get_mock_forecast(region_name, hours)
            
        except Exception as e:
            logger.error(f"Error getting carbon forecast for {region_name}: {str(e)}")
            return self._get_mock_forecast(region_name, hours)
    
    def _get_electricity_maps_forecast(self, region_name: str, hours: int) -> Optional[List[Dict]]:
        """Get carbon intensity forecast from ElectricityMaps API"""
        if not self.electricity_maps_api_key:
            return None
        
        try:
            self._rate_limit('electricity_maps')
            
            zone_mapping = {
                'us-east-1': 'US-VA',
                'us-west-2': 'US-OR',
                'us-west-1': 'US-CA',
                'eu-west-1': 'IE',
                'eu-central-1': 'DE',
                'ap-southeast-1': 'SG',
                'ap-northeast-1': 'JP',
                'ca-central-1': 'CA-ON',
                'sa-east-1': 'BR',
                'ap-south-1': 'IN'
            }
            
            zone_code = zone_mapping.get(region_name)
            if not zone_code:
                return None
            
            url = f"{self.electricity_maps_base_url}/carbon-intensity/forecast"
            headers = {
                'auth-token': self.electricity_maps_api_key
            }
            params = {
                'zone': zone_code
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            forecasts = []
            
            for forecast in data.get('forecast', [])[:hours]:
                forecasts.append({
                    'timestamp': forecast.get('datetime'),
                    'carbon_intensity': forecast.get('carbonIntensity', 0),
                    'renewable_percentage': forecast.get('renewablePercentage', 0),
                    'confidence_level': 0.8
                })
            
            return forecasts
            
        except Exception as e:
            logger.error(f"Error fetching ElectricityMaps forecast: {str(e)}")
            return None
    
    def _get_watttime_forecast(self, region_name: str, hours: int) -> Optional[List[Dict]]:
        """Get carbon intensity forecast from WattTime API"""
        if not self.watttime_api_key:
            return None
        
        try:
            self._rate_limit('watttime')
            
            # Similar implementation to current data but for forecast
            # This would require WattTime forecast endpoint
            return None
            
        except Exception as e:
            logger.error(f"Error fetching WattTime forecast: {str(e)}")
            return None
    
    def _get_mock_forecast(self, region_name: str, hours: int) -> List[Dict]:
        """Get mock carbon intensity forecast"""
        current_data = self._get_mock_data(region_name)
        base_intensity = current_data['carbon_intensity']
        base_renewable = current_data['renewable_percentage']
        
        forecasts = []
        for i in range(hours):
            # Simulate daily pattern with some randomness
            hour_of_day = (datetime.utcnow().hour + i) % 24
            
            # Peak hours (8-10 AM, 5-7 PM) have higher carbon intensity
            if 8 <= hour_of_day <= 10 or 17 <= hour_of_day <= 19:
                intensity_multiplier = 1.3
            else:
                intensity_multiplier = 0.8
            
            # Add some randomness
            import random
            random_factor = random.uniform(0.9, 1.1)
            
            predicted_intensity = base_intensity * intensity_multiplier * random_factor
            predicted_renewable = max(0, min(100, base_renewable * random.uniform(0.8, 1.2)))
            
            forecasts.append({
                'timestamp': (datetime.utcnow() + timedelta(hours=i)).isoformat(),
                'carbon_intensity': predicted_intensity,
                'renewable_percentage': predicted_renewable,
                'confidence_level': 0.6
            })
        
        return forecasts
    
    def get_regional_comparison(self, regions: List[str]) -> Dict[str, Dict]:
        """Get carbon intensity comparison for multiple regions"""
        comparison = {}
        
        for region in regions:
            carbon_data = self.get_carbon_intensity(region)
            if carbon_data:
                comparison[region] = carbon_data
        
        return comparison
    
    def get_best_regions(self, regions: List[str], limit: int = 5) -> List[Dict]:
        """Get best regions sorted by carbon intensity"""
        regional_data = self.get_regional_comparison(regions)
        
        # Sort by carbon intensity (lower is better)
        sorted_regions = sorted(
            regional_data.items(),
            key=lambda x: x[1]['carbon_intensity']
        )
        
        return [
            {
                'region': region,
                'carbon_intensity': data['carbon_intensity'],
                'renewable_percentage': data['renewable_percentage'],
                'data_source': data['data_source']
            }
            for region, data in sorted_regions[:limit]
        ]
