#!/bin/bash

# Start QulayJoy Project Script
# This script starts the QulayJoy project using Docker Compose

echo "🚀 Starting QulayJoy project..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "Please create a .env file with the following variables:"
    echo "DB_NAME=qulayjoy"
    echo "DB_USER=qulayjoy_user"
    echo "DB_PASSWORD=your_password"
    echo "SECRET_KEY=your_secret_key"
    echo "DEBUG=True"
    exit 1
fi

# Build and start the project
echo "🔨 Building and starting services..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if services are running
echo "📊 Checking service status..."
docker-compose ps

# Show logs
echo "📋 Recent logs:"
docker-compose logs --tail=20

echo "✅ QulayJoy project started!"
echo "🌐 Web service available at: http://localhost:8000"
echo "📊 Database: PostgreSQL with PostGIS"
echo "🔄 Redis: Available for caching"

# Show useful commands
echo ""
echo "🔧 Useful commands:"
echo "  View logs: docker-compose logs -f"
echo "  Stop project: docker-compose down"
echo "  Restart: docker-compose restart"
echo "  Access web container: docker-compose exec web bash"
echo "  Access database: docker-compose exec db psql -U qulayjoy_user -d qulayjoy"

