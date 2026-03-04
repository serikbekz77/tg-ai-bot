# Docker Rebuild Script for Vectra AI Bot
# This script completely removes containers, images, and rebuilds from scratch

Write-Host "=== Vectra AI Bot - Complete Docker Rebuild ===" -ForegroundColor Cyan
Write-Host ""

# Step 1: Stop and remove containers
Write-Host "Step 1: Stopping and removing containers..." -ForegroundColor Yellow
docker-compose down
if ($LASTEXITCODE -ne 0) {
    Write-Host "Warning: docker-compose down had issues, continuing anyway..." -ForegroundColor Yellow
}

# Step 2: Remove the bot image (keep postgres image as it's from registry)
Write-Host "Step 2: Removing bot image..." -ForegroundColor Yellow
docker rmi vercta-ai-bot 2>$null
docker rmi $(docker images -q vercta-ai-bot) 2>$null

# Step 3: Rebuild without cache
Write-Host "Step 3: Rebuilding images without cache..." -ForegroundColor Yellow
docker-compose build --no-cache

if ($LASTEXITCODE -ne 0) {
    Write-Host "Error: Build failed!" -ForegroundColor Red
    exit 1
}

# Step 4: Start containers
Write-Host "Step 4: Starting containers..." -ForegroundColor Yellow
docker-compose up -d

if ($LASTEXITCODE -ne 0) {
    Write-Host "Error: Failed to start containers!" -ForegroundColor Red
    exit 1
}

# Step 5: Show status
Write-Host ""
Write-Host "Step 5: Container status:" -ForegroundColor Yellow
docker-compose ps

Write-Host ""
Write-Host "=== Rebuild Complete! ===" -ForegroundColor Green
Write-Host "View logs with: docker-compose logs -f bot" -ForegroundColor Cyan

