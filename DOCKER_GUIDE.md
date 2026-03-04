# Docker Rebuild Guide for Vectra AI Bot

## Understanding Docker Containers vs Images

**The Problem:** When you make code changes, just restarting containers (`docker-compose down` then `docker-compose up`) doesn't rebuild the image with your new code. The code is baked into the image when it's built.

**The Solution:** You need to rebuild the image, not just restart containers.

## Quick Commands Reference

### Option 1: Complete Rebuild (Recommended for Code Changes)

```powershell
# Windows PowerShell
.\docker-rebuild.ps1

# Or manually:
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

```bash
# Linux/Mac
chmod +x docker-rebuild.sh
./docker-rebuild.sh

# Or manually:
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Option 2: Just Rebuild Bot (Faster, Keeps Database)

```powershell
# Stop only the bot container
docker-compose stop bot

# Remove bot container and image
docker-compose rm -f bot
docker rmi vercta-ai-bot

# Rebuild and start
docker-compose build --no-cache bot
docker-compose up -d
```

### Option 3: Nuclear Option (Delete Everything Including Database)

⚠️ **WARNING: This deletes all your database data!**

```powershell
# Stop and remove everything
docker-compose down -v

# Remove all images
docker rmi vercta-ai-bot
docker rmi postgres:15-alpine  # Optional, will re-download

# Rebuild from scratch
docker-compose build --no-cache
docker-compose up -d
```

## Step-by-Step Explanation

### 1. `docker-compose down`
- Stops running containers
- Removes containers
- **Does NOT remove images or volumes**

### 2. `docker-compose build --no-cache`
- Rebuilds the Docker image from scratch
- `--no-cache` ensures it doesn't use cached layers
- Copies your latest code into the image

### 3. `docker-compose up -d`
- Creates new containers from the rebuilt images
- Starts them in detached mode

## Development Workflow

### For Code Changes:

1. **Make your code changes**
2. **Rebuild the image:**
   ```powershell
   docker-compose build --no-cache bot
   docker-compose up -d bot
   ```
3. **Check logs:**
   ```powershell
   docker-compose logs -f bot
   ```

### For Database Changes (Schema/Migrations):

1. **Stop containers:**
   ```powershell
   docker-compose down
   ```
2. **Remove database volume (⚠️ deletes data):**
   ```powershell
   docker volume rm vercta-ai_postgres_data
   ```
3. **Start fresh:**
   ```powershell
   docker-compose up -d
   ```

## Useful Commands

### View Running Containers
```powershell
docker-compose ps
# or
docker ps
```

### View Logs
```powershell
# All services
docker-compose logs -f

# Just bot
docker-compose logs -f bot

# Last 100 lines
docker-compose logs --tail=100 bot
```

### Execute Commands in Container
```powershell
# Access bot container shell
docker exec -it Vectra_bot bash

# Access database
docker exec -it Vectra_db psql -U postgres -d Vectra_bot
```

### Check Image Sizes
```powershell
docker images
```

### Remove Unused Images/Containers
```powershell
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove everything unused (images, containers, networks, volumes)
docker system prune -a
```

## Development Mode (Hot Reload)

For faster development, you can enable volume mounting in `docker-compose.yml`:

```yaml
bot:
  # ... existing config ...
  volumes:
    - ./bot:/app/bot  # Mounts your local code into container
```

Then you only need to restart the container (not rebuild) for code changes:
```powershell
docker-compose restart bot
```

**Note:** This is commented out in your current `docker-compose.yml` for production safety.

## Troubleshooting

### "Port already in use"
```powershell
# Find what's using port 5432
netstat -ano | findstr :5432

# Or change port in docker-compose.yml
ports:
  - "5433:5432"  # Use 5433 instead
```

### "Image not found"
```powershell
# Rebuild the image
docker-compose build --no-cache
```

### "Container name already exists"
```powershell
# Force remove
docker-compose rm -f
docker-compose up -d
```

### Changes not applying?
1. Make sure you rebuilt: `docker-compose build --no-cache`
2. Check logs: `docker-compose logs bot`
3. Verify code is in image: `docker exec Vectra_bot cat /app/bot/main.py`

## Summary

**For code changes, always rebuild:**
```powershell
docker-compose build --no-cache bot
docker-compose up -d bot
```

**For complete fresh start:**
```powershell
.\docker-rebuild.ps1  # Windows
# or
./docker-rebuild.sh   # Linux/Mac
```

