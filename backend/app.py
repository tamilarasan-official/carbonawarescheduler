"""
Carbon-Aware Cloud Scheduler - Main Flask Application
"""
import os
import logging
import structlog
from datetime import datetime, timedelta
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from dotenv import load_dotenv
import schedule
import threading
import time
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from flask import Response

# Load environment variables
load_dotenv()

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///carbon_scheduler.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
migrate = Migrate(app, db)
CORS(app)

# Configure logging
logger = structlog.get_logger()

# Prometheus metrics
job_scheduled_total = Counter('carbon_scheduler_jobs_scheduled_total', 'Total number of jobs scheduled', ['region', 'provider'])
co2_saved_total = Counter('carbon_scheduler_co2_saved_kg_total', 'Total CO2 saved in kg')
scheduling_duration = Histogram('carbon_scheduler_scheduling_duration_seconds', 'Time spent on scheduling decisions')
carbon_intensity_gauge = Gauge('carbon_scheduler_carbon_intensity_gco2_per_kwh', 'Current carbon intensity', ['region'])
active_jobs_gauge = Gauge('carbon_scheduler_active_jobs', 'Number of active jobs', ['region', 'status'])

# Import models and services
from database.models import Job, JobStatus, CloudRegion, RegionStatus, CarbonIntensity
from scheduler.carbon_scheduler import CarbonAwareScheduler
from services.carbon_api import CarbonDataService
from services.kubernetes_api import KubernetesService
from services.monitoring_api import MonitoringService

# Initialize services
carbon_service = CarbonDataService()
k8s_service = KubernetesService()
monitoring_service = MonitoringService()
scheduler = CarbonAwareScheduler(carbon_service, k8s_service)

# Background task scheduler
def run_scheduled_tasks():
    """Run background tasks for carbon data collection and job monitoring"""
    while True:
        try:
            schedule.run_pending()
            time.sleep(60)
        except Exception as e:
            logger.error("Error in scheduled task", error=str(e))

# Background task functions
def collect_carbon_data():
    """Collect carbon intensity data from APIs"""
    try:
        regions = CloudRegion.query.filter_by(status=RegionStatus.ACTIVE).all()
        for region in regions:
            carbon_data = carbon_service.get_carbon_intensity(region.name)
            if carbon_data:
                # Update carbon intensity in database
                carbon_record = CarbonIntensity(
                    region_id=region.id,
                    carbon_intensity=carbon_data['carbon_intensity'],
                    renewable_percentage=carbon_data.get('renewable_percentage', 0),
                    timestamp=datetime.utcnow()
                )
                db.session.add(carbon_record)
                
                # Update Prometheus metrics
                carbon_intensity_gauge.labels(region=region.name).set(carbon_data['carbon_intensity'])
        
        db.session.commit()
        logger.info("Carbon data collected successfully")
    except Exception as e:
        logger.error("Error collecting carbon data", error=str(e))

def monitor_jobs():
    """Monitor job status and update metrics"""
    try:
        active_jobs = Job.query.filter(Job.status.in_([JobStatus.RUNNING, JobStatus.PENDING])).all()
        
        # Update job counts by region and status
        job_counts = {}
        for job in active_jobs:
            region = CloudRegion.query.get(job.region_id)
            if region:
                key = (region.name, job.status.value)
                job_counts[key] = job_counts.get(key, 0) + 1
        
        # Update Prometheus metrics
        for (region, status), count in job_counts.items():
            active_jobs_gauge.labels(region=region, status=status).set(count)
        
        logger.info("Job monitoring completed", active_jobs=len(active_jobs))
    except Exception as e:
        logger.error("Error monitoring jobs", error=str(e))

def update_region_status():
    """Update region availability and status"""
    try:
        regions = CloudRegion.query.all()
        for region in regions:
            # Check region availability
            is_available = k8s_service.check_region_availability(region.name)
            if is_available and region.status != RegionStatus.ACTIVE:
                region.status = RegionStatus.ACTIVE
            elif not is_available and region.status == RegionStatus.ACTIVE:
                region.status = RegionStatus.UNAVAILABLE
        
        db.session.commit()
        logger.info("Region status updated")
    except Exception as e:
        logger.error("Error updating region status", error=str(e))

# Schedule background tasks
schedule.every(5).minutes.do(collect_carbon_data)
schedule.every(1).minutes.do(monitor_jobs)
schedule.every(1).hours.do(update_region_status)

# Start background thread
scheduler_thread = threading.Thread(target=run_scheduled_tasks, daemon=True)
scheduler_thread.start()

def collect_carbon_data():
    """Collect carbon intensity data from APIs"""
    try:
        regions = CloudRegion.query.filter_by(status=RegionStatus.ACTIVE).all()
        for region in regions:
            carbon_data = carbon_service.get_carbon_intensity(region.name)
            if carbon_data:
                # Update carbon intensity in database
                carbon_record = CarbonIntensity(
                    region_id=region.id,
                    carbon_intensity=carbon_data['carbon_intensity'],
                    renewable_percentage=carbon_data.get('renewable_percentage', 0),
                    timestamp=datetime.utcnow()
                )
                db.session.add(carbon_record)
                
                # Update Prometheus metrics
                carbon_intensity_gauge.labels(region=region.name).set(carbon_data['carbon_intensity'])
        
        db.session.commit()
        logger.info("Carbon data collected successfully")
    except Exception as e:
        logger.error("Error collecting carbon data", error=str(e))

def monitor_jobs():
    """Monitor job status and update metrics"""
    try:
        active_jobs = Job.query.filter(Job.status.in_([JobStatus.RUNNING, JobStatus.PENDING])).all()
        
        # Update job counts by region and status
        job_counts = {}
        for job in active_jobs:
            region = CloudRegion.query.get(job.region_id)
            if region:
                key = (region.name, job.status.value)
                job_counts[key] = job_counts.get(key, 0) + 1
        
        # Update Prometheus metrics
        for (region, status), count in job_counts.items():
            active_jobs_gauge.labels(region=region, status=status).set(count)
        
        logger.info("Job monitoring completed", active_jobs=len(active_jobs))
    except Exception as e:
        logger.error("Error monitoring jobs", error=str(e))

def update_region_status():
    """Update region availability and status"""
    try:
        regions = CloudRegion.query.all()
        for region in regions:
            # Check region availability
            is_available = k8s_service.check_region_availability(region.name)
            if is_available and region.status != RegionStatus.ACTIVE:
                region.status = RegionStatus.ACTIVE
            elif not is_available and region.status == RegionStatus.ACTIVE:
                region.status = RegionStatus.UNAVAILABLE
        
        db.session.commit()
        logger.info("Region status updated")
    except Exception as e:
        logger.error("Error updating region status", error=str(e))

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'carbon-aware-scheduler',
        'version': '1.0.0',
        'timestamp': datetime.utcnow().isoformat()
    })

@app.route('/metrics')
def metrics():
    """Prometheus metrics endpoint"""
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

@app.route('/api/schedule/job', methods=['POST'])
def schedule_job():
    """Schedule a new job with carbon-aware optimization"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'cpu_cores', 'memory_gb', 'deadline']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Create job object
        job = Job(
            name=data['name'],
            cpu_cores=data['cpu_cores'],
            memory_gb=data['memory_gb'],
            deadline=datetime.fromisoformat(data['deadline']),
            priority=data.get('priority', 'medium'),
            constraints=data.get('constraints', {}),
            status=JobStatus.PENDING
        )
        
        db.session.add(job)
        db.session.flush()  # Get job ID
        
        # Schedule job with carbon-aware algorithm
        with scheduling_duration.time():
            scheduling_result = scheduler.schedule_job(job)
        
        if scheduling_result['success']:
            # Update job with scheduling details
            job.region_id = scheduling_result['region_id']
            job.scheduled_at = datetime.utcnow()
            job.status = JobStatus.SCHEDULED
            
            # Deploy job to selected region
            deployment_result = k8s_service.deploy_job(job, scheduling_result['region'])
            
            if deployment_result['success']:
                job.status = JobStatus.RUNNING
                job.k8s_job_name = deployment_result['job_name']
                
                # Update Prometheus metrics
                region = CloudRegion.query.get(job.region_id)
                job_scheduled_total.labels(region=region.name, provider=region.provider).inc()
                
                # Calculate CO2 savings
                co2_saved = scheduling_result.get('co2_saved', 0)
                co2_saved_total.inc(co2_saved)
                
                db.session.commit()
                
                return jsonify({
                    'success': True,
                    'job_id': job.id,
                    'region': region.name,
                    'provider': region.provider,
                    'co2_saved': co2_saved,
                    'estimated_completion': scheduling_result.get('estimated_completion'),
                    'k8s_job_name': deployment_result['job_name']
                })
            else:
                job.status = JobStatus.FAILED
                job.error_message = deployment_result.get('error', 'Deployment failed')
                db.session.commit()
                
                return jsonify({
                    'success': False,
                    'error': f"Job deployment failed: {deployment_result.get('error', 'Unknown error')}"
                }), 500
        else:
            job.status = JobStatus.FAILED
            job.error_message = scheduling_result.get('error', 'Scheduling failed')
            db.session.commit()
            
            return jsonify({
                'success': False,
                'error': f"Scheduling failed: {scheduling_result.get('error', 'Unknown error')}"
            }), 500
            
    except Exception as e:
        logger.error("Error scheduling job", error=str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/schedule/status/<int:job_id>', methods=['GET'])
def get_job_status(job_id):
    """Get job status and details"""
    try:
        job = Job.query.get_or_404(job_id)
        region = CloudRegion.query.get(job.region_id) if job.region_id else None
        
        # Get current job status from Kubernetes
        if job.k8s_job_name and job.status == JobStatus.RUNNING:
            k8s_status = k8s_service.get_job_status(job.k8s_job_name, region.name if region else None)
            if k8s_status:
                job.status = JobStatus(k8s_status['status'])
                if k8s_status['status'] == 'completed':
                    job.completed_at = datetime.utcnow()
                elif k8s_status['status'] == 'failed':
                    job.error_message = k8s_status.get('error', 'Job failed')
        
        return jsonify({
            'success': True,
            'job': {
                'id': job.id,
                'name': job.name,
                'status': job.status.value,
                'cpu_cores': job.cpu_cores,
                'memory_gb': job.memory_gb,
                'priority': job.priority,
                'region': region.name if region else None,
                'provider': region.provider if region else None,
                'scheduled_at': job.scheduled_at.isoformat() if job.scheduled_at else None,
                'completed_at': job.completed_at.isoformat() if job.completed_at else None,
                'error_message': job.error_message,
                'k8s_job_name': job.k8s_job_name
            }
        })
    except Exception as e:
        logger.error("Error getting job status", job_id=job_id, error=str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/carbon/current', methods=['GET'])
def get_current_carbon():
    """Get current carbon intensity for all regions"""
    try:
        regions = CloudRegion.query.filter_by(status=RegionStatus.ACTIVE).all()
        carbon_data = []
        
        for region in regions:
            # Get latest carbon intensity
            latest_carbon = CarbonIntensity.query.filter_by(region_id=region.id)\
                .order_by(CarbonIntensity.timestamp.desc()).first()
            
            if latest_carbon:
                carbon_data.append({
                    'region': region.name,
                    'provider': region.provider,
                    'location': region.location,
                    'carbon_intensity': latest_carbon.carbon_intensity,
                    'renewable_percentage': latest_carbon.renewable_percentage,
                    'timestamp': latest_carbon.timestamp.isoformat()
                })
        
        return jsonify({
            'success': True,
            'data': carbon_data,
            'count': len(carbon_data)
        })
    except Exception as e:
        logger.error("Error getting carbon data", error=str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/carbon/forecast', methods=['GET'])
def get_carbon_forecast():
    """Get carbon intensity forecast for regions"""
    try:
        hours = int(request.args.get('hours', 24))
        region_name = request.args.get('region')
        
        # Get forecast data from carbon service
        forecast_data = carbon_service.get_carbon_forecast(region_name, hours)
        
        return jsonify({
            'success': True,
            'data': forecast_data,
            'hours': hours,
            'region': region_name
        })
    except Exception as e:
        logger.error("Error getting carbon forecast", error=str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/regions', methods=['GET'])
def get_regions():
    """Get available cloud regions"""
    try:
        regions = CloudRegion.query.all()
        region_data = []
        
        for region in regions:
            # Get latest carbon intensity
            latest_carbon = CarbonIntensity.query.filter_by(region_id=region.id)\
                .order_by(CarbonIntensity.timestamp.desc()).first()
            
            region_data.append({
                'id': region.id,
                'name': region.name,
                'provider': region.provider,
                'location': region.location,
                'status': region.status.value,
                'cost_per_hour': region.cost_per_hour,
                'carbon_intensity': latest_carbon.carbon_intensity if latest_carbon else None,
                'renewable_percentage': latest_carbon.renewable_percentage if latest_carbon else None,
                'last_updated': latest_carbon.timestamp.isoformat() if latest_carbon else None
            })
        
        return jsonify({
            'success': True,
            'data': region_data,
            'count': len(region_data)
        })
    except Exception as e:
        logger.error("Error getting regions", error=str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/metrics/savings', methods=['GET'])
def get_co2_savings():
    """Get CO2 savings metrics"""
    try:
        # Calculate total CO2 saved
        completed_jobs = Job.query.filter(
            Job.status == JobStatus.COMPLETED,
            Job.co2_saved.isnot(None)
        ).all()
        
        total_co2_saved = sum(job.co2_saved for job in completed_jobs)
        
        # Get savings by region
        savings_by_region = {}
        for job in completed_jobs:
            region = CloudRegion.query.get(job.region_id)
            if region:
                region_name = region.name
                savings_by_region[region_name] = savings_by_region.get(region_name, 0) + job.co2_saved
        
        return jsonify({
            'success': True,
            'total_co2_saved': total_co2_saved,
            'savings_by_region': savings_by_region,
            'jobs_completed': len(completed_jobs)
        })
    except Exception as e:
        logger.error("Error getting CO2 savings", error=str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/metrics/efficiency', methods=['GET'])
def get_scheduling_efficiency():
    """Get scheduling efficiency metrics"""
    try:
        # Calculate efficiency metrics
        total_jobs = Job.query.count()
        successful_jobs = Job.query.filter(Job.status == JobStatus.COMPLETED).count()
        failed_jobs = Job.query.filter(Job.status == JobStatus.FAILED).count()
        
        success_rate = (successful_jobs / total_jobs * 100) if total_jobs > 0 else 0
        failure_rate = (failed_jobs / total_jobs * 100) if total_jobs > 0 else 0
        
        # Calculate average completion time
        completed_jobs = Job.query.filter(
            Job.status == JobStatus.COMPLETED,
            Job.scheduled_at.isnot(None),
            Job.completed_at.isnot(None)
        ).all()
        
        avg_completion_time = 0
        if completed_jobs:
            total_time = sum(
                (job.completed_at - job.scheduled_at).total_seconds()
                for job in completed_jobs
            )
            avg_completion_time = total_time / len(completed_jobs)
        
        return jsonify({
            'success': True,
            'total_jobs': total_jobs,
            'successful_jobs': successful_jobs,
            'failed_jobs': failed_jobs,
            'success_rate': success_rate,
            'failure_rate': failure_rate,
            'average_completion_time_seconds': avg_completion_time
        })
    except Exception as e:
        logger.error("Error getting efficiency metrics", error=str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """Get all jobs with optional filtering"""
    try:
        status = request.args.get('status')
        region = request.args.get('region')
        limit = int(request.args.get('limit', 100))
        
        query = Job.query
        
        if status:
            query = query.filter(Job.status == JobStatus(status))
        
        if region:
            region_obj = CloudRegion.query.filter_by(name=region).first()
            if region_obj:
                query = query.filter(Job.region_id == region_obj.id)
        
        jobs = query.order_by(Job.created_at.desc()).limit(limit).all()
        
        job_data = []
        for job in jobs:
            region_obj = CloudRegion.query.get(job.region_id) if job.region_id else None
            job_data.append({
                'id': job.id,
                'name': job.name,
                'status': job.status.value,
                'cpu_cores': job.cpu_cores,
                'memory_gb': job.memory_gb,
                'priority': job.priority,
                'region': region_obj.name if region_obj else None,
                'provider': region_obj.provider if region_obj else None,
                'scheduled_at': job.scheduled_at.isoformat() if job.scheduled_at else None,
                'completed_at': job.completed_at.isoformat() if job.completed_at else None,
                'co2_saved': job.co2_saved,
                'created_at': job.created_at.isoformat()
            })
        
        return jsonify({
            'success': True,
            'data': job_data,
            'count': len(job_data)
        })
    except Exception as e:
        logger.error("Error getting jobs", error=str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # Create database tables
    with app.app_context():
        db.create_all()
        logger.info("Database tables created successfully")
    
    # Start the application
    logger.info("Starting Carbon-Aware Cloud Scheduler...")
    app.run(debug=True, host='0.0.0.0', port=5000)
