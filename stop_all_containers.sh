#!/bin/bash

# Stop All Docker Containers Script
# This script stops all running Docker containers and cleans up

echo "🛑 Stopping all Docker containers..."

# Stop all running containers
echo "📦 Stopping all running containers..."
docker stop $(docker ps -q) 2>/dev/null || echo "No running containers to stop"

# Remove all stopped containers
echo "🗑️  Removing all stopped containers..."
docker rm $(docker ps -aq) 2>/dev/null || echo "No containers to remove"

# Remove all unused images (optional - uncomment if needed)
# echo "🧹 Removing unused images..."
# docker image prune -f

# Remove all unused volumes (optional - uncomment if needed)
# echo "🧹 Removing unused volumes..."
# docker volume prune -f

# Remove all unused networks (optional - uncomment if needed)
# echo "🧹 Removing unused networks..."
# docker network prune -f

echo "✅ All Docker containers stopped and cleaned up!"
echo "📊 Current Docker status:"
docker ps -a

