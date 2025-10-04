# AI Agent Discovery & Catalog (AADC)

A comprehensive system for discovering, cataloging, and monitoring AI agents and models across your infrastructure.

## 🚀 Features

- **Multi-Scanner Discovery**: Automatically discover AI agents and models using various scanning techniques
- **Real-time Monitoring**: Live dashboard with real-time updates and alerts
- **Scalable Architecture**: Built with FastAPI, React, MongoDB, and Celery
- **Docker Ready**: Complete containerization with Docker Compose
- **Modern UI**: React frontend with Material-UI components
- **Comprehensive API**: RESTful API with full documentation
- **Background Processing**: Celery-based task queue for scalable processing
- **Monitoring Stack**: Prometheus metrics and Grafana dashboards

## 🏗️ Architecture

The system uses a **hybrid deployment approach**:
- **PM2** manages the frontend and backend application services
- **Docker** manages infrastructure services (database, cache, workers)

```
┌─────────────────────────────────────────────────────────────────┐
│                        PM2 Process Manager                      │
│  ┌─────────────────┐              ┌─────────────────┐          │
│  │   Frontend      │              │   Backend API   │          │
│  │   (React)       │◄────────────►│   (FastAPI)     │          │
│  │   Port: 3000    │              │   Port: 8005    │          │
│  └─────────────────┘              └─────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Docker Services                         │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────┐ │
│  │   MongoDB       │    │   Redis         │    │   Celery    │ │
│  │   (Database)    │◄──►│   (Cache)       │◄──►│   Workers   │ │
│  │   Port: 27017   │    │   Port: 6380    │    │             │ │
│  └─────────────────┘    └─────────────────┘    └─────────────┘ │
│                                                               │
│  ┌─────────────────┐    ┌─────────────────┐                  │
│  │   Celery Beat   │    │   Celery        │                  │
│  │   (Scheduler)   │    │   Flower        │                  │
│  │                 │    │   (Monitor)     │                  │
│  │                 │    │   Port: 5555    │                  │
│  └─────────────────┘    └─────────────────┘                  │
└─────────────────────────────────────────────────────────────────┘
```

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **MongoDB** - NoSQL database for flexible data storage
- **Redis** - In-memory cache and message broker
- **Celery** - Distributed task queue
- **Pydantic** - Data validation and settings management
- **Motor** - Async MongoDB driver

### Frontend
- **React 18** - Modern React with hooks
- **Material-UI** - Component library
- **Axios** - HTTP client
- **React Router** - Client-side routing
- **Recharts** - Data visualization

### Infrastructure
- **PM2** - Process manager for Node.js applications
- **Docker** - Containerization for infrastructure services
- **Docker Compose** - Multi-container orchestration
- **Nginx** - Reverse proxy and static file serving
- **Prometheus** - Metrics collection
- **Grafana** - Monitoring dashboards

### Deployment Strategy
- **Hybrid Approach**: Combines PM2 and Docker for optimal performance
- **PM2 Services**: Frontend (React) and Backend (FastAPI) applications
- **Docker Services**: MongoDB, Redis, Celery workers, Celery Beat, and Flower
- **Benefits**: 
  - Better resource utilization for application services
  - Easier debugging and development
  - Simplified scaling of application components
  - Isolated infrastructure services with Docker

## 🚀 Quick Start

### Prerequisites
- **Node.js 18+** (for PM2 and frontend)
- **Python 3.9+** (for backend)
- **Docker Engine 20.10+** (for infrastructure services)
- **Docker Compose 2.0+** (for service orchestration)
- **PM2** (will be installed automatically)
- At least 4GB RAM
- At least 10GB disk space

### 1. Clone the Repository
```bash
git clone https://github.com/elimentaryadmin/aadc.git
cd aadc
```

### 2. Start Infrastructure Services (Docker)
```bash
# Start MongoDB, Redis, Celery workers, and Flower via Docker
docker-compose up -d

# Check service status
docker-compose ps
```

### 3. Start Application Services (PM2)
```bash
# Install dependencies
cd backend && pip install -r requirements.txt
cd ../frontend && npm install

# Start frontend and backend with PM2
./pm2-start.sh

# Check PM2 status
pm2 status
```

### 4. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8005/api/v1
- **Flower (Task Monitor)**: http://localhost:5555
- **MongoDB**: mongodb://admin:password@localhost:27017/ai_agent_discovery

### 5. Stop Services
```bash
# Stop PM2 services (frontend & backend)
./pm2-stop.sh

# Stop Docker services (infrastructure)
docker-compose down
```

### 6. Restart Services
```bash
# Restart PM2 services only
pm2 restart all

# Restart Docker services only
docker-compose restart

# Full restart (both PM2 and Docker)
./pm2-stop.sh && docker-compose down
docker-compose up -d && ./pm2-start.sh
```

## 📋 Available Commands

### PM2 Management (Frontend & Backend)
```bash
./pm2-start.sh      # Start frontend and backend with PM2
./pm2-stop.sh       # Stop all PM2 processes
pm2 status          # Show PM2 process status
pm2 logs            # View PM2 logs
pm2 restart all     # Restart all PM2 processes
pm2 restart aadc-backend    # Restart only backend
pm2 restart aadc-frontend   # Restart only frontend
pm2 monit           # Monitor PM2 processes in real-time
pm2 save            # Save current PM2 configuration
pm2 startup         # Setup PM2 to start on system boot
```

### Docker Management (Infrastructure Services)
```bash
docker-compose up -d        # Start infrastructure services
docker-compose down         # Stop infrastructure services
docker-compose ps           # Show container status
docker-compose logs         # View container logs
docker-compose logs mongodb # View MongoDB logs
docker-compose logs redis   # View Redis logs
docker-compose logs celery-worker  # View Celery worker logs
docker-compose logs celery-flower  # View Flower logs
```

### Development
```bash
# Backend development
cd backend
pip install -r requirements.txt
python start_server.py

# Frontend development
cd frontend
npm install
npm start

# Full development setup
make dev-setup      # Quick development setup
make logs-dev       # View development logs
```

## 🔧 Configuration

### Environment Variables
Key environment variables can be configured in `env.production` or `env.example`:

```bash
# Database
DATABASE_URL=mongodb://admin:password@mongodb:27017/ai_agent_discovery
MONGODB_DATABASE=ai_agent_discovery

# Redis
REDIS_URL=redis://:redis_password@redis:6379/0

# API
API_PREFIX=/api/v1
SECRET_KEY=your-secret-key
JWT_SECRET=your-jwt-secret

# Discovery
MAX_CONCURRENT_SCANS=5
SCAN_TIMEOUT_SECONDS=30
AUTO_SCAN_ENABLED=false
```

## 📊 Monitoring

### Built-in Monitoring
- **Real-time Dashboard**: Live updates of discovery progress
- **Task Monitoring**: Celery Flower for task queue management
- **Health Checks**: All services have health check endpoints

### Optional Monitoring Stack
```bash
# Start with monitoring
make monitoring

# Access monitoring tools
# Prometheus: http://localhost:9090
# Grafana: http://localhost:3001 (admin/admin123)
```

## 🔍 Discovery Scanners

The system includes multiple scanners for comprehensive discovery:

1. **HTTP Log Scanner** - Analyzes web server logs for AI API calls
2. **Process Scanner** - Scans running processes for AI-related applications
3. **Port Scanner** - Discovers AI services on network ports
4. **Environment Scanner** - Scans environment variables for AI configurations
5. **Health Check Scanner** - Tests AI service endpoints
6. **Path Scanner** - Scans file system paths for AI applications

## 📚 API Documentation

### Core Endpoints
- `GET /api/v1/agents` - List discovered agents
- `GET /api/v1/models` - List discovered models
- `GET /api/v1/discovery-sessions` - List discovery sessions
- `POST /api/v1/discovery/start` - Start discovery scan
- `GET /api/v1/monitoring/dashboard` - Get monitoring data

### Interactive API Docs
- **Swagger UI**: http://localhost:8005/docs
- **ReDoc**: http://localhost:8005/redoc

## 🏗️ Development

### Backend Development
```bash
# Navigate to backend directory
cd backend

# Install dependencies
pip install -r requirements.txt

# Run development server
python start_server.py

# Or run with uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8005
```

### Frontend Development
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run development server
npm start
```

### Full Development Setup
```bash
# Start infrastructure services with Docker
docker-compose up -d

# In separate terminals, start application services
# Terminal 1: Backend
cd backend && python start_server.py

# Terminal 2: Frontend
cd frontend && npm start
```

## 📁 Project Structure

```
aadc/
├── backend/                 # FastAPI backend (PM2 managed)
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Core configuration
│   │   ├── scanners/       # Discovery scanners
│   │   ├── services/       # Business logic
│   │   └── tasks/          # Celery tasks
│   ├── start_server.py     # PM2 entry point
│   ├── start_server_prod.py # Production entry point
│   ├── Dockerfile          # Backend Docker image (for Celery)
│   └── requirements.txt    # Python dependencies
├── frontend/               # React frontend (PM2 managed)
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   └── hooks/          # Custom hooks
│   ├── package.json        # Node.js dependencies
│   └── Dockerfile          # Frontend Docker image (optional)
├── mongodb/                # MongoDB setup (Docker managed)
│   ├── init-mongo.js       # Database initialization
│   └── collections/        # Database collections
├── scripts/                # Management scripts
├── ecosystem.config.js     # PM2 configuration
├── ecosystem.local.config.js # Local PM2 configuration
├── pm2-start.sh           # PM2 start script
├── pm2-stop.sh            # PM2 stop script
├── pm2-monitor.sh         # PM2 monitoring script
├── docker-compose.yml      # Infrastructure services
├── docker-compose.dev.yml  # Development Docker Compose
└── Makefile               # Management commands
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔧 Troubleshooting

### Common Issues

#### PM2 Services Not Starting
```bash
# Check PM2 status
pm2 status

# View PM2 logs
pm2 logs

# Restart PM2 services
pm2 restart all

# Check if ports are available
netstat -tulpn | grep :3000
netstat -tulpn | grep :8005
```

#### Docker Services Not Starting
```bash
# Check Docker service status
docker-compose ps

# View Docker logs
docker-compose logs

# Restart Docker services
docker-compose restart

# Check if ports are available
netstat -tulpn | grep :27017
netstat -tulpn | grep :6380
netstat -tulpn | grep :5555
```

#### Connection Issues
```bash
# Check if all services are running
pm2 status
docker-compose ps

# Test database connection
docker-compose exec mongodb mongosh --eval "db.adminCommand('ping')"

# Test Redis connection
docker-compose exec redis redis-cli -a redis_password ping
```

#### Port Conflicts
```bash
# Find processes using specific ports
sudo lsof -i :3000  # Frontend
sudo lsof -i :8005  # Backend
sudo lsof -i :27017 # MongoDB
sudo lsof -i :6380  # Redis
sudo lsof -i :5555  # Flower

# Kill processes if needed
sudo kill -9 <PID>
```

### Log Locations
- **PM2 Logs**: `/labs/home/aadc/logs/` (or check with `pm2 logs`)
- **Docker Logs**: `docker-compose logs <service-name>`
- **Application Logs**: Check individual service directories

## 🆘 Support

For support and questions:
1. Check the [documentation](DOCKER_DEPLOYMENT.md)
2. Review [GitHub issues](https://github.com/elimentaryadmin/aadc/issues)
3. Contact the development team

## 🎯 Roadmap

- [ ] Kubernetes deployment manifests
- [ ] Advanced AI model detection
- [ ] Machine learning-based categorization
- [ ] Integration with popular AI platforms
- [ ] Advanced analytics and reporting
- [ ] Multi-tenant support
- [ ] API rate limiting and authentication
- [ ] Webhook notifications
- [ ] Custom scanner plugins

---

**AI Agent Discovery & Catalog** - Discover, monitor, and manage AI agents across your infrastructure.