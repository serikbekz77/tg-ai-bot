#!/bin/bash
# Docker Rebuild Script for Vectra AI Bot
# This script completely removes containers, images, and rebuilds from scratch

echo "=== Vectra AI Bot - Complete Docker Rebuild ==="
echo ""

# Step 1: Stop and remove containers
echo "Step 1: Stopping and removing containers..."
docker-compose down

# Step 2: Remove the bot image (keep postgres image as it's from registry)
echo "Step 2: Removing bot image..."
docker rmi vercta-ai-bot 2>/dev/null || true
docker rmi $(docker images -q vercta-ai-bot) 2>/dev/null || true

# Step 3: Rebuild without cache
echo "Step 3: Rebuilding images without cache..."
docker-compose build --no-cache

if [ $? -ne 0 ]; then
    echo "Error: Build failed!"
    exit 1
fi

# Step 4: Start containers
echo "Step 4: Starting containers..."
docker-compose up -d

if [ $? -ne 0 ]; then
    echo "Error: Failed to start containers!"
    exit 1
fi

# Step 5: Show status
echo ""
echo "Step 5: Container status:"
docker-compose ps

echo ""
echo "=== Rebuild Complete! ==="
echo "View logs with: docker-compose logs -f bot"

