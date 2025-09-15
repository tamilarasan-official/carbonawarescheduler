# 🚀 Quick Start Guide

## Prerequisites

- Docker Desktop (Windows/Mac) or Docker Engine (Linux)
- Docker Compose
- Git

## 1. Clone and Setup

```bash
git clone <your-repo-url>
cd carbon-aware-scheduler
```

## 2. Configure Environment

```bash
# Copy environment template
cp env.example .env

# Edit .env file with your API keys
# Required: ELECTRICITY_MAPS_API_KEY, WATTTIME_API_KEY
```

## 3. Start the System

### Windows:
```cmd
setup.bat
```

### Linux/Mac:
```bash
chmod +x setup.sh
./setup.sh
```

### Manual:
```bash
docker-compose up -d
```

## 4. Access Services

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)

## 5. Test the System

### Create a Test Job:
```bash
curl -X POST http://localhost:5000/api/schedule/job \
  -H "Content-Type: application/json" \
  -d '{
    "name": "test-job",
    "cpu_cores": 1,
    "memory_gb": 1,
    "deadline": "2024-12-31T23:59:59Z",
    "priority": "medium"
  }'
```

### Check System Health:
```bash
curl http://localhost:5000/health
```

## 6. Next Steps

1. **Configure API Keys** in `.env` file
2. **Set up Cloud Credentials** for AWS/GCP/Azure
3. **Configure Kubernetes** clusters
4. **Start Scheduling** carbon-aware jobs!

## Troubleshooting

### Services Not Starting:
```bash
docker-compose logs -f
```

### Reset Everything:
```bash
docker-compose down -v
docker system prune -f
./setup.sh
```

### Check Service Status:
```bash
docker-compose ps
```

## API Keys Setup

### ElectricityMaps:
1. Go to https://electricitymaps.com/
2. Sign up for API access
3. Add key to `.env` file

### WattTime:
1. Go to https://www.watttime.org/
2. Register for API access
3. Add credentials to `.env` file

## Cloud Provider Setup

### AWS:
```bash
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
```

### GCP:
```bash
export GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account.json
```

### Azure:
```bash
export AZURE_CLIENT_ID=your_client_id
export AZURE_CLIENT_SECRET=your_client_secret
export AZURE_TENANT_ID=your_tenant_id
```

## Monitoring

- **Prometheus**: Metrics collection and querying
- **Grafana**: Dashboards and visualization
- **Logs**: `docker-compose logs -f [service-name]`

## Development

### Backend Development:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### Frontend Development:
```bash
cd frontend
npm install
npm start
```

## Production Deployment

See `kubernetes/` directory for production deployment configurations.

## Support

- Check logs: `docker-compose logs -f`
- View metrics: http://localhost:9090
- Monitor dashboards: http://localhost:3001
