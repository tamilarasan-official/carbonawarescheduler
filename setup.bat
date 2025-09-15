@echo off
REM Carbon-Aware Cloud Scheduler Setup Script for Windows

echo 🌱 Setting up Carbon-Aware Cloud Scheduler...

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed. Please install Docker Desktop first.
    pause
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose is not installed. Please install Docker Compose first.
    pause
    exit /b 1
)

REM Create environment file if it doesn't exist
if not exist .env (
    echo 📝 Creating environment file...
    copy env.example .env
    echo ⚠️  Please update .env file with your API keys and configuration.
)

REM Create necessary directories
echo 📁 Creating directories...
if not exist data\raw mkdir data\raw
if not exist data\processed mkdir data\processed
if not exist data\models mkdir data\models
if not exist monitoring\prometheus\rules mkdir monitoring\prometheus\rules
if not exist monitoring\grafana\dashboards mkdir monitoring\grafana\dashboards
if not exist monitoring\grafana\datasources mkdir monitoring\grafana\datasources
if not exist nginx\ssl mkdir nginx\ssl

REM Build and start services
echo 🔨 Building and starting services...
docker-compose build
docker-compose up -d

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 30 /nobreak >nul

REM Check service health
echo 🔍 Checking service health...

REM Check backend
curl -f http://localhost:5000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Backend is running
) else (
    echo ❌ Backend is not responding
)

REM Check frontend
curl -f http://localhost:3000 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Frontend is running
) else (
    echo ❌ Frontend is not responding
)

REM Check Prometheus
curl -f http://localhost:9090 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Prometheus is running
) else (
    echo ❌ Prometheus is not responding
)

REM Check Grafana
curl -f http://localhost:3001 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Grafana is running
) else (
    echo ❌ Grafana is not responding
)

echo.
echo 🎉 Setup complete!
echo.
echo 📊 Access your services:
echo    Frontend Dashboard: http://localhost:3000
echo    Backend API: http://localhost:5000
echo    Prometheus: http://localhost:9090
echo    Grafana: http://localhost:3001 (admin/admin)
echo.
echo 📚 Next steps:
echo    1. Update .env file with your API keys
echo    2. Configure cloud provider credentials
echo    3. Set up Kubernetes clusters
echo    4. Start scheduling carbon-aware jobs!
echo.
echo 🔧 To stop services: docker-compose down
echo 📝 To view logs: docker-compose logs -f
echo.
pause
