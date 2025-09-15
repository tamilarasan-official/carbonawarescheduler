# 🌱 Carbon-Aware Cloud Scheduler - Project Flow

## 📋 Project Overview
The Carbon-Aware Cloud Scheduler automatically schedules workloads to cloud regions with the lowest carbon intensity, helping reduce the environmental impact of cloud computing.

---

## 🏗️ System Architecture

```mermaid
graph TB
    A[User Dashboard] --> B[Frontend React App]
    B --> C[Backend Flask API]
    C --> D[PostgreSQL Database]
    C --> E[WattTime API]
    C --> F[ElectricityMaps API]
    C --> G[Job Scheduler Engine]
    
    subgraph "External APIs"
        E
        F
    end
    
    subgraph "Data Storage"
        D
        H[Carbon Intensity Cache]
        I[Job Queue]
    end
    
    subgraph "Core Logic"
        G
        J[Carbon Optimizer]
        K[Region Selector]
    end
```

---

## 🔄 Application Flow

### 1. **System Initialization**
```
📚 Load Configuration
├── WattTime API credentials
├── ElectricityMaps API tokens
├── PostgreSQL connection
└── Initialize database tables

🗄️ Database Setup
├── cloud_regions (AWS, GCP, Azure regions)
├── jobs (scheduled workloads)
├── carbon_intensity (real-time data)
└── carbon_savings (CO₂ tracking)
```

### 2. **Real-Time Carbon Data Collection**
```
🌍 Carbon APIs → Backend Service
├── WattTime API: Grid emissions data
├── ElectricityMaps: Regional carbon intensity
├── Fallback: Mock data if APIs unavailable
└── Cache: Store in PostgreSQL for performance

📊 Data Processing
├── Parse API responses
├── Normalize units (gCO₂/kWh)
├── Update database records
└── Calculate averages/trends
```

### 3. **Job Scheduling Workflow**
```
📥 User Request (via Dashboard)
├── Job details: CPU, memory, deadline
├── Priority level: low/medium/high/critical
├── Constraints: region, cost, latency
└── Submit to scheduler

🧠 Carbon-Aware Decision Engine
├── Fetch current carbon intensity for all regions
├── Calculate CO₂ impact for each region
├── Apply constraints (cost, latency, availability)
├── Optimize: Select greenest viable region
└── Schedule job with carbon savings calculation

✅ Job Execution
├── Store job in PostgreSQL
├── Update carbon savings metrics
├── Send confirmation to frontend
└── Monitor job status
```

### 4. **Dashboard Data Flow**
```
🖥️ Frontend Dashboard Requests
├── GET /api/stats → Overall statistics
├── GET /api/jobs → Recent jobs list
├── GET /api/regions → Available regions
├── GET /api/carbon/current → Live carbon data
└── POST /api/schedule/job → New job submission

📈 Real-time Updates (every 10 seconds)
├── Refresh carbon intensity data
├── Update job statistics
├── Calculate total CO₂ savings
└── Display best/worst regions
```

---

## 📂 Project Structure

```
carbon-aware-scheduler/
├── 🖥️ frontend/                    # React Dashboard
│   ├── src/
│   │   ├── components/
│   │   │   ├── SimpleDashboard.js  # Main dashboard UI
│   │   │   ├── Dashboard.js        # Advanced dashboard
│   │   │   └── Metrics.js          # Detailed metrics
│   │   └── services/
│   │       └── apiService.js       # API communication
│   └── package.json
│
├── ⚙️ backend/                     # Flask API Server
│   ├── simple_app.py               # Main application (ACTIVE)
│   ├── app.py                      # Advanced version
│   ├── config.py                   # WattTime credentials
│   ├── models.py                   # Database models
│   ├── setup_database.py           # DB initialization
│   ├── services/
│   │   └── real_carbon_api.py      # Carbon data service
│   └── requirements.txt
│
└── 📊 data/
    └── mock_carbon.json            # Fallback data
```

---

## 🔧 Technology Stack

### Backend
- **Flask**: Web framework
- **PostgreSQL**: Primary database
- **SQLAlchemy**: ORM for database operations
- **psycopg2**: PostgreSQL adapter
- **Requests**: HTTP client for external APIs

### Frontend
- **React**: User interface library
- **JavaScript**: Programming language
- **CSS**: Styling and responsive design

### External Services
- **WattTime API**: Real-time marginal emissions data
- **ElectricityMaps**: Carbon intensity by region
- **Cloud Providers**: AWS, GCP, Azure regions

---

## 🌊 Data Flow Diagram

```
1. Carbon Data Collection
   ┌─────────────┐    ┌──────────────┐    ┌─────────────┐
   │ WattTime    │───▶│ Backend      │───▶│ PostgreSQL  │
   │ API         │    │ Service      │    │ Database    │
   └─────────────┘    └──────────────┘    └─────────────┘
                            ▲
   ┌─────────────┐          │
   │ElectricityMaps│─────────┘
   │ API         │
   └─────────────┘

2. Job Scheduling
   ┌─────────────┐    ┌──────────────┐    ┌─────────────┐
   │ User        │───▶│ Scheduler    │───▶│ Job Queue   │
   │ Request     │    │ Engine       │    │             │
   └─────────────┘    └──────────────┘    └─────────────┘
                            │
                            ▼
                      ┌──────────────┐
                      │ Carbon       │
                      │ Optimizer    │
                      └──────────────┘

3. Dashboard Updates
   ┌─────────────┐    ┌──────────────┐    ┌─────────────┐
   │ React       │◀───│ REST API     │◀───│ Database    │
   │ Dashboard   │    │ Endpoints    │    │ Queries     │
   └─────────────┘    └──────────────┘    └─────────────┘
```

---

## 🎯 Key Features Implemented

### ✅ **Core Functionality**
- [x] Real-time carbon intensity monitoring
- [x] Intelligent job scheduling to greenest regions
- [x] CO₂ savings calculation and tracking
- [x] Multi-cloud support (AWS, GCP, Azure)
- [x] PostgreSQL database integration
- [x] RESTful API endpoints

### ✅ **Dashboard Features**
- [x] Live statistics display
- [x] Job scheduling interface
- [x] Carbon intensity by region
- [x] Historical job tracking
- [x] CO₂ savings metrics
- [x] Real-time data refresh

### ✅ **API Integration**
- [x] WattTime API connection
- [x] ElectricityMaps API support
- [x] Fallback mock data
- [x] Error handling and resilience

---

## 🚀 Deployment Flow

### Development Setup
```bash
# 1. Backend Setup
cd carbon-aware-scheduler/backend
pip install -r requirements.txt
python setup_database.py
python simple_app.py

# 2. Frontend Setup  
cd ../frontend
npm install
npm start

# 3. Access Application
# Dashboard: http://localhost:3000
# API: http://localhost:5000
```

### Production Considerations
- **Environment Variables**: Secure API key storage
- **Database**: Production PostgreSQL instance
- **Monitoring**: Prometheus/Grafana integration
- **Load Balancing**: Multi-instance deployment
- **HTTPS**: SSL/TLS encryption
- **Authentication**: User management system

---

## 🔄 Workflow Summary

1. **🌍 Data Collection**: Continuously fetch carbon intensity from APIs
2. **📊 Processing**: Store and analyze carbon data by region
3. **🎯 Optimization**: Find greenest regions for new workloads
4. **⚡ Scheduling**: Deploy jobs to optimal locations
5. **📈 Tracking**: Monitor CO₂ savings and efficiency
6. **🖥️ Visualization**: Display real-time insights on dashboard

---

## 🎯 Impact Metrics

- **CO₂ Reduction**: Automatic scheduling to low-carbon regions
- **Cost Optimization**: Balance carbon and cost considerations  
- **Efficiency Gains**: Real-time decision making
- **Transparency**: Clear visibility into environmental impact
- **Scalability**: Multi-cloud, multi-region support

---

This project demonstrates how intelligent scheduling can significantly reduce the carbon footprint of cloud computing while maintaining performance and cost efficiency! 🌱⚡
