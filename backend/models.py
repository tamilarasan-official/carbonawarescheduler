#!/usr/bin/env python3
"""
Database Models for Carbon-Aware Scheduler
"""
from datetime import datetime
from enum import Enum

# This will be set from the main app
db = None

class JobStatus(Enum):
    PENDING = "pending"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class JobPriority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RegionStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"

def create_models(database):
    """Create model classes with the given database instance"""
    global db
    db = database
    
    class Job(db.Model):
        __tablename__ = 'jobs'
        
        id = db.Column(db.Integer, primary_key=True)
        job_id = db.Column(db.String(100), unique=True, nullable=False, index=True)
        name = db.Column(db.String(200), nullable=False)
        
        # Resource requirements
        cpu_cores = db.Column(db.Integer, nullable=False, default=1)
        memory_gb = db.Column(db.Float, nullable=False, default=1.0)
        storage_gb = db.Column(db.Float, default=0)
        
        # Scheduling info
        scheduled_region = db.Column(db.String(50), nullable=False)
        carbon_intensity = db.Column(db.Float, nullable=False)
        co2_saved_kg = db.Column(db.Float, default=0.0)
        
        # Status and timing
        status = db.Column(db.Enum(JobStatus), default=JobStatus.PENDING, nullable=False)
        priority = db.Column(db.Enum(JobPriority), default=JobPriority.MEDIUM, nullable=False)
        
        # Timestamps
        created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
        scheduled_at = db.Column(db.DateTime, default=datetime.utcnow)
        started_at = db.Column(db.DateTime)
        completed_at = db.Column(db.DateTime)
        deadline = db.Column(db.DateTime)
        
        # Additional job metadata
        job_metadata = db.Column(db.JSON)
        
        def __repr__(self):
            return f'<Job {self.job_id}: {self.name}>'
        
        def to_dict(self):
            return {
                'id': self.id,
                'job_id': self.job_id,
                'name': self.name,
                'cpu_cores': self.cpu_cores,
                'memory_gb': self.memory_gb,
                'storage_gb': self.storage_gb,
                'scheduled_region': self.scheduled_region,
                'carbon_intensity': self.carbon_intensity,
                'co2_saved_kg': self.co2_saved_kg,
                'status': self.status.value if self.status else None,
                'priority': self.priority.value if self.priority else None,
                'created_at': self.created_at.isoformat() if self.created_at else None,
                'scheduled_at': self.scheduled_at.isoformat() if self.scheduled_at else None,
                'started_at': self.started_at.isoformat() if self.started_at else None,
                'completed_at': self.completed_at.isoformat() if self.completed_at else None,
                'deadline': self.deadline.isoformat() if self.deadline else None,
                'job_metadata': self.job_metadata
            }

    class CloudRegion(db.Model):
        __tablename__ = 'cloud_regions'
        
        id = db.Column(db.Integer, primary_key=True)
        region_id = db.Column(db.String(50), unique=True, nullable=False, index=True)
        name = db.Column(db.String(100), nullable=False)
        provider = db.Column(db.String(50), nullable=False)  # aws, gcp, azure
        
        # Location info
        country = db.Column(db.String(10))
        latitude = db.Column(db.Float)
        longitude = db.Column(db.Float)
        
        # Capacity and status
        status = db.Column(db.Enum(RegionStatus), default=RegionStatus.ACTIVE, nullable=False)
        max_cpu_cores = db.Column(db.Integer)
        max_memory_gb = db.Column(db.Float)
        
        # Carbon data
        current_carbon_intensity = db.Column(db.Float)
        last_carbon_update = db.Column(db.DateTime)
        
        # Timestamps
        created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        def __repr__(self):
            return f'<CloudRegion {self.region_id}: {self.name}>'
        
        def to_dict(self):
            return {
                'id': self.id,
                'region_id': self.region_id,
                'name': self.name,
                'provider': self.provider,
                'country': self.country,
                'latitude': self.latitude,
                'longitude': self.longitude,
                'status': self.status.value if self.status else None,
                'max_cpu_cores': self.max_cpu_cores,
                'max_memory_gb': self.max_memory_gb,
                'current_carbon_intensity': self.current_carbon_intensity,
                'last_carbon_update': self.last_carbon_update.isoformat() if self.last_carbon_update else None,
                'created_at': self.created_at.isoformat() if self.created_at else None,
                'updated_at': self.updated_at.isoformat() if self.updated_at else None
            }

    class CarbonIntensity(db.Model):
        __tablename__ = 'carbon_intensity'
        
        id = db.Column(db.Integer, primary_key=True)
        region_id = db.Column(db.String(50), nullable=False, index=True)
        
        # Carbon data
        intensity = db.Column(db.Float, nullable=False)  # gCO2/kWh
        source = db.Column(db.String(50))  # ElectricityMaps, WattTime, etc.
        units = db.Column(db.String(20), default='gCO2/kWh')
        
        # Timing
        point_time = db.Column(db.DateTime, nullable=False, index=True)
        created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
        
        # Additional data
        forecast = db.Column(db.Boolean, default=False)
        carbon_metadata = db.Column(db.JSON)
        
        def __repr__(self):
            return f'<CarbonIntensity {self.region_id}: {self.intensity} {self.units} at {self.point_time}>'
        
        def to_dict(self):
            return {
                'id': self.id,
                'region_id': self.region_id,
                'intensity': self.intensity,
                'source': self.source,
                'units': self.units,
                'point_time': self.point_time.isoformat() if self.point_time else None,
                'created_at': self.created_at.isoformat() if self.created_at else None,
                'forecast': self.forecast,
                'carbon_metadata': self.carbon_metadata
            }

    class CarbonSavings(db.Model):
        __tablename__ = 'carbon_savings'
        
        id = db.Column(db.Integer, primary_key=True)
        job_id = db.Column(db.String(100), db.ForeignKey('jobs.job_id'), nullable=False)
        
        # Savings calculation
        baseline_region = db.Column(db.String(50))  # What region would have been used
        baseline_intensity = db.Column(db.Float)
        actual_region = db.Column(db.String(50))
        actual_intensity = db.Column(db.Float)
        co2_saved_kg = db.Column(db.Float, nullable=False)
        
        # Timing
        calculated_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
        
        # Relationship
        job = db.relationship('Job', backref=db.backref('carbon_savings', lazy=True))
        
        def __repr__(self):
            return f'<CarbonSavings {self.job_id}: {self.co2_saved_kg} kg CO2>'
        
        def to_dict(self):
            return {
                'id': self.id,
                'job_id': self.job_id,
                'baseline_region': self.baseline_region,
                'baseline_intensity': self.baseline_intensity,
                'actual_region': self.actual_region,
                'actual_intensity': self.actual_intensity,
                'co2_saved_kg': self.co2_saved_kg,
                'calculated_at': self.calculated_at.isoformat() if self.calculated_at else None
            }
    
    return Job, CloudRegion, CarbonIntensity, CarbonSavings