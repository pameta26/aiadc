# 🐳 Docker Setup Guide - AI Agent Discovery & Catalog

## 📋 Overview

This guide provides comprehensive instructions for building and launching the AI Agent Discovery & Catalog (AADC) system using Docker Compose. The setup includes both frontend and backend services with proper configuration management.

## 🚀 Quick Start

### **Prerequisites**
- Docker (20.10+)
- Docker Compose (2.0+)
- 4GB+ RAM available
- 10GB+ disk space

### **One-Command Launch**
```bash
./build.sh
```

This will:
- ✅ Check all requirements
- ✅ Create necessary directories
- ✅ Validate configuration
- ✅ Build all Docker images
- ✅ Start all services
- ✅ Show service status and URLs

## 📁 Project Structure

```
ai-agent-discovery/
├── docker-compose.yml          # Main Docker Compose configuration
├── build.sh                    # Build and launch script
├── env.production              # Environment configuration
├── backend/
│   ├── Dockerfile              # Backend image configuration
│   ├── requirements.txt        # Python dependencies
│   └── app/                    # Backend application code
├── frontend/
│   ├── Dockerfile              # Frontend image configuration
│   ├── package.json            # Node.js dependencies
│   ├── nginx.conf              # Nginx configuration
│   └── src/                    # Frontend application code
├── nginx/
│   ├── nginx.conf              # Main Nginx configuration
│   └── conf.d/                 # Nginx site configurations
├── monitoring/
│   ├── prometheus.yml          # Prometheus configuration
│   └── grafana/                # Grafana dashboards and datasources
└── logs/                       # Application logs directory
```

## 🔧 Configuration Files

### **Environment Configuration (`env.production`)**
```bash
# Database Configuration
DATABASE_URL=mongodb+srv://aadc_db_user:iR5jQciB0lF3mXkQ@aadc.jkxj8lt.mongodb.net/
MONGODB_DATABASE=ai_agent_discovery

# Redis Configuration
REDIS_URL=redis://redis:6379

# API Configuration
API_PREFIX=/api/v1
LOG_LEVEL=INFO

# Security (CHANGE THESE!)
SECRET_KEY=your-secret-key-change-this-in-production
JWT_SECRET=your-jwt-secret-change-this-in-production

# Celery Configuration
CELERY_WORKER_POOL=prefork
CELERY_WORKER_CONCURRENCY=4
```

### **Docker Compose Services**

| Service | Port | Description | Dependencies |
|---------|------|-------------|--------------|
| **backend** | 8005 | FastAPI application | Redis, Elasticsearch |
| **frontend** | 3000 | React application | Backend |
| **redis** | 6379 | Cache and message broker | None |
| **elasticsearch** | 9200 | Search and analytics | None |
| **celery-worker** | - | Background task processor | Redis, Backend |
| **celery-beat** | - | Task scheduler | Redis, Backend |
| **celery-flower** | 5555 | Task monitoring | Redis, Backend |
| **nginx** | 80, 443 | Reverse proxy | Frontend, Backend |

## 🏗️ Build Process

### **Backend Image Build**
```dockerfile
FROM python:3.11-slim
# Multi-stage build with:
# - System dependencies (gcc, curl, procps)
# - Python dependencies from requirements.txt
# - Configuration file mounting
# - Non-root user for security
# - Health checks
```

### **Frontend Image Build**
```dockerfile
# Multi-stage build:
# Stage 1: Node.js build environment
# - Install dependencies
# - Build React application
# - Create production environment config
# Stage 2: Nginx production server
# - Serve static files
# - Configure reverse proxy
# - Add health checks
```

## 🚀 Launch Options

### **1. Complete Setup (Recommended)**
```bash
./build.sh
```

### **2. Build Only**
```bash
./build.sh build
```

### **3. Start Services**
```bash
./build.sh start
```

### **4. Stop Services**
```bash
./build.sh stop
```

### **5. View Logs**
```bash
./build.sh logs
```

### **6. Service Status**
```bash
./build.sh status
```

### **7. Clean Up**
```bash
./build.sh clean
```

## 🌐 Service URLs

### **Core Services**
- **Frontend Application**: http://localhost:3000
- **Backend API**: http://localhost:8005
- **API Documentation**: http://localhost:8005/docs
- **Health Check**: http://localhost:8005/health

### **Monitoring & Management**
- **Celery Flower**: http://localhost:5555
- **Prometheus** (optional): http://localhost:9090
- **Grafana** (optional): http://localhost:3001

### **Optional Services**
- **Nginx Proxy**: http://localhost:80
- **Elasticsearch**: http://localhost:9200
- **Redis**: localhost:6379

## 📊 Monitoring & Logs

### **Service Logs**
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f celery-worker
```

### **Log Locations**
- **Backend**: `./logs/backend/`
- **Celery Worker**: `./logs/celery/`
- **Celery Beat**: `./logs/celery-beat/`
- **Celery Flower**: `./logs/celery-flower/`
- **Nginx**: `./logs/nginx/`

### **Health Checks**
```bash
# Backend health
curl http://localhost:8005/health

# Frontend health
curl http://localhost:3000/health.html

# Celery worker status
curl http://localhost:5555/api/workers
```

## 🔧 Configuration Management

### **Environment Variables**
The system uses a centralized environment configuration approach:

1. **Primary Config**: `env.production` file
2. **Mount Points**: Configuration files mounted as volumes
3. **Runtime Override**: Environment variables can override file settings

### **Configuration Files**
- **Backend Config**: `./backend/app/config/`
- **Frontend Config**: Built into image during build
- **Nginx Config**: `./nginx/`
- **Monitoring Config**: `./monitoring/`

### **Volume Mounts**
```yaml
volumes:
  # Configuration files (read-only)
  - ./env.production:/app/config/env.production:ro
  - ./backend/app/config:/app/config:ro
  
  # System directories for scanning (read-only)
  - /var/log:/var/log:ro
  - /proc:/proc:ro
  - /sys:/sys:ro
  
  # Application logs
  - ./logs/backend:/app/logs
```

## 🛠️ Development vs Production

### **Development Mode**
```bash
# Use development environment
export ENVIRONMENT=development
./build.sh
```

### **Production Mode**
```bash
# Use production environment (default)
export ENVIRONMENT=production
./build.sh
```

### **Production Profiles**
```bash
# Start with monitoring
docker-compose --profile monitoring up -d

# Start with nginx proxy
docker-compose --profile production up -d

# Start with all optional services
docker-compose --profile monitoring --profile production up -d
```

## 🔒 Security Considerations

### **Container Security**
- ✅ Non-root users in containers
- ✅ Read-only configuration mounts
- ✅ Minimal base images
- ✅ No unnecessary packages

### **Network Security**
- ✅ Internal Docker network
- ✅ Rate limiting in Nginx
- ✅ CORS configuration
- ✅ Security headers

### **Data Security**
- ✅ Environment variables for secrets
- ✅ Volume isolation
- ✅ No secrets in images

## 🚨 Troubleshooting

### **Common Issues**

#### **1. Port Conflicts**
```bash
# Check what's using the ports
netstat -tulpn | grep :8005
netstat -tulpn | grep :3000

# Stop conflicting services
sudo systemctl stop apache2  # or nginx
```

#### **2. Permission Issues**
```bash
# Fix log directory permissions
sudo chown -R $USER:$USER logs/

# Fix Docker permissions
sudo usermod -aG docker $USER
```

#### **3. Memory Issues**
```bash
# Check available memory
free -h

# Increase Docker memory limit
# Docker Desktop: Settings > Resources > Memory
```

#### **4. Build Failures**
```bash
# Clean build cache
docker system prune -a

# Rebuild without cache
docker-compose build --no-cache
```

### **Service-Specific Issues**

#### **Backend Won't Start**
```bash
# Check backend logs
docker-compose logs backend

# Common causes:
# - MongoDB connection issues
# - Missing environment variables
# - Port conflicts
```

#### **Frontend Build Fails**
```bash
# Check frontend build logs
docker-compose build frontend

# Common causes:
# - Node.js version issues
# - npm dependency conflicts
# - Build timeout
```

#### **Celery Workers Not Processing**
```bash
# Check worker logs
docker-compose logs celery-worker

# Check Redis connection
docker-compose exec redis redis-cli ping

# Restart workers
docker-compose restart celery-worker
```

## 📈 Performance Optimization

### **Resource Limits**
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

### **Scaling Services**
```bash
# Scale Celery workers
docker-compose up -d --scale celery-worker=3

# Scale backend (if load balancer configured)
docker-compose up -d --scale backend=2
```

### **Monitoring Setup**
```bash
# Enable monitoring stack
docker-compose --profile monitoring up -d

# Access Prometheus: http://localhost:9090
# Access Grafana: http://localhost:3001 (admin/admin123)
```

## 🔄 Updates & Maintenance

### **Update Images**
```bash
# Pull latest base images
docker-compose pull

# Rebuild with latest changes
docker-compose build --no-cache

# Restart services
docker-compose up -d
```

### **Backup Data**
```bash
# Backup volumes
docker run --rm -v aadc_redis_data:/data -v $(pwd):/backup alpine tar czf /backup/redis_backup.tar.gz /data

# Backup logs
tar czf logs_backup.tar.gz logs/
```

### **Cleanup**
```bash
# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune

# Complete cleanup
./build.sh clean
```

## 📚 Additional Resources

### **Docker Compose Commands**
```bash
# View service status
docker-compose ps

# View service logs
docker-compose logs [service]

# Execute commands in containers
docker-compose exec backend bash
docker-compose exec frontend sh

# Scale services
docker-compose up -d --scale [service]=[count]
```

### **Useful Docker Commands**
```bash
# View running containers
docker ps

# View all containers
docker ps -a

# View images
docker images

# View volumes
docker volume ls

# View networks
docker network ls
```

---

## 🎯 Summary

The Docker setup provides a complete, production-ready environment for the AI Agent Discovery & Catalog system with:

- ✅ **Easy deployment** with single command
- ✅ **Configuration management** via environment files
- ✅ **Health monitoring** and logging
- ✅ **Security best practices**
- ✅ **Scalability options**
- ✅ **Development and production modes**

**Get started with: `./build.sh`** 🚀
