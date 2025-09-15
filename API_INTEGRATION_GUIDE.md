# 🌱 Carbon-Aware Scheduler - Real API Integration Guide

## 🎉 **Real Carbon Data Integration Complete!**

Your Carbon-Aware Scheduler now integrates with **ElectricityMaps** and **WattTime** APIs for real-time carbon intensity data!

## 🔧 **API Services Integrated**

### 1. **ElectricityMaps API**
- **Purpose**: Real-time and historical carbon intensity data
- **Endpoint**: `https://api.electricitymaps.com/v3`
- **Signup**: https://electricitymaps.com/
- **Features**: Live carbon intensity, historical data, zone coverage

### 2. **WattTime API** 
- **Purpose**: Marginal emissions data and forecasts
- **Endpoint**: `https://api.watttime.org`
- **Signup**: https://www.watttime.org/
- **Features**: CO2 MOER signals, forecasts, regional mapping

## 🔑 **Setup API Keys**

### Method 1: Environment Variables
```bash
# Copy the example config
cp backend/config.example .env

# Edit .env file with your credentials
ELECTRICITYMAPS_API_TOKEN=your_token_here
WATTTIME_USERNAME=your_username
WATTTIME_PASSWORD=your_password
```

### Method 2: API Configuration Endpoint
```bash
# Configure via API (for testing)
curl -X POST http://127.0.0.1:5000/api/config/api-keys \
  -H "Content-Type: application/json" \
  -d '{
    "electricitymaps_token": "your_token_here",
    "watttime_username": "your_username", 
    "watttime_password": "your_password"
  }'
```

## 🌍 **Supported Cloud Regions**

| Cloud Region | Provider | ElectricityMaps Zone | WattTime Coverage |
|--------------|----------|---------------------|-------------------|
| `us-east-1` | AWS | US-VA | ✅ Virginia |
| `us-west-2` | AWS | US-NW-PACW | ✅ Oregon |
| `eu-west-1` | AWS | IE | ✅ Ireland |
| `eu-north-1` | AWS | SE | ✅ Sweden |
| `ap-southeast-2` | AWS | AUS-NSW | ✅ Australia |
| `us-central1` | GCP | US-MIDW-MISO | ✅ Iowa |
| `europe-west1` | GCP | BE | ✅ Belgium |
| `asia-southeast1` | GCP | SG | ✅ Singapore |
| `eastus` | Azure | US-VA | ✅ Virginia |
| `westeurope` | Azure | NL | ✅ Netherlands |

## 🚀 **New API Endpoints**

### **Configuration & Status**

#### Check API Configuration
```bash
GET /api/config/status
```
**Response:**
```json
{
  "status": "success",
  "api_services": {
    "electricitymaps": {
      "configured": true,
      "endpoint": "https://api.electricitymaps.com/v3"
    },
    "watttime": {
      "configured": true,
      "endpoint": "https://api.watttime.org"
    }
  },
  "supported_regions": ["us-east-1", "us-west-2", "eu-west-1", ...],
  "cache_ttl_seconds": 300
}
```

### **Enhanced Carbon Data**

#### Get Current Carbon Intensity (Enhanced)
```bash
GET /api/carbon/current
```
**Response:**
```json
{
  "status": "success",
  "data": {
    "us-east-1": {
      "intensity": 245.5,
      "timestamp": "2025-09-11T07:00:00Z",
      "source": "ElectricityMaps",
      "units": "gCO2/kWh"
    },
    "eu-north-1": {
      "intensity": 89.2,
      "timestamp": "2025-09-11T07:00:00Z", 
      "source": "WattTime",
      "units": "gCO2/kWh"
    }
  },
  "sources": ["ElectricityMaps", "WattTime", "Fallback"]
}
```

#### Get Carbon Forecast
```bash
GET /api/carbon/forecast/us-east-1?hours=24
```
**Response:**
```json
{
  "status": "success",
  "region": "us-east-1",
  "forecast": [
    {
      "timestamp": "2025-09-11T08:00:00Z",
      "intensity": 245.5,
      "source": "WattTime",
      "units": "gCO2/kWh"
    },
    {
      "timestamp": "2025-09-11T09:00:00Z", 
      "intensity": 189.3,
      "source": "WattTime",
      "units": "gCO2/kWh"
    }
  ],
  "hours": 24,
  "count": 24
}
```

#### Find Best (Greenest) Region
```bash
GET /api/carbon/best-region
GET /api/carbon/best-region?regions=us-east-1&regions=eu-west-1
```
**Response:**
```json
{
  "status": "success",
  "best_region": "eu-north-1",
  "carbon_intensity": 89.2,
  "timestamp": "2025-09-11T07:00:00Z"
}
```

## 🔄 **Fallback Strategy**

The system uses a robust 3-tier fallback approach:

1. **Primary**: ElectricityMaps API (real-time data)
2. **Secondary**: WattTime API (backup with MOER data) 
3. **Tertiary**: Mock data (ensures system always works)

## 📊 **Data Sources & Accuracy**

### **ElectricityMaps**
- ✅ **High accuracy**: Direct from grid operators
- ✅ **Real-time**: Updated every 5-15 minutes
- ✅ **Global coverage**: 200+ regions
- ⚠️ **Rate limits**: 1000 requests/day (free tier)

### **WattTime**
- ✅ **Marginal emissions**: MOER data for scheduling decisions
- ✅ **Forecasting**: 24-72 hour predictions
- ✅ **North America focus**: Excellent US coverage
- ⚠️ **Rate limits**: 3000 requests/5 minutes

## 🧪 **Testing the Integration**

### Test Real Data Fetching
```bash
# 1. Check configuration status
curl http://127.0.0.1:5000/api/config/status

# 2. Get real carbon data  
curl http://127.0.0.1:5000/api/carbon/current

# 3. Find greenest region
curl http://127.0.0.1:5000/api/carbon/best-region

# 4. Get forecast for region
curl http://127.0.0.1:5000/api/carbon/forecast/us-east-1?hours=12

# 5. Schedule job with real data
curl -X POST http://127.0.0.1:5000/api/schedule/job \
  -H "Content-Type: application/json" \
  -d '{"name": "real-carbon-job", "cpu_cores": 4, "memory_gb": 8}'
```

## 🎯 **Benefits of Real API Integration**

### **Accuracy**
- **Real carbon intensity** from actual grid operators
- **Live updates** every 5-15 minutes
- **Accurate scheduling** based on actual renewable energy availability

### **Intelligence** 
- **Forecasting**: Schedule jobs for future low-carbon windows
- **Regional optimization**: Find truly greenest regions globally
- **Marginal emissions**: Use MOER data for precise impact calculations

### **Reliability**
- **Multiple data sources** for redundancy
- **Automatic fallback** if APIs are unavailable
- **Caching** to reduce API calls and improve performance

## 🔮 **Advanced Features**

### **Smart Scheduling**
```python
# The scheduler now automatically:
# 1. Fetches real carbon data from APIs
# 2. Finds the region with lowest actual carbon intensity  
# 3. Calculates real CO2 savings
# 4. Updates every 5 minutes with fresh data
```

### **Forecasting Support**
```python
# Use forecast data for better scheduling
forecast = get_carbon_forecast("us-east-1", hours=24)
best_time = min(forecast, key=lambda x: x['intensity'])
schedule_job_at(best_time['timestamp'])
```

### **Multi-Provider Intelligence**
```python
# Combines data from multiple sources for best accuracy
# ElectricityMaps: European data excellent
# WattTime: North American MOER data excellent  
# Fallback: Always works, reasonable estimates
```

## 🌟 **Next Steps**

1. **Get API Keys**: Sign up for ElectricityMaps and/or WattTime
2. **Configure**: Add your API keys via environment or API endpoint
3. **Test**: Use the new endpoints to see real carbon data
4. **Schedule**: Start scheduling jobs with real carbon awareness!
5. **Monitor**: Watch your actual CO₂ savings accumulate

## 📈 **Impact**

With real API integration, your Carbon-Aware Scheduler now provides:
- **Accurate carbon tracking** from real grid data
- **Intelligent region selection** based on actual renewable energy
- **Precise CO₂ impact** calculations
- **Global coverage** across major cloud providers
- **Future-ready scheduling** with forecast capabilities

**🎊 Your scheduler is now connected to the real world and making genuine environmental impact!** 🌱
