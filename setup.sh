#!/bin/bash

# Carbon-Aware Cloud Scheduler Setup Script

echo "🌱 Setting up Carbon-Aware Cloud Scheduler..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create environment file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating environment file..."
    cp env.example .env
    echo "⚠️  Please update .env file with your API keys and configuration."
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data/raw data/processed data/models
mkdir -p monitoring/prometheus/rules
mkdir -p monitoring/grafana/dashboards
mkdir -p monitoring/grafana/datasources
mkdir -p nginx/ssl

# Set permissions
chmod +x setup.sh
chmod +x scripts/*.sh 2>/dev/null || true

# Build and start services
echo "🔨 Building and starting services..."
docker-compose build
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 30

# Check service health
echo "🔍 Checking service health..."

# Check backend
if curl -f http://localhost:5000/health > /dev/null 2>&1; then
    echo "✅ Backend is running"
else
    echo "❌ Backend is not responding"
fi

# Check frontend
if curl -f http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ Frontend is running"
else
    echo "❌ Frontend is not responding"
fi

# Check Prometheus
if curl -f http://localhost:9090 > /dev/null 2>&1; then
    echo "✅ Prometheus is running"
else
    echo "❌ Prometheus is not responding"
fi

# Check Grafana
if curl -f http://localhost:3001 > /dev/null 2>&1; then
    echo "✅ Grafana is running"
else
    echo "❌ Grafana is not responding"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📊 Access your services:"
echo "   Frontend Dashboard: http://localhost:3000"
echo "   Backend API: http://localhost:5000"
echo "   Prometheus: http://localhost:9090"
echo "   Grafana: http://localhost:3001 (admin/admin)"
echo ""
echo "📚 Next steps:"
echo "   1. Update .env file with your API keys"
echo "   2. Configure cloud provider credentials"
echo "   3. Set up Kubernetes clusters"
echo "   4. Start scheduling carbon-aware jobs!"
echo ""
echo "🔧 To stop services: docker-compose down"
echo "📝 To view logs: docker-compose logs -f"
