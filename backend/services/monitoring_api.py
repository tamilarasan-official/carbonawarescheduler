"""
Monitoring Service for Prometheus integration
"""
import os
import logging
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, generate_latest

logger = logging.getLogger(__name__)

class MonitoringService:
    """Service for monitoring and metrics collection"""
    
    def __init__(self):
        self.prometheus_url = os.getenv('PROMETHEUS_URL', 'http://localhost:9090')
        self.grafana_url = os.getenv('GRAFANA_URL', 'http://localhost:3000')
        self.grafana_api_key = os.getenv('GRAFANA_API_KEY')
        
        # Create custom registry for additional metrics
        self.registry = CollectorRegistry()
        
        # Define custom metrics
        self._setup_metrics()
    
    def _setup_metrics(self):
        """Setup custom Prometheus metrics"""
        # Job scheduling metrics
        self.jobs_scheduled_total = Counter(
            'carbon_scheduler_jobs_scheduled_total',
            'Total number of jobs scheduled',
            ['region', 'provider', 'priority'],
            registry=self.registry
        )
        
        self.jobs_completed_total = Counter(
            'carbon_scheduler_jobs_completed_total',
            'Total number of jobs completed',
            ['region', 'provider', 'status'],
            registry=self.registry
        )
        
        # Carbon metrics
        self.co2_saved_total = Counter(
            'carbon_scheduler_co2_saved_kg_total',
            'Total CO2 saved in kg',
            ['region', 'provider'],
            registry=self.registry
        )
        
        self.carbon_intensity_gauge = Gauge(
            'carbon_scheduler_carbon_intensity_gco2_per_kwh',
            'Current carbon intensity in gCO2/kWh',
            ['region', 'provider'],
            registry=self.registry
        )
        
        # Performance metrics
        self.scheduling_duration = Histogram(
            'carbon_scheduler_scheduling_duration_seconds',
            'Time spent on scheduling decisions',
            ['region'],
            registry=self.registry
        )
        
        self.job_duration = Histogram(
            'carbon_scheduler_job_duration_seconds',
            'Job execution duration',
            ['region', 'provider'],
            registry=self.registry
        )
        
        # Resource utilization
        self.cpu_utilization = Gauge(
            'carbon_scheduler_cpu_utilization_percent',
            'CPU utilization percentage',
            ['region', 'provider'],
            registry=self.registry
        )
        
        self.memory_utilization = Gauge(
            'carbon_scheduler_memory_utilization_percent',
            'Memory utilization percentage',
            ['region', 'provider'],
            registry=self.registry
        )
        
        # Cost metrics
        self.cost_per_hour = Gauge(
            'carbon_scheduler_cost_per_hour_usd',
            'Cost per hour in USD',
            ['region', 'provider'],
            registry=self.registry
        )
        
        self.cost_savings_total = Counter(
            'carbon_scheduler_cost_savings_usd_total',
            'Total cost savings in USD',
            ['region', 'provider'],
            registry=self.registry
        )
        
        # Efficiency metrics
        self.scheduling_efficiency = Gauge(
            'carbon_scheduler_scheduling_efficiency_percent',
            'Scheduling efficiency percentage',
            ['region'],
            registry=self.registry
        )
        
        self.carbon_efficiency = Gauge(
            'carbon_scheduler_carbon_efficiency_percent',
            'Carbon efficiency percentage',
            ['region'],
            registry=self.registry
        )
    
    def record_job_scheduled(self, region: str, provider: str, priority: str):
        """Record a job scheduling event"""
        self.jobs_scheduled_total.labels(
            region=region,
            provider=provider,
            priority=priority
        ).inc()
    
    def record_job_completed(self, region: str, provider: str, status: str):
        """Record a job completion event"""
        self.jobs_completed_total.labels(
            region=region,
            provider=provider,
            status=status
        ).inc()
    
    def record_co2_saved(self, region: str, provider: str, co2_kg: float):
        """Record CO2 savings"""
        self.co2_saved_total.labels(
            region=region,
            provider=provider
        ).inc(co2_kg)
    
    def update_carbon_intensity(self, region: str, provider: str, intensity: float):
        """Update carbon intensity metric"""
        self.carbon_intensity_gauge.labels(
            region=region,
            provider=provider
        ).set(intensity)
    
    def record_scheduling_duration(self, region: str, duration: float):
        """Record scheduling decision duration"""
        self.scheduling_duration.labels(region=region).observe(duration)
    
    def record_job_duration(self, region: str, provider: str, duration: float):
        """Record job execution duration"""
        self.job_duration.labels(
            region=region,
            provider=provider
        ).observe(duration)
    
    def update_resource_utilization(self, region: str, provider: str, cpu_percent: float, memory_percent: float):
        """Update resource utilization metrics"""
        self.cpu_utilization.labels(
            region=region,
            provider=provider
        ).set(cpu_percent)
        
        self.memory_utilization.labels(
            region=region,
            provider=provider
        ).set(memory_percent)
    
    def update_cost_metrics(self, region: str, provider: str, cost_per_hour: float):
        """Update cost metrics"""
        self.cost_per_hour.labels(
            region=region,
            provider=provider
        ).set(cost_per_hour)
    
    def record_cost_savings(self, region: str, provider: str, savings: float):
        """Record cost savings"""
        self.cost_savings_total.labels(
            region=region,
            provider=provider
        ).inc(savings)
    
    def update_efficiency_metrics(self, region: str, scheduling_efficiency: float, carbon_efficiency: float):
        """Update efficiency metrics"""
        self.scheduling_efficiency.labels(region=region).set(scheduling_efficiency)
        self.carbon_efficiency.labels(region=region).set(carbon_efficiency)
    
    def get_metrics(self) -> str:
        """Get all metrics in Prometheus format"""
        return generate_latest(self.registry)
    
    def query_prometheus(self, query: str, start_time: datetime = None, end_time: datetime = None) -> Dict:
        """Query Prometheus for metrics"""
        try:
            params = {
                'query': query
            }
            
            if start_time:
                params['start'] = start_time.timestamp()
            if end_time:
                params['end'] = end_time.timestamp()
            
            response = requests.get(
                f"{self.prometheus_url}/api/v1/query",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Error querying Prometheus: {str(e)}")
            return {}
    
    def get_carbon_intensity_metrics(self, region: str = None) -> Dict:
        """Get carbon intensity metrics from Prometheus"""
        query = 'carbon_scheduler_carbon_intensity_gco2_per_kwh'
        if region:
            query += f'{{region="{region}"}}'
        
        result = self.query_prometheus(query)
        return result
    
    def get_co2_savings_metrics(self, region: str = None) -> Dict:
        """Get CO2 savings metrics from Prometheus"""
        query = 'carbon_scheduler_co2_saved_kg_total'
        if region:
            query += f'{{region="{region}"}}'
        
        result = self.query_prometheus(query)
        return result
    
    def get_job_metrics(self, region: str = None) -> Dict:
        """Get job-related metrics from Prometheus"""
        metrics = {}
        
        # Jobs scheduled
        scheduled_query = 'carbon_scheduler_jobs_scheduled_total'
        if region:
            scheduled_query += f'{{region="{region}"}}'
        
        scheduled_result = self.query_prometheus(scheduled_query)
        metrics['jobs_scheduled'] = scheduled_result
        
        # Jobs completed
        completed_query = 'carbon_scheduler_jobs_completed_total'
        if region:
            completed_query += f'{{region="{region}"}}'
        
        completed_result = self.query_prometheus(completed_query)
        metrics['jobs_completed'] = completed_result
        
        return metrics
    
    def get_performance_metrics(self, region: str = None) -> Dict:
        """Get performance metrics from Prometheus"""
        metrics = {}
        
        # Scheduling duration
        duration_query = 'carbon_scheduler_scheduling_duration_seconds'
        if region:
            duration_query += f'{{region="{region}"}}'
        
        duration_result = self.query_prometheus(duration_query)
        metrics['scheduling_duration'] = duration_result
        
        # Job duration
        job_duration_query = 'carbon_scheduler_job_duration_seconds'
        if region:
            job_duration_query += f'{{region="{region}"}}'
        
        job_duration_result = self.query_prometheus(job_duration_query)
        metrics['job_duration'] = job_duration_result
        
        return metrics
    
    def get_efficiency_metrics(self, region: str = None) -> Dict:
        """Get efficiency metrics from Prometheus"""
        metrics = {}
        
        # Scheduling efficiency
        scheduling_query = 'carbon_scheduler_scheduling_efficiency_percent'
        if region:
            scheduling_query += f'{{region="{region}"}}'
        
        scheduling_result = self.query_prometheus(scheduling_query)
        metrics['scheduling_efficiency'] = scheduling_result
        
        # Carbon efficiency
        carbon_query = 'carbon_scheduler_carbon_efficiency_percent'
        if region:
            carbon_query += f'{{region="{region}"}}'
        
        carbon_result = self.query_prometheus(carbon_query)
        metrics['carbon_efficiency'] = carbon_result
        
        return metrics
    
    def get_cost_metrics(self, region: str = None) -> Dict:
        """Get cost metrics from Prometheus"""
        metrics = {}
        
        # Cost per hour
        cost_query = 'carbon_scheduler_cost_per_hour_usd'
        if region:
            cost_query += f'{{region="{region}"}}'
        
        cost_result = self.query_prometheus(cost_query)
        metrics['cost_per_hour'] = cost_result
        
        # Cost savings
        savings_query = 'carbon_scheduler_cost_savings_usd_total'
        if region:
            savings_query += f'{{region="{region}"}}'
        
        savings_result = self.query_prometheus(savings_query)
        metrics['cost_savings'] = savings_result
        
        return metrics
    
    def get_resource_metrics(self, region: str = None) -> Dict:
        """Get resource utilization metrics from Prometheus"""
        metrics = {}
        
        # CPU utilization
        cpu_query = 'carbon_scheduler_cpu_utilization_percent'
        if region:
            cpu_query += f'{{region="{region}"}}'
        
        cpu_result = self.query_prometheus(cpu_query)
        metrics['cpu_utilization'] = cpu_result
        
        # Memory utilization
        memory_query = 'carbon_scheduler_memory_utilization_percent'
        if region:
            memory_query += f'{{region="{region}"}}'
        
        memory_result = self.query_prometheus(memory_query)
        metrics['memory_utilization'] = memory_result
        
        return metrics
    
    def create_grafana_dashboard(self, dashboard_config: Dict) -> bool:
        """Create a Grafana dashboard"""
        if not self.grafana_api_key:
            logger.error("Grafana API key not configured")
            return False
        
        try:
            headers = {
                'Authorization': f'Bearer {self.grafana_api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(
                f"{self.grafana_url}/api/dashboards/db",
                json=dashboard_config,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            
            logger.info("Grafana dashboard created successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error creating Grafana dashboard: {str(e)}")
            return False
    
    def get_grafana_dashboards(self) -> List[Dict]:
        """Get list of Grafana dashboards"""
        if not self.grafana_api_key:
            return []
        
        try:
            headers = {
                'Authorization': f'Bearer {self.grafana_api_key}'
            }
            
            response = requests.get(
                f"{self.grafana_url}/api/search",
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Error getting Grafana dashboards: {str(e)}")
            return []
    
    def create_alert_rule(self, rule_config: Dict) -> bool:
        """Create a Prometheus alert rule"""
        try:
            # This would typically involve writing to Prometheus rule files
            # or using the Prometheus API if available
            logger.info("Alert rule creation not implemented yet")
            return False
            
        except Exception as e:
            logger.error(f"Error creating alert rule: {str(e)}")
            return False
    
    def get_alert_rules(self) -> List[Dict]:
        """Get list of active alert rules"""
        try:
            response = requests.get(
                f"{self.prometheus_url}/api/v1/rules",
                timeout=10
            )
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Error getting alert rules: {str(e)}")
            return []
    
    def get_system_health(self) -> Dict:
        """Get overall system health metrics"""
        try:
            # Check Prometheus connectivity
            prometheus_health = self._check_prometheus_health()
            
            # Check Grafana connectivity
            grafana_health = self._check_grafana_health()
            
            # Get key metrics
            total_jobs = self._get_total_jobs()
            total_co2_saved = self._get_total_co2_saved()
            avg_efficiency = self._get_avg_efficiency()
            
            return {
                'prometheus_healthy': prometheus_health,
                'grafana_healthy': grafana_health,
                'total_jobs': total_jobs,
                'total_co2_saved': total_co2_saved,
                'avg_efficiency': avg_efficiency,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting system health: {str(e)}")
            return {
                'prometheus_healthy': False,
                'grafana_healthy': False,
                'error': str(e)
            }
    
    def _check_prometheus_health(self) -> bool:
        """Check if Prometheus is healthy"""
        try:
            response = requests.get(f"{self.prometheus_url}/api/v1/query?query=up", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _check_grafana_health(self) -> bool:
        """Check if Grafana is healthy"""
        try:
            response = requests.get(f"{self.grafana_url}/api/health", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _get_total_jobs(self) -> int:
        """Get total number of jobs from metrics"""
        try:
            result = self.query_prometheus('sum(carbon_scheduler_jobs_scheduled_total)')
            if result.get('data', {}).get('result'):
                return int(float(result['data']['result'][0]['value'][1]))
            return 0
        except:
            return 0
    
    def _get_total_co2_saved(self) -> float:
        """Get total CO2 saved from metrics"""
        try:
            result = self.query_prometheus('sum(carbon_scheduler_co2_saved_kg_total)')
            if result.get('data', {}).get('result'):
                return float(result['data']['result'][0]['value'][1])
            return 0.0
        except:
            return 0.0
    
    def _get_avg_efficiency(self) -> float:
        """Get average efficiency from metrics"""
        try:
            result = self.query_prometheus('avg(carbon_scheduler_scheduling_efficiency_percent)')
            if result.get('data', {}).get('result'):
                return float(result['data']['result'][0]['value'][1])
            return 0.0
        except:
            return 0.0
