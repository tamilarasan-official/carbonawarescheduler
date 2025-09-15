"""
Carbon-Aware Scheduler - Core scheduling algorithm
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import math

from database.models import Job, JobStatus, JobPriority, CloudRegion, RegionStatus, CarbonIntensity
from services.carbon_api import CarbonDataService
from services.kubernetes_api import KubernetesService

logger = logging.getLogger(__name__)

@dataclass
class SchedulingResult:
    """Result of a scheduling decision"""
    success: bool
    region_id: Optional[int] = None
    region: Optional[CloudRegion] = None
    co2_saved: float = 0.0
    cost_difference: float = 0.0
    estimated_completion: Optional[datetime] = None
    confidence: float = 0.0
    error: Optional[str] = None

class CarbonAwareScheduler:
    """Carbon-aware cloud scheduler that optimizes for environmental impact"""
    
    def __init__(self, carbon_service: CarbonDataService, k8s_service: KubernetesService):
        self.carbon_service = carbon_service
        self.k8s_service = k8s_service
        
        # Scheduling weights (can be configured)
        self.weights = {
            'carbon': 0.5,      # Carbon intensity weight
            'cost': 0.2,        # Cost weight
            'performance': 0.2,  # Performance weight
            'reliability': 0.1   # Reliability weight
        }
        
        # Carbon intensity thresholds
        self.carbon_thresholds = {
            'excellent': 100,    # gCO2/kWh
            'good': 200,
            'fair': 300,
            'poor': 500,
            'very_poor': 1000
        }
    
    def schedule_job(self, job: Job) -> Dict:
        """Schedule a job using carbon-aware optimization"""
        try:
            logger.info(f"Scheduling job: {job.name}")
            
            # Get available regions
            available_regions = self._get_available_regions(job)
            if not available_regions:
                return SchedulingResult(
                    success=False,
                    error="No available regions for job requirements"
                ).__dict__
            
            # Get current carbon intensity for all regions
            carbon_data = self._get_carbon_data_for_regions(available_regions)
            
            # Calculate scores for each region
            region_scores = self._calculate_region_scores(job, available_regions, carbon_data)
            
            # Select best region
            best_region = self._select_best_region(region_scores)
            if not best_region:
                return SchedulingResult(
                    success=False,
                    error="No suitable region found"
                ).__dict__
            
            # Calculate CO2 savings
            co2_saved = self._calculate_co2_savings(job, best_region, carbon_data)
            
            # Calculate cost difference
            cost_diff = self._calculate_cost_difference(job, best_region, available_regions)
            
            # Estimate completion time
            estimated_completion = self._estimate_completion_time(job, best_region)
            
            # Calculate confidence score
            confidence = self._calculate_confidence(job, best_region, carbon_data)
            
            logger.info(f"Selected region: {best_region.name} for job: {job.name}")
            
            return SchedulingResult(
                success=True,
                region_id=best_region.id,
                region=best_region,
                co2_saved=co2_saved,
                cost_difference=cost_diff,
                estimated_completion=estimated_completion,
                confidence=confidence
            ).__dict__
            
        except Exception as e:
            logger.error(f"Error scheduling job {job.name}: {str(e)}")
            return SchedulingResult(
                success=False,
                error=str(e)
            ).__dict__
    
    def _get_available_regions(self, job: Job) -> List[CloudRegion]:
        """Get regions that can run the job based on constraints"""
        from app import db
        
        query = CloudRegion.query.filter(CloudRegion.status == RegionStatus.ACTIVE)
        
        # Apply job constraints
        if job.preferred_regions:
            query = query.filter(CloudRegion.name.in_(job.preferred_regions))
        
        if job.excluded_regions:
            query = query.filter(~CloudRegion.name.in_(job.excluded_regions))
        
        regions = query.all()
        
        # Filter by job-specific constraints
        available_regions = []
        for region in regions:
            if self._can_job_run_in_region(job, region):
                available_regions.append(region)
        
        return available_regions
    
    def _can_job_run_in_region(self, job: Job, region: CloudRegion) -> bool:
        """Check if job can run in a specific region"""
        # Check cost constraints
        if job.max_cost:
            estimated_cost = self._estimate_job_cost(job, region)
            if estimated_cost > job.max_cost:
                return False
        
        # Check latency constraints
        if job.max_latency and region.avg_latency > job.max_latency:
            return False
        
        # Check resource availability
        if region.max_instances:
            # This would require checking current instance count
            # For now, assume available
            pass
        
        # Check compliance requirements
        if job.constraints:
            if job.constraints.get('gdpr_required') and not region.gdpr_compliant:
                return False
            if job.constraints.get('hipaa_required') and not region.hipaa_compliant:
                return False
            if job.constraints.get('soc2_required') and not region.soc2_compliant:
                return False
        
        return True
    
    def _get_carbon_data_for_regions(self, regions: List[CloudRegion]) -> Dict[int, Dict]:
        """Get current carbon intensity data for regions"""
        carbon_data = {}
        
        for region in regions:
            # Get latest carbon intensity from database
            latest_carbon = CarbonIntensity.query.filter_by(region_id=region.id)\
                .order_by(CarbonIntensity.timestamp.desc()).first()
            
            if latest_carbon:
                carbon_data[region.id] = {
                    'carbon_intensity': latest_carbon.carbon_intensity,
                    'renewable_percentage': latest_carbon.renewable_percentage,
                    'confidence': latest_carbon.confidence_level or 0.8,
                    'timestamp': latest_carbon.timestamp
                }
            else:
                # Fallback to API
                api_data = self.carbon_service.get_carbon_intensity(region.name)
                if api_data:
                    carbon_data[region.id] = {
                        'carbon_intensity': api_data['carbon_intensity'],
                        'renewable_percentage': api_data.get('renewable_percentage', 0),
                        'confidence': api_data.get('confidence_level', 0.5),
                        'timestamp': datetime.utcnow()
                    }
                else:
                    # Use baseline data
                    carbon_data[region.id] = {
                        'carbon_intensity': region.baseline_carbon_intensity or 400,
                        'renewable_percentage': region.renewable_percentage or 30,
                        'confidence': 0.3,
                        'timestamp': datetime.utcnow()
                    }
        
        return carbon_data
    
    def _calculate_region_scores(self, job: Job, regions: List[CloudRegion], 
                                carbon_data: Dict[int, Dict]) -> List[Tuple[CloudRegion, float, Dict]]:
        """Calculate scores for each region"""
        scores = []
        
        for region in regions:
            region_carbon = carbon_data.get(region.id, {})
            
            # Calculate individual scores
            carbon_score = self._calculate_carbon_score(region_carbon)
            cost_score = self._calculate_cost_score(job, region)
            performance_score = self._calculate_performance_score(region)
            reliability_score = self._calculate_reliability_score(region, region_carbon)
            
            # Calculate weighted total score
            total_score = (
                carbon_score * self.weights['carbon'] +
                cost_score * self.weights['cost'] +
                performance_score * self.weights['performance'] +
                reliability_score * self.weights['reliability']
            )
            
            # Adjust for job priority
            if job.priority == JobPriority.CRITICAL:
                total_score *= 1.2  # Boost score for critical jobs
            elif job.priority == JobPriority.LOW:
                total_score *= 0.9  # Reduce score for low priority jobs
            
            # Adjust for urgency
            if job.is_urgent():
                total_score *= 1.1  # Boost score for urgent jobs
            
            score_details = {
                'carbon_score': carbon_score,
                'cost_score': cost_score,
                'performance_score': performance_score,
                'reliability_score': reliability_score,
                'total_score': total_score
            }
            
            scores.append((region, total_score, score_details))
        
        return scores
    
    def _calculate_carbon_score(self, carbon_data: Dict) -> float:
        """Calculate carbon intensity score (higher is better)"""
        carbon_intensity = carbon_data.get('carbon_intensity', 400)
        renewable_percentage = carbon_data.get('renewable_percentage', 0)
        confidence = carbon_data.get('confidence', 0.5)
        
        # Base score from carbon intensity (inverted - lower intensity = higher score)
        if carbon_intensity <= self.carbon_thresholds['excellent']:
            base_score = 100
        elif carbon_intensity <= self.carbon_thresholds['good']:
            base_score = 80
        elif carbon_intensity <= self.carbon_thresholds['fair']:
            base_score = 60
        elif carbon_intensity <= self.carbon_thresholds['poor']:
            base_score = 40
        else:
            base_score = 20
        
        # Bonus for renewable energy
        renewable_bonus = min(20, renewable_percentage * 0.2)
        
        # Apply confidence factor
        confidence_factor = 0.5 + (confidence * 0.5)
        
        return (base_score + renewable_bonus) * confidence_factor
    
    def _calculate_cost_score(self, job: Job, region: CloudRegion) -> float:
        """Calculate cost score (higher is better)"""
        if not region.cost_per_hour:
            return 50  # Medium score for unknown cost
        
        estimated_cost = self._estimate_job_cost(job, region)
        
        # Normalize cost to 0-100 scale
        # Assuming cost range of $0.01-$1.00 per hour
        cost_score = max(0, 100 - (estimated_cost * 100))
        
        return cost_score
    
    def _calculate_performance_score(self, region: CloudRegion) -> float:
        """Calculate performance score based on latency and bandwidth"""
        if not region.avg_latency:
            return 50  # Medium score for unknown latency
        
        # Convert latency to performance score (lower latency = higher score)
        latency_score = max(0, 100 - (region.avg_latency / 10))
        
        # Factor in bandwidth if available
        bandwidth_score = 50
        if region.bandwidth:
            bandwidth_score = min(100, region.bandwidth * 10)
        
        return (latency_score + bandwidth_score) / 2
    
    def _calculate_reliability_score(self, region: CloudRegion, carbon_data: Dict) -> float:
        """Calculate reliability score based on region status and data confidence"""
        base_score = 80 if region.status == RegionStatus.ACTIVE else 20
        
        # Factor in data confidence
        confidence = carbon_data.get('confidence', 0.5)
        confidence_factor = 0.5 + (confidence * 0.5)
        
        return base_score * confidence_factor
    
    def _select_best_region(self, region_scores: List[Tuple[CloudRegion, float, Dict]]) -> Optional[CloudRegion]:
        """Select the best region based on scores"""
        if not region_scores:
            return None
        
        # Sort by score (higher is better)
        sorted_scores = sorted(region_scores, key=lambda x: x[1], reverse=True)
        
        # Return the best region
        return sorted_scores[0][0]
    
    def _calculate_co2_savings(self, job: Job, selected_region: CloudRegion, 
                              carbon_data: Dict[int, Dict]) -> float:
        """Calculate CO2 savings from selecting this region"""
        selected_carbon = carbon_data.get(selected_region.id, {})
        selected_intensity = selected_carbon.get('carbon_intensity', selected_region.baseline_carbon_intensity or 400)
        
        # Find baseline region (highest carbon intensity among available regions)
        baseline_intensity = selected_intensity
        for region_id, carbon_info in carbon_data.items():
            intensity = carbon_info.get('carbon_intensity', 400)
            if intensity > baseline_intensity:
                baseline_intensity = intensity
        
        # Calculate savings
        intensity_difference = baseline_intensity - selected_intensity
        
        # Estimate energy consumption (kWh)
        estimated_duration_hours = job.calculate_estimated_duration() / 3600
        cpu_kwh = job.cpu_cores * estimated_duration_hours * 0.1  # 0.1 kWh per core per hour
        memory_kwh = job.memory_gb * estimated_duration_hours * 0.01  # 0.01 kWh per GB per hour
        total_kwh = cpu_kwh + memory_kwh
        
        # Calculate CO2 savings (kg)
        co2_saved = (intensity_difference * total_kwh) / 1000
        
        return max(0, co2_saved)
    
    def _calculate_cost_difference(self, job: Job, selected_region: CloudRegion, 
                                 all_regions: List[CloudRegion]) -> float:
        """Calculate cost difference from selecting this region"""
        selected_cost = self._estimate_job_cost(job, selected_region)
        
        # Find baseline cost (average of all regions)
        total_cost = sum(self._estimate_job_cost(job, region) for region in all_regions)
        baseline_cost = total_cost / len(all_regions) if all_regions else selected_cost
        
        return baseline_cost - selected_cost
    
    def _estimate_job_cost(self, job: Job, region: CloudRegion) -> float:
        """Estimate job cost in a specific region"""
        if not region.cost_per_hour:
            return 0
        
        estimated_duration_hours = job.calculate_estimated_duration() / 3600
        
        # Base cost
        base_cost = estimated_duration_hours * region.cost_per_hour
        
        # Resource-specific costs
        if region.cpu_cost_per_hour:
            cpu_cost = job.cpu_cores * estimated_duration_hours * region.cpu_cost_per_hour
        else:
            cpu_cost = job.cpu_cores * estimated_duration_hours * 0.1  # Default CPU cost
        
        if region.memory_cost_per_gb_hour:
            memory_cost = job.memory_gb * estimated_duration_hours * region.memory_cost_per_gb_hour
        else:
            memory_cost = job.memory_gb * estimated_duration_hours * 0.01  # Default memory cost
        
        return base_cost + cpu_cost + memory_cost
    
    def _estimate_completion_time(self, job: Job, region: CloudRegion) -> datetime:
        """Estimate job completion time"""
        estimated_duration = job.calculate_estimated_duration()
        
        # Factor in region performance
        if region.avg_latency:
            # Add latency penalty (rough estimation)
            latency_penalty = region.avg_latency / 1000  # Convert ms to seconds
            estimated_duration += latency_penalty
        
        return datetime.utcnow() + timedelta(seconds=estimated_duration)
    
    def _calculate_confidence(self, job: Job, region: CloudRegion, 
                            carbon_data: Dict[int, Dict]) -> float:
        """Calculate confidence score for the scheduling decision"""
        region_carbon = carbon_data.get(region.id, {})
        carbon_confidence = region_carbon.get('confidence', 0.5)
        
        # Base confidence from carbon data
        base_confidence = carbon_confidence
        
        # Factor in region reliability
        region_reliability = 0.8 if region.status == RegionStatus.ACTIVE else 0.2
        
        # Factor in job requirements clarity
        requirements_clarity = 1.0
        if not job.cpu_cores or not job.memory_gb:
            requirements_clarity = 0.7
        if not job.deadline:
            requirements_clarity *= 0.8
        
        # Calculate overall confidence
        confidence = (base_confidence + region_reliability + requirements_clarity) / 3
        
        return min(1.0, max(0.0, confidence))
    
    def reschedule_job(self, job: Job, reason: str = "carbon_optimization") -> Dict:
        """Reschedule an existing job for better carbon efficiency"""
        try:
            logger.info(f"Rescheduling job: {job.name}, reason: {reason}")
            
            # Cancel current job if running
            if job.status == JobStatus.RUNNING and job.k8s_job_name:
                self.k8s_service.cancel_job(job.k8s_job_name, job.region.name)
            
            # Reset job status
            job.status = JobStatus.PENDING
            job.region_id = None
            job.scheduled_at = None
            job.k8s_job_name = None
            
            # Schedule again
            return self.schedule_job(job)
            
        except Exception as e:
            logger.error(f"Error rescheduling job {job.name}: {str(e)}")
            return SchedulingResult(
                success=False,
                error=str(e)
            ).__dict__
    
    def optimize_schedule(self, jobs: List[Job]) -> Dict:
        """Optimize schedule for multiple jobs considering carbon efficiency"""
        try:
            logger.info(f"Optimizing schedule for {len(jobs)} jobs")
            
            # Sort jobs by priority and deadline
            sorted_jobs = sorted(jobs, key=lambda j: (
                j.priority.value if j.priority else 'medium',
                j.deadline or datetime.max
            ))
            
            results = []
            for job in sorted_jobs:
                result = self.schedule_job(job)
                results.append({
                    'job_id': job.id,
                    'job_name': job.name,
                    'result': result
                })
            
            # Calculate overall optimization metrics
            total_co2_saved = sum(r['result'].get('co2_saved', 0) for r in results)
            successful_schedules = sum(1 for r in results if r['result'].get('success', False))
            
            return {
                'success': True,
                'total_jobs': len(jobs),
                'successful_schedules': successful_schedules,
                'total_co2_saved': total_co2_saved,
                'results': results
            }
            
        except Exception as e:
            logger.error(f"Error optimizing schedule: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
