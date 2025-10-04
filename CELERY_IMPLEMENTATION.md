# Celery Implementation for AI Agent Discovery & Catalog

## 🎯 Overview

The AADC system now implements **Celery** for distributed task processing, providing robust async capabilities for discovery scanning, maintenance operations, and system monitoring.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Celery Task Queue                        │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │ Discovery   │  │ Scanner     │  │ Maintenance │        │
│  │ Tasks       │  │ Tasks       │  │ Tasks       │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │ Celery      │  │ Celery      │  │ Celery      │        │
│  │ Worker      │  │ Beat        │  │ Flower      │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Key Features

### **✅ Distributed Task Processing**
- **Redis-backed message broker** for reliable task queuing
- **Multiple worker processes** for parallel task execution
- **Task routing** with dedicated queues for different task types
- **Automatic retry** with exponential backoff for failed tasks

### **✅ Scheduled Operations**
- **Celery Beat scheduler** for periodic tasks
- **Discovery scans every 5 minutes** (configurable)
- **Daily reports generation** at midnight
- **Hourly cleanup** of old discovery sessions
- **Minute-by-minute agent status updates**

### **✅ Task Monitoring**
- **Flower web interface** for real-time monitoring
- **Task progress tracking** with detailed status updates
- **Worker health monitoring** and statistics
- **Failed task inspection** and debugging

### **✅ Queue Management**
- **Priority queues** for different task types:
  - `discovery` - Main discovery scanning tasks
  - `scanners` - Individual scanner operations
  - `maintenance` - System maintenance and cleanup
  - `default` - General tasks

## 📋 Task Types

### **1. Discovery Tasks** (`app.tasks.discovery_tasks`)
- **`run_discovery_scan`** - Complete discovery scan with all scanners
- **`run_scheduled_discovery_scan`** - Scheduled discovery scans
- **`run_targeted_scan`** - Targeted scanning for specific hosts
- **`validate_discovery_results`** - Result validation and cleanup

### **2. Scanner Tasks** (`app.tasks.scanner_tasks`)
- **`run_http_scanner`** - HTTP log scanning
- **`run_process_scanner`** - Process discovery
- **`run_port_scanner`** - Port scanning
- **`run_environment_scanner`** - Environment variable scanning
- **`run_parallel_scanners`** - Run multiple scanners in parallel

### **3. Maintenance Tasks** (`app.tasks.maintenance_tasks`)
- **`cleanup_old_discovery_sessions`** - Remove old session data
- **`update_agent_status`** - Update agent status based on activity
- **`generate_daily_report`** - Create daily system reports
- **`backup_database`** - Database backup operations
- **`optimize_database`** - Database optimization tasks

## 🔧 Configuration

### **Celery Configuration** (`app/core/celery_app.py`)
```python
# Task routing by type
task_routes={
    'app.tasks.discovery_tasks.*': {'queue': 'discovery'},
    'app.tasks.scanner_tasks.*': {'queue': 'scanners'},
    'app.tasks.maintenance_tasks.*': {'queue': 'maintenance'},
}

# Beat schedule for periodic tasks
beat_schedule={
    'discovery-scan-every-5-minutes': {
        'task': 'app.tasks.discovery_tasks.run_scheduled_discovery_scan',
        'schedule': 300.0,  # 5 minutes
    },
    'cleanup-old-sessions-every-hour': {
        'task': 'app.tasks.maintenance_tasks.cleanup_old_discovery_sessions',
        'schedule': 3600.0,  # 1 hour
    },
}
```

### **Environment Variables**
```bash
# Redis Configuration
REDIS_URL=redis://localhost:6379

# Celery Configuration
CELERY_BROKER_URL=redis://localhost:6379
CELERY_RESULT_BACKEND=redis://localhost:6379

# Task Settings
CELERY_TASK_SOFT_TIME_LIMIT=300
CELERY_TASK_TIME_LIMIT=600
CELERY_WORKER_POOL=prefork
CELERY_WORKER_CONCURRENCY=4
```

## 🚀 Getting Started

### **1. Start Redis (Required)**
```bash
# Using Docker
docker run -d --name redis -p 6379:6379 redis:7-alpine

# Or install locally
# macOS: brew install redis
# Ubuntu: sudo apt-get install redis-server
```

### **2. Start Celery Worker**
```bash
cd backend
python celery_worker.py
```

### **3. Start Celery Beat Scheduler**
```bash
cd backend
python celery_beat.py
```

### **4. Start Celery Flower (Optional)**
```bash
cd backend
python celery_flower.py
# Access at http://localhost:5555
```

### **5. Start FastAPI Application**
```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8005 --reload
```

## 📊 API Endpoints

### **Trigger Tasks**
```bash
# Trigger discovery scan
curl -X POST http://localhost:8005/scan/trigger \
  -H "Content-Type: application/json" \
  -d '{"scanner_types": ["http_log", "process"]}'

# Trigger parallel scan
curl -X POST http://localhost:8005/scan/trigger-parallel \
  -H "Content-Type: application/json" \
  -d '{"scanner_types": ["port", "environment"]}'
```

### **Monitor Tasks**
```bash
# Get task status
curl http://localhost:8005/tasks/{task_id}

# Get worker information
curl http://localhost:8005/celery/workers
```

### **Example Task Status Response**
```json
{
  "task_id": "abc123-def456-ghi789",
  "state": "PROGRESS",
  "status": "Task is being processed",
  "progress": 45,
  "current_status": "Running http_log scanner",
  "details": {
    "session_id": "session_123",
    "current_scanner": "http_log",
    "completed_scanners": 2,
    "total_scanners": 4
  }
}
```

## 🐳 Docker Deployment

### **Using Docker Compose**
```bash
# Start all services including Celery
docker-compose up -d

# Services will be available at:
# - API: http://localhost:8005
# - Flower: http://localhost:5555
# - Redis: localhost:6379
```

### **Docker Services**
- **`backend`** - FastAPI application
- **`celery-worker`** - Celery worker processes
- **`celery-beat`** - Celery beat scheduler
- **`celery-flower`** - Celery monitoring interface
- **`redis`** - Message broker and result backend

## 📈 Monitoring and Observability

### **Flower Web Interface**
- **URL:** http://localhost:5555
- **Features:**
  - Real-time task monitoring
  - Worker statistics and health
  - Task history and failures
  - Queue status and metrics
  - Task inspection and debugging

### **API Monitoring Endpoints**
```bash
# Worker information
GET /celery/workers

# Task status
GET /tasks/{task_id}

# System health
GET /health
```

### **Logging**
- **Structured logging** with task IDs and context
- **Task lifecycle events** (start, progress, success, failure)
- **Worker health monitoring**
- **Performance metrics** and timing

## 🔄 Task Lifecycle

### **1. Task Submission**
```python
# Submit task to queue
task = run_discovery_scan.delay(scanner_types=['http_log', 'process'])
task_id = task.id
```

### **2. Task Execution**
```python
# Task runs in worker with progress updates
@celery_app.task(bind=True)
def run_discovery_scan(self, scanner_types=None):
    self.update_state(state='PROGRESS', meta={'progress': 50})
    # ... task logic ...
    return result
```

### **3. Task Completion**
```python
# Check task result
task = AsyncResult(task_id)
if task.state == 'SUCCESS':
    result = task.result
```

## 🛠️ Development

### **Running in Development**
```bash
# Terminal 1: Start Redis
redis-server

# Terminal 2: Start Celery Worker
cd backend && celery -A app.core.celery_app worker --pool=prefork --concurrency=4 --loglevel=info

# Terminal 3: Start Celery Beat
cd backend && celery -A app.core.celery_app beat --loglevel=info

# Terminal 4: Start Flower
cd backend && celery -A app.core.celery_app flower

# Terminal 5: Start FastAPI
cd backend && python -m uvicorn app.main:app --reload
```

### **Testing Tasks**
```python
# Test task execution
from app.tasks.discovery_tasks import run_discovery_scan
result = run_discovery_scan.delay(['http_log'])
print(result.get(timeout=60))
```

## 🔧 Configuration Management

### **Queue Priorities**
- **High Priority:** Discovery tasks
- **Medium Priority:** Scanner tasks
- **Low Priority:** Maintenance tasks

### **Retry Policies**
- **Discovery Tasks:** 3 retries, 60s countdown
- **Scanner Tasks:** 3 retries, 60s countdown
- **Maintenance Tasks:** 2 retries, longer countdown

### **Time Limits**
- **Task Soft Limit:** 5 minutes
- **Task Hard Limit:** 10 minutes
- **Worker Timeout:** 30 seconds

## 📊 Performance Optimization

### **Worker Configuration**
- **Pool Type:** prefork (process-based)
- **Concurrency:** 4 workers per process
- **Prefetch:** 1 task per worker
- **Memory Management:** Max 1000 tasks per child process

### **Queue Optimization**
- **Dedicated queues** for different task types
- **Task routing** based on task name
- **Priority handling** for urgent tasks

## 🔐 Security Considerations

### **Task Security**
- **Input validation** for all task parameters
- **Resource limits** to prevent abuse
- **Authentication** for task submission (future enhancement)

### **Network Security**
- **Redis authentication** (recommended for production)
- **Firewall rules** for Redis and Flower ports
- **TLS encryption** for production deployments

## 🚨 Troubleshooting

### **Common Issues**

#### **1. Worker Not Starting**
```bash
# Check Redis connection
redis-cli ping

# Check Celery configuration
celery -A app.core.celery_app inspect stats
```

#### **2. Tasks Not Executing**
```bash
# Check worker registration
celery -A app.core.celery_app inspect active

# Check queue status
celery -A app.core.celery_app inspect scheduled
```

#### **3. Beat Scheduler Issues**
```bash
# Check beat schedule
celery -A app.core.celery_app inspect scheduled

# Verify beat process
ps aux | grep celery
```

### **Debug Commands**
```bash
# Monitor tasks in real-time
celery -A app.core.celery_app events

# Purge all tasks
celery -A app.core.celery_app purge

# Check worker stats
celery -A app.core.celery_app inspect stats
```

---

**The AADC system now has robust async processing capabilities with Celery!** 🎉

**Key Benefits:**
- ✅ **Scalable** - Add more workers as needed
- ✅ **Reliable** - Automatic retry and error handling
- ✅ **Monitorable** - Real-time task monitoring with Flower
- ✅ **Scheduled** - Automatic periodic operations
- ✅ **Distributed** - Run workers on multiple machines
