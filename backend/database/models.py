"""
Database models for Carbon-Aware Cloud Scheduler
"""
from datetime import datetime
from enum import Enum
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Index

db = SQLAlchemy()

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
    UNAVAILABLE = "unavailable"
    MAINTENANCE = "maintenance"

class CloudProvider(Enum):
    AWS = "aws"
    GCP = "gcp"
    AZURE = "azure"
    IBM = "ibm"
    DIGITALOCEAN = "digitalocean"

class Job(db.Model):
    """Model for representing a job/workload"""
    __tablename__ = 'jobs'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    
    # Job requirements
    cpu_cores = db.Column(db.Float, nullable=False)
    memory_gb = db.Column(db.Float, nullable=False)
    storage_gb = db.Column(db.Float, default=0)
    
    # Scheduling parameters
    deadline = db.Column(db.DateTime, nullable=False)
    priority = db.Column(db.Enum(JobPriority), default=JobPriority.MEDIUM)
    max_cost = db.Column(db.Float)  # Maximum cost constraint
    max_latency = db.Column(db.Float)  # Maximum latency constraint (ms)
    
    # Constraints and preferences
    constraints = db.Column(db.JSON)  # Additional constraints
    preferred_regions = db.Column(db.JSON)  # Preferred regions
    excluded_regions = db.Column(db.JSON)  # Excluded regions
    
    # Scheduling results
    region_id = db.Column(db.Integer, db.ForeignKey('cloud_regions.id'))
    scheduled_at = db.Column(db.DateTime)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    
    # Status and monitoring
    status = db.Column(db.Enum(JobStatus), default=JobStatus.PENDING)
    error_message = db.Column(db.Text)
    
    # Kubernetes integration
    k8s_job_name = db.Column(db.String(255))
    k8s_namespace = db.Column(db.String(100), default='default')
    
    # Performance metrics
    actual_cpu_usage = db.Column(db.Float)
    actual_memory_usage = db.Column(db.Float)
    actual_duration = db.Column(db.Float)  # seconds
    co2_saved = db.Column(db.Float)  # kg CO2 saved
    cost_incurred = db.Column(db.Float)  # USD
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    region = db.relationship('CloudRegion', backref='jobs')
    
    # Indexes
    __table_args__ = (
        Index('idx_job_status', 'status'),
        Index('idx_job_region', 'region_id'),
        Index('idx_job_created', 'created_at'),
        Index('idx_job_deadline', 'deadline'),
    )

class CloudRegion(db.Model):
    """Model for representing a cloud region"""
    __tablename__ = 'cloud_regions'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    provider = db.Column(db.Enum(CloudProvider), nullable=False)
    
    # Geographic information
    location = db.Column(db.String(255), nullable=False)
    country = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    timezone = db.Column(db.String(50))
    
    # Pricing information
    cost_per_hour = db.Column(db.Float)  # Base cost per hour
    cpu_cost_per_hour = db.Column(db.Float)  # Cost per CPU hour
    memory_cost_per_gb_hour = db.Column(db.Float)  # Cost per GB-hour
    storage_cost_per_gb_month = db.Column(db.Float)  # Cost per GB-month
    
    # Performance characteristics
    avg_latency = db.Column(db.Float)  # Average latency in ms
    bandwidth = db.Column(db.Float)  # Available bandwidth in Gbps
    max_instances = db.Column(db.Integer)  # Maximum concurrent instances
    
    # Carbon intensity data
    baseline_carbon_intensity = db.Column(db.Float)  # gCO2/kWh
    renewable_percentage = db.Column(db.Float)  # 0-100%
    
    # Status and availability
    status = db.Column(db.Enum(RegionStatus), default=RegionStatus.ACTIVE)
    last_health_check = db.Column(db.DateTime)
    
    # Kubernetes configuration
    k8s_context = db.Column(db.String(100))  # Kubernetes context name
    k8s_namespace = db.Column(db.String(100), default='default')
    
    # Compliance and regulations
    data_residency_required = db.Column(db.Boolean, default=False)
    gdpr_compliant = db.Column(db.Boolean, default=True)
    hipaa_compliant = db.Column(db.Boolean, default=False)
    soc2_compliant = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_region_provider', 'provider'),
        Index('idx_region_status', 'status'),
        Index('idx_region_carbon', 'baseline_carbon_intensity'),
    )

class CarbonIntensity(db.Model):
    """Model for storing carbon intensity data"""
    __tablename__ = 'carbon_intensity'
    
    id = db.Column(db.Integer, primary_key=True)
    region_id = db.Column(db.Integer, db.ForeignKey('cloud_regions.id'), nullable=False)
    
    # Carbon intensity data
    carbon_intensity = db.Column(db.Float, nullable=False)  # gCO2/kWh
    renewable_percentage = db.Column(db.Float)  # 0-100%
    fossil_percentage = db.Column(db.Float)  # 0-100%
    nuclear_percentage = db.Column(db.Float)  # 0-100%
    
    # Energy mix details
    coal_percentage = db.Column(db.Float)  # 0-100%
    gas_percentage = db.Column(db.Float)  # 0-100%
    oil_percentage = db.Column(db.Float)  # 0-100%
    hydro_percentage = db.Column(db.Float)  # 0-100%
    wind_percentage = db.Column(db.Float)  # 0-100%
    solar_percentage = db.Column(db.Float)  # 0-100%
    
    # Data source information
    data_source = db.Column(db.String(50))  # electricity_maps, watttime, etc.
    confidence_level = db.Column(db.Float)  # 0-1
    
    # Timestamps
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    region = db.relationship('CloudRegion', backref='carbon_data')
    
    # Indexes
    __table_args__ = (
        Index('idx_carbon_region_timestamp', 'region_id', 'timestamp'),
        Index('idx_carbon_timestamp', 'timestamp'),
        Index('idx_carbon_intensity', 'carbon_intensity'),
    )
