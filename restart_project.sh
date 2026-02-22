#!/bin/bash

# Restart QulayJoy Project Script
# This script stops all containers and restarts the QulayJoy project

echo "🔄 Restarting QulayJoy project..."

# Stop all containers first
echo "🛑 Stopping all Docker containers..."
docker stop $(docker ps -q) 2>/dev/null || echo "No running containers to stop"

# Remove all stopped containers
echo "🗑️  Removing all stopped containers..."
docker rm $(docker ps -aq) 2>/dev/null || echo "No containers to remove"

# Wait a moment
sleep 2

# Start the project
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

echo "✅ QulayJoy project restarted successfully!"
echo "🌐 Web service available at: http://localhost:8000"
echo "📊 Database: PostgreSQL with PostGIS"
echo "🔄 Redis: Available for caching"

# Show useful commands
echo ""
echo "🔧 Useful commands:"
echo "  View logs: docker-compose logs -f"
echo "  Stop project: docker-compose down"
echo "  Access web container: docker-compose exec web bash"
echo "  Access database: docker-compose exec db psql -U qulayjoy_user -d qulayjoy"

