# Docker Deployment Guide for AI Agent Discovery

This guide provides comprehensive instructions for deploying the AI Agent Discovery system using Docker.

## Overview

The AI Agent Discovery system consists of the following components:

- **Backend API** (FastAPI + Python)
- **Frontend** (React + Nginx)
- **MongoDB** (Database)
- **Redis** (Cache & Message Broker)
- **Celery Worker** (Background Tasks)
- **Celery Beat** (Task Scheduler)
- **Celery Flower** (Task Monitoring)
- **Nginx** (Reverse Proxy - Optional)
- **Prometheus** (Metrics - Optional)
- **Grafana** (Dashboards - Optional)

## Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- At least 4GB RAM
- At least 10GB disk space

## Quick Start

### 1. Build Images

```bash
# Build all Docker images
./scripts/docker-build.sh

# Or build manually
docker-compose build
```

### 2. Start Services

```bash
# Start in production mode
./scripts/docker-start.sh start production

# Start in development mode
./scripts/docker-start.sh start dev

# Start with monitoring stack
./scripts/docker-start.sh monitoring production
```

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8005/api/v1
- **Flower (Task Monitor)**: http://localhost:5555
- **MongoDB**: mongodb://admin:password@localhost:27017/ai_agent_discovery

## Docker Compose Files

### Production (`docker-compose.yml`)
- Optimized for production deployment
- Uses production Dockerfile targets
- Includes health checks and resource limits
- Persistent volumes for data

### Development (`docker-compose.dev.yml`)
- Optimized for development
- Mounts source code for hot reload
- Uses development Dockerfile targets
- Different ports to avoid conflicts
- Faster scan intervals for testing

## Service Configuration

### Backend API
- **Port**: 8005 (production), 8006 (development)
- **Health Check**: `/health`
- **Environment**: Production/Development
- **Resources**: 1GB RAM, 0.5 CPU

### Frontend
- **Port**: 3000 (production), 3001 (development)
- **Health Check**: `/health`
- **Build**: Multi-stage with Nginx
- **Resources**: 256MB RAM, 0.1 CPU

### MongoDB
- **Port**: 27017 (production), 27018 (development)
- **Database**: `ai_agent_discovery`
- **Authentication**: admin/password
- **Initialization**: Automatic with collections and indexes

### Redis
- **Port**: 6379 (production), 6380 (development)
- **Password**: redis_password
- **Persistence**: AOF enabled

### Celery Worker
- **Concurrency**: 4 (production), 2 (development)
- **Pool**: prefork
- **Resources**: 2GB RAM, 1 CPU

### Celery Beat
- **Schedule**: Configurable via environment
- **Resources**: 512MB RAM, 0.25 CPU

### Celery Flower
- **Port**: 5555 (production), 5556 (development)
- **Authentication**: admin/flower_password

## Environment Variables

### Required Variables
```bash
# Database
DATABASE_URL=mongodb://admin:password@mongodb:27017/ai_agent_discovery?authSource=admin
MONGODB_DATABASE=ai_agent_discovery

# Redis
REDIS_URL=redis://:redis_password@redis:6379/0

# API
API_PREFIX=/api/v1
SECRET_KEY=your-secret-key-change-this-in-production
JWT_SECRET=your-jwt-secret-change-this-in-production
```

### Optional Variables
```bash
# Monitoring
ENABLE_METRICS=true
METRICS_PORT=9090

# Discovery
MAX_CONCURRENT_SCANS=5
SCAN_TIMEOUT_SECONDS=30
AUTO_SCAN_ENABLED=false
AUTO_SCAN_FREQUENCY=1_hour

# Celery
CELERY_WORKER_POOL=prefork
CELERY_WORKER_CONCURRENCY=4
```

## Management Scripts

### Build Script (`scripts/docker-build.sh`)
```bash
# Build all images
./scripts/docker-build.sh

# Build specific service
docker build -t aadc-backend:latest ./backend
```

### Start Script (`scripts/docker-start.sh`)
```bash
# Start production services
./scripts/docker-start.sh start production

# Start development services
./scripts/docker-start.sh start dev

# Start with monitoring
./scripts/docker-start.sh monitoring production
```

### Stop Script (`scripts/docker-stop.sh`)
```bash
# Stop services
./scripts/docker-stop.sh stop production

# Stop and clean volumes
./scripts/docker-stop.sh clean production

# Stop and remove everything
./scripts/docker-stop.sh remove production

# Show status
./scripts/docker-stop.sh status
```

## Monitoring

### Prometheus (Optional)
- **Port**: 9090
- **Configuration**: `monitoring/prometheus.yml`
- **Data**: Persistent volume

### Grafana (Optional)
- **Port**: 3001
- **Login**: admin/admin123
- **Dashboards**: Pre-configured dashboards
- **Data**: Persistent volume

### Flower (Task Monitoring)
- **Port**: 5555 (production), 5556 (development)
- **Login**: admin/flower_password
- **Features**: Task monitoring, worker management

## Data Persistence

### Volumes
- `mongodb_data`: MongoDB data
- `redis_data`: Redis data
- `backend_logs`: Backend application logs
- `celery_logs`: Celery worker logs
- `celery_beat_logs`: Celery beat logs
- `celery_flower_logs`: Flower logs
- `nginx_logs`: Nginx logs

### Backup
```bash
# Backup MongoDB
docker exec aadc-mongodb mongodump --out /backup

# Backup volumes
docker run --rm -v aadc_mongodb_data:/data -v $(pwd):/backup alpine tar czf /backup/mongodb-backup.tar.gz /data
```

## Troubleshooting

### Common Issues

1. **Port Conflicts**
   - Check if ports are already in use
   - Use different ports in development mode

2. **Memory Issues**
   - Increase Docker memory limit
   - Reduce worker concurrency

3. **Database Connection**
   - Check MongoDB is running
   - Verify connection string
   - Check network connectivity

4. **Build Failures**
   - Check Dockerfile syntax
   - Verify file paths
   - Check build context

### Logs
```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f celery-worker

# View logs with timestamps
docker-compose logs -f -t
```

### Debugging
```bash
# Enter container
docker exec -it aadc-backend bash

# Check service status
docker-compose ps

# Check resource usage
docker stats

# Check network
docker network ls
docker network inspect aadc_aadc-network
```

## Security Considerations

### Production Deployment
1. Change default passwords
2. Use environment files for secrets
3. Enable SSL/TLS
4. Configure firewall rules
5. Regular security updates
6. Monitor logs for suspicious activity

### Secrets Management
```bash
# Use Docker secrets
echo "your-secret-key" | docker secret create secret_key -
echo "your-jwt-secret" | docker secret create jwt_secret -
```

## Scaling

### Horizontal Scaling
```bash
# Scale Celery workers
docker-compose up -d --scale celery-worker=3

# Scale backend (with load balancer)
docker-compose up -d --scale backend=2
```

### Resource Limits
```yaml
deploy:
  resources:
    limits:
      memory: 1G
      cpus: '0.5'
    reservations:
      memory: 512M
      cpus: '0.25'
```

## Performance Tuning

### MongoDB
- Configure indexes
- Set appropriate memory limits
- Use replica sets for production

### Redis
- Configure memory policy
- Use persistence appropriately
- Monitor memory usage

### Celery
- Adjust worker concurrency
- Use appropriate pool type
- Monitor task queue length

## Maintenance

### Updates
```bash
# Pull latest images
docker-compose pull

# Rebuild and restart
docker-compose up -d --build
```

### Cleanup
```bash
# Remove unused images
docker image prune

# Remove unused volumes
docker volume prune

# Remove unused networks
docker network prune
```

## Support

For issues and questions:
1. Check the logs
2. Review this documentation
3. Check GitHub issues
4. Contact the development team
