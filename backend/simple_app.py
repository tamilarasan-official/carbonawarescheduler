0#!/usr/bin/env python3
"""
Simple Carbon-Aware Scheduler - Working Demo Version
"""
import os
from datetime import datetime, timezone
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import json

# Load configuration
import config
config.load_config()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = config.DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
CORS(app)

# Initialize database
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Import real carbon data service
from services.real_carbon_api import real_carbon_service

# Import and create models
import models
Job, CloudRegion, CarbonIntensity, CarbonSavings = models.create_models(db)

# Global data store
CARBON_DATA_CACHE = {}

# Initialize database tables
def init_database():
    with app.app_context():
        db.create_all()
        
        # Initialize default regions if they don't exist
        if CloudRegion.query.count() == 0:
            regions = [
                {'region_id': 'us-east-1', 'name': 'US East (Virginia)', 'provider': 'aws', 'country': 'US'},
                {'region_id': 'us-west-2', 'name': 'US West (Oregon)', 'provider': 'aws', 'country': 'US'},
                {'region_id': 'eu-west-1', 'name': 'EU West (Ireland)', 'provider': 'aws', 'country': 'IE'},
                {'region_id': 'eu-north-1', 'name': 'EU North (Sweden)', 'provider': 'aws', 'country': 'SE'},
                {'region_id': 'ap-southeast-2', 'name': 'AP Southeast (Sydney)', 'provider': 'aws', 'country': 'AU'},
                {'region_id': 'us-central1', 'name': 'US Central (Iowa)', 'provider': 'gcp', 'country': 'US'},
                {'region_id': 'europe-west1', 'name': 'Europe West (Belgium)', 'provider': 'gcp', 'country': 'BE'},
                {'region_id': 'asia-southeast1', 'name': 'Asia Southeast (Singapore)', 'provider': 'gcp', 'country': 'SG'},
                {'region_id': 'eastus', 'name': 'East US (Virginia)', 'provider': 'azure', 'country': 'US'},
                {'region_id': 'westeurope', 'name': 'West Europe (Netherlands)', 'provider': 'azure', 'country': 'NL'},
            ]
            
            for region_data in regions:
                region = CloudRegion(**region_data)
                db.session.add(region)
            
            db.session.commit()
            print("✅ Initialized default cloud regions in PostgreSQL")

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Carbon-Aware Cloud Scheduler",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    })

@app.route('/api/carbon/current', methods=['GET'])
def get_current_carbon():
    """Get current carbon intensity for all regions"""
    try:
        # Get real carbon data
        carbon_data = real_carbon_service.get_carbon_intensity_all_regions()
        
        # Convert to simplified format
        formatted_data = {}
        for region, data in carbon_data.items():
            formatted_data[region] = {
                "intensity": data.intensity,
                "timestamp": data.timestamp,
                "source": data.source,
                "units": data.units
            }
        
        # Cache for other endpoints
        global CARBON_DATA_CACHE
        CARBON_DATA_CACHE = formatted_data
        
        return jsonify({
            "status": "success",
            "data": formatted_data,
            "timestamp": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            "sources": list(set(data.source for data in carbon_data.values()))
        })
    except Exception as e:
        # Fallback to mock data on error
        fallback_data = {
            "us-east-1": {"intensity": 450, "timestamp": datetime.now(timezone.utc).isoformat() + "Z", "source": "Fallback", "units": "gCO2/kWh"},
            "us-west-2": {"intensity": 320, "timestamp": datetime.now(timezone.utc).isoformat() + "Z", "source": "Fallback", "units": "gCO2/kWh"},
            "eu-west-1": {"intensity": 280, "timestamp": datetime.now(timezone.utc).isoformat() + "Z", "source": "Fallback", "units": "gCO2/kWh"},
            "eu-north-1": {"intensity": 150, "timestamp": datetime.now(timezone.utc).isoformat() + "Z", "source": "Fallback", "units": "gCO2/kWh"},
            "ap-southeast-2": {"intensity": 380, "timestamp": datetime.now(timezone.utc).isoformat() + "Z", "source": "Fallback", "units": "gCO2/kWh"}
        }
        CARBON_DATA_CACHE = fallback_data
        return jsonify({
            "status": "success",
            "data": fallback_data,
            "timestamp": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            "error": f"API error, using fallback: {str(e)}",
            "sources": ["Fallback"]
        })

@app.route('/api/regions', methods=['GET'])
def get_regions():
    """Get available cloud regions"""
    # Use cached data or get fresh data
    carbon_data = CARBON_DATA_CACHE if CARBON_DATA_CACHE else {}
    if not carbon_data:
        try:
            carbon_raw = real_carbon_service.get_carbon_intensity_all_regions()
            carbon_data = {region: {"intensity": data.intensity, "source": data.source} 
                          for region, data in carbon_raw.items()}
        except:
            carbon_data = {
                "us-east-1": {"intensity": 450, "source": "Fallback"},
                "us-west-2": {"intensity": 320, "source": "Fallback"},
                "eu-west-1": {"intensity": 280, "source": "Fallback"},
                "eu-north-1": {"intensity": 150, "source": "Fallback"},
                "ap-southeast-2": {"intensity": 380, "source": "Fallback"}
            }
    
    regions = []
    for region, data in carbon_data.items():
        provider = "aws"
        if region.startswith("us-central") or region.startswith("europe-west") or region.startswith("asia-"):
            provider = "gcp"
        elif region.startswith("eastus") or region.startswith("westeurope"):
            provider = "azure"
        
        regions.append({
            "id": region,
            "name": region.upper().replace("-", " "),
            "carbon_intensity": data.get("intensity", 0),
            "status": "active",
            "provider": provider,
            "source": data.get("source", "Unknown")
        })
    
    return jsonify({
        "status": "success",
        "regions": sorted(regions, key=lambda x: x["carbon_intensity"]),
        "count": len(regions)
    })

@app.route('/api/schedule/job', methods=['POST'])
def schedule_job():
    """Schedule a job to the lowest carbon region"""
    try:
        job_data = request.get_json()
        
        # Get real carbon data for scheduling
        carbon_data = CARBON_DATA_CACHE if CARBON_DATA_CACHE else {}
        if not carbon_data:
            try:
                carbon_raw = real_carbon_service.get_carbon_intensity_all_regions()
                carbon_data = {region: {"intensity": data.intensity} for region, data in carbon_raw.items()}
            except:
                carbon_data = {
                    "us-east-1": {"intensity": 450},
                    "us-west-2": {"intensity": 320},
                    "eu-west-1": {"intensity": 280},
                    "eu-north-1": {"intensity": 150},
                    "ap-southeast-2": {"intensity": 380}
                }
        
        # Find the region with lowest carbon intensity
        best_region = min(carbon_data.items(), key=lambda x: x[1]["intensity"])
        region_name = best_region[0]
        carbon_intensity = best_region[1]["intensity"]
        
        # Calculate CO2 savings compared to highest carbon region
        worst_region = max(carbon_data.items(), key=lambda x: x[1]["intensity"])
        co2_saved = (worst_region[1]["intensity"] - carbon_intensity) * job_data.get("cpu_cores", 1) * 0.1
        
        # Create job record in PostgreSQL
        from datetime import datetime as dt
        job_id = f"job-{int(dt.now().timestamp())}"
        
        job = Job(
            job_id=job_id,
            name=job_data.get("name", "unnamed-job"),
            scheduled_region=region_name,
            carbon_intensity=carbon_intensity,
            co2_saved_kg=round(co2_saved, 2),
            cpu_cores=job_data.get("cpu_cores", 1),
            memory_gb=job_data.get("memory_gb", 2),
            status=models.JobStatus.SCHEDULED,
            priority=models.JobPriority.MEDIUM,
            deadline=dt.fromisoformat(job_data.get("deadline", "2024-12-31T23:59:59").replace("Z", "")) if job_data.get("deadline") else None
        )
        
        db.session.add(job)
        db.session.commit()
        
        # Also save carbon savings record
        savings = CarbonSavings(
            job_id=job_id,
            actual_region=region_name,
            actual_intensity=carbon_intensity,
            co2_saved_kg=round(co2_saved, 2)
        )
        db.session.add(savings)
        db.session.commit()
        
        # Get total CO2 savings from database
        total_savings = db.session.query(db.func.sum(CarbonSavings.co2_saved_kg)).scalar() or 0
        
        return jsonify({
            "status": "success",
            "message": "Job scheduled successfully to lowest carbon region",
            "job": job.to_dict(),
            "total_co2_saved_kg": round(total_savings, 2)
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """Get all scheduled jobs"""
    try:
        jobs = Job.query.order_by(Job.created_at.desc()).all()
        total_savings = db.session.query(db.func.sum(Job.co2_saved_kg)).scalar() or 0
        
        return jsonify({
            "status": "success",
            "jobs": [job.to_dict() for job in jobs],
            "count": len(jobs),
            "total_co2_saved_kg": round(total_savings, 2)
        })
    except Exception as e:
        # Fallback for database errors
        return jsonify({
            "status": "success",
            "jobs": [],
            "count": 0,
            "total_co2_saved_kg": 0,
            "note": f"Database unavailable: {str(e)}"
        })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get scheduling statistics"""
    try:
        jobs = Job.query.all()
        total_savings = db.session.query(db.func.sum(Job.co2_saved_kg)).scalar() or 0
        
        if not jobs:
            return jsonify({
                "status": "success",
                "data": {
                    "total_jobs": 0,
                    "total_co2_saved": 0,
                    "avg_carbon_intensity": 0,
                    "best_region": "N/A",
                    "carbon_intensity_data": {},
                    "scheduled_jobs": [],
                    "region_usage": {}
                }
            })
        
        total_carbon = sum(job.carbon_intensity for job in jobs)
        avg_carbon = total_carbon / len(jobs)
        
        # Find greenest region used
        region_usage = {}
        for job in jobs:
            region = job.scheduled_region
            if region not in region_usage:
                region_usage[region] = 0
            region_usage[region] += 1
        
        most_used_region = max(region_usage.items(), key=lambda x: x[1])[0] if region_usage else None
        
        # Get current carbon data for dashboard
        carbon_data = {}
        try:
            carbon_response = real_carbon_service.get_carbon_intensity_all_regions()
            for region, data in carbon_response.items():
                carbon_data[region] = {
                    "intensity": data.intensity,
                    "timestamp": data.timestamp,
                    "source": data.source,
                    "units": data.units
                }
        except:
            # Use mock data if APIs fail
            carbon_data = {
                "us-east-1": {"intensity": 450, "source": "Mock", "units": "gCO2/kWh"},
                "us-west-2": {"intensity": 320, "source": "Mock", "units": "gCO2/kWh"},
                "eu-north-1": {"intensity": 150, "source": "Mock", "units": "gCO2/kWh"}
            }
        
        return jsonify({
            "status": "success",
            "data": {
                "total_jobs": len(jobs),
                "total_co2_saved": round(total_savings, 2),
                "avg_carbon_intensity": round(avg_carbon, 2),
                "best_region": most_used_region,
                "carbon_intensity_data": carbon_data,
                "scheduled_jobs": [job.to_dict() for job in jobs[-5:]],  # Last 5 jobs
                "region_usage": region_usage
            }
        })
    except Exception as e:
        # Fallback response for frontend
        return jsonify({
            "status": "success",
            "data": {
                "total_jobs": 0,
                "total_co2_saved": 0,
                "avg_carbon_intensity": 0,
                "best_region": "N/A",
                "carbon_intensity_data": {
                    "us-east-1": {"intensity": 450, "source": "Mock", "units": "gCO2/kWh"},
                    "us-west-2": {"intensity": 320, "source": "Mock", "units": "gCO2/kWh"},
                    "eu-north-1": {"intensity": 150, "source": "Mock", "units": "gCO2/kWh"}
                },
                "scheduled_jobs": [],
                "region_usage": {},
                "note": f"Database unavailable: {str(e)}"
            }
        })

@app.route('/api/carbon/forecast/<region>', methods=['GET'])
def get_carbon_forecast(region):
    """Get carbon intensity forecast for a region"""
    try:
        hours = request.args.get('hours', 24, type=int)
        forecast_data = real_carbon_service.get_forecast_data(region, hours)
        
        formatted_forecast = []
        for data in forecast_data:
            formatted_forecast.append({
                "timestamp": data.timestamp,
                "intensity": data.intensity,
                "source": data.source,
                "units": data.units
            })
        
        return jsonify({
            "status": "success",
            "region": region,
            "forecast": formatted_forecast,
            "hours": hours,
            "count": len(formatted_forecast)
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

@app.route('/api/carbon/best-region', methods=['GET'])
def get_best_region():
    """Get the region with lowest carbon intensity"""
    try:
        regions = request.args.getlist('regions') or None
        best_region, lowest_intensity = real_carbon_service.get_best_region(regions)
        
        return jsonify({
            "status": "success",
            "best_region": best_region,
            "carbon_intensity": lowest_intensity,
            "timestamp": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

@app.route('/api/config/api-keys', methods=['POST'])
def set_api_keys():
    """Configure API keys for external services"""
    try:
        config = request.get_json()
        
        # Update environment variables (in a real app, store these securely)
        if config.get('electricitymaps_token'):
            os.environ['ELECTRICITYMAPS_API_TOKEN'] = config['electricitymaps_token']
        if config.get('watttime_username'):
            os.environ['WATTTIME_USERNAME'] = config['watttime_username']
        if config.get('watttime_password'):
            os.environ['WATTTIME_PASSWORD'] = config['watttime_password']
        
        # Re-initialize services with new credentials
        real_carbon_service.__init__()
        
        return jsonify({
            "status": "success",
            "message": "API keys updated successfully",
            "configured_services": {
                "electricitymaps": bool(config.get('electricitymaps_token')),
                "watttime": bool(config.get('watttime_username') and config.get('watttime_password'))
            }
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

@app.route('/api/config/status', methods=['GET'])
def get_config_status():
    """Get configuration status"""
    return jsonify({
        "status": "success",
        "api_services": {
            "electricitymaps": {
                "configured": bool(os.getenv('ELECTRICITYMAPS_API_TOKEN')),
                "endpoint": "https://api.electricitymaps.com/v3"
            },
            "watttime": {
                "configured": bool(os.getenv('WATTTIME_USERNAME') and os.getenv('WATTTIME_PASSWORD')),
                "endpoint": "https://api.watttime.org"
            }
        },
        "supported_regions": list(real_carbon_service.REGION_MAPPINGS.keys()),
        "cache_ttl_seconds": real_carbon_service.cache_ttl
    })

@app.route('/metrics', methods=['GET'])
def metrics():
    """Prometheus-style metrics"""
    try:
        # Get metrics from PostgreSQL database
        jobs = Job.query.all()
        total_jobs = len(jobs)
        total_savings = db.session.query(db.func.sum(CarbonSavings.co2_saved_kg)).scalar() or 0
        avg_carbon_intensity = db.session.query(db.func.avg(Job.carbon_intensity)).scalar() or 0
        
        metrics_text = f"""# HELP carbon_scheduler_jobs_total Total number of scheduled jobs
# TYPE carbon_scheduler_jobs_total counter
carbon_scheduler_jobs_total {total_jobs}

# HELP carbon_scheduler_co2_saved_kg Total CO2 saved in kilograms
# TYPE carbon_scheduler_co2_saved_kg gauge
carbon_scheduler_co2_saved_kg {total_savings}

# HELP carbon_scheduler_avg_carbon_intensity Average carbon intensity of scheduled jobs
# TYPE carbon_scheduler_avg_carbon_intensity gauge
carbon_scheduler_avg_carbon_intensity {avg_carbon_intensity}
"""
    except Exception as e:
        # Fallback metrics if database is unavailable
        metrics_text = f"""# HELP carbon_scheduler_jobs_total Total number of scheduled jobs
# TYPE carbon_scheduler_jobs_total counter
carbon_scheduler_jobs_total 0

# HELP carbon_scheduler_co2_saved_kg Total CO2 saved in kilograms
# TYPE carbon_scheduler_co2_saved_kg gauge
carbon_scheduler_co2_saved_kg 0

# HELP carbon_scheduler_avg_carbon_intensity Average carbon intensity of scheduled jobs
# TYPE carbon_scheduler_avg_carbon_intensity gauge
carbon_scheduler_avg_carbon_intensity 0
"""
    
    from flask import Response
    return Response(metrics_text, mimetype='text/plain')

@app.route('/', methods=['GET'])
def index():
    """Welcome page"""
    return jsonify({
        "message": "🌱 Carbon-Aware Cloud Scheduler",
        "description": "Automatically schedules workloads to regions with lowest carbon intensity",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "carbon_data": "/api/carbon/current",
            "carbon_forecast": "/api/carbon/forecast/<region>",
            "best_region": "/api/carbon/best-region",
            "regions": "/api/regions",
            "schedule_job": "/api/schedule/job",
            "get_jobs": "/api/jobs",
            "statistics": "/api/stats",
            "config_status": "/api/config/status",
            "set_api_keys": "/api/config/api-keys",
            "metrics": "/metrics"
        },
        "example_job": {
            "name": "my-job",
            "cpu_cores": 2,
            "memory_gb": 4,
            "deadline": "2024-12-31T23:59:59Z"
        }
    })

if __name__ == '__main__':
    print("🌱 Starting Carbon-Aware Cloud Scheduler...")
    print("📊 Access the API at: http://127.0.0.1:5000")
    print("🧪 Test endpoints:")
    print("   - Health: http://127.0.0.1:5000/health")
    print("   - Carbon Data: http://127.0.0.1:5000/api/carbon/current")
    print("   - Schedule Job: POST to http://127.0.0.1:5000/api/schedule/job")
    print("   - Metrics: http://127.0.0.1:5000/metrics")
    print("\n🚀 Server starting...")
    
    # Initialize database
    try:
        init_database()
        print("✅ PostgreSQL database connected successfully!")
    except Exception as e:
        print(f"⚠️  PostgreSQL connection failed: {e}")
        print("ℹ️  Using fallback mode without database persistence")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
