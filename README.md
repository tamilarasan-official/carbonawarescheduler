# 🌱 Carbon-Aware Cloud Scheduler

An intelligent cloud workload scheduler that automatically deploys jobs to regions with the lowest carbon intensity, helping reduce the environmental impact of cloud computing.

![Carbon-Aware Scheduler Dashboard](https://img.shields.io/badge/Status-Active-green) ![Python](https://img.shields.io/badge/Python-3.13-blue) ![React](https://img.shields.io/badge/React-18-blue) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)

## 🎯 Overview

The Carbon-Aware Scheduler integrates with real-time carbon intensity APIs to make intelligent scheduling decisions, automatically routing workloads to cloud regions powered by renewable energy sources.

### Key Features

- ⚡ **Real-time Carbon Data**: Integration with WattTime and ElectricityMaps APIs
- 🌍 **Multi-cloud Support**: AWS, Google Cloud, and Azure regions
- 📊 **Live Dashboard**: React-based monitoring interface
- 💾 **PostgreSQL Database**: Persistent storage for jobs and carbon data
- 🔄 **Automatic Scheduling**: Intelligent job placement based on carbon intensity
- 📈 **CO₂ Tracking**: Monitor environmental impact and savings

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React         │    │   Flask         │    │   PostgreSQL    │
│   Dashboard     │◄──►│   Backend       │◄──►│   Database      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  Carbon APIs    │
                    │ WattTime +      │
                    │ ElectricityMaps │
                    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- Node.js 18+
- PostgreSQL 15+
- WattTime API account (free)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/tamilarasan-official/carbonawarescheduler.git
cd carbonawarescheduler
```

2. **Backend Setup**
```bash
cd backend
pip install -r requirements.txt

# Setup PostgreSQL database
python setup_database.py

# Configure API credentials in config.py
# Start the Flask server
python simple_app.py
```

3. **Frontend Setup**
```bash
cd ../frontend
npm install
npm start
```

4. **Access the Application**
- Dashboard: http://localhost:3000
- API: http://localhost:5000

## 📊 Dashboard Features

### Live Statistics
- **Total Jobs**: Number of scheduled workloads
- **CO₂ Saved**: Environmental impact reduction in kg
- **Avg Carbon**: Average carbon intensity across jobs
- **Best Region**: Currently optimal cloud region

### Real-time Monitoring
- Carbon intensity by region
- Job scheduling history
- Regional availability status
- Environmental impact metrics

## 🔧 API Endpoints

### Job Management
- `POST /api/schedule/job` - Schedule a new job
- `GET /api/jobs` - Retrieve all jobs
- `GET /api/stats` - Get scheduling statistics

### Carbon Data
- `GET /api/carbon/current` - Current carbon intensity
- `GET /api/carbon/forecast/<region>` - Regional forecasts
- `GET /api/carbon/best-region` - Optimal region recommendation

### Configuration
- `POST /api/config/api-keys` - Configure API credentials
- `GET /api/config/status` - Service status

## 🌍 Supported Regions

### AWS Regions
- us-east-1 (Virginia)
- us-west-2 (Oregon)  
- eu-west-1 (Ireland)
- eu-north-1 (Sweden)
- ap-southeast-2 (Sydney)

### Google Cloud Regions
- us-central1 (Iowa)
- europe-west1 (Belgium)
- asia-southeast1 (Singapore)

### Azure Regions  
- eastus (Virginia)
- westeurope (Netherlands)

## 📈 Environmental Impact

The scheduler helps reduce cloud computing carbon emissions by:

1. **Intelligent Routing**: Automatically selecting regions with lowest carbon intensity
2. **Real-time Optimization**: Continuous monitoring and adjustment
3. **Multi-cloud Strategy**: Leveraging the greenest options across providers
4. **Transparency**: Clear visibility into environmental impact

## 🛠️ Technology Stack

### Backend
- **Flask**: Web framework
- **PostgreSQL**: Database
- **SQLAlchemy**: ORM
- **WattTime API**: Carbon intensity data
- **ElectricityMaps**: Regional emissions data

### Frontend  
- **React**: User interface
- **JavaScript**: Application logic
- **CSS**: Responsive styling

## 📝 Configuration

### Environment Variables
```bash
# WattTime API
WATTTIME_USERNAME=your_username
WATTTIME_PASSWORD=your_password
WATTTIME_TOKEN=your_jwt_token

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/carbon_scheduler

# Flask
SECRET_KEY=your_secret_key
DEBUG=True
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [WattTime](https://watttime.org/) for carbon intensity data
- [ElectricityMaps](https://electricitymaps.com/) for regional emissions data
- The open-source community for excellent tools and libraries

## 📞 Support

For questions and support, please open an issue on GitHub or contact the maintainers.

---

**Made with 🌱 for a sustainable future**