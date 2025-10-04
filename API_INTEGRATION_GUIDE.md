# AI Agent Discovery & Catalog - API Integration Guide

## Base URL
```
http://localhost:8006/api/v1
```

## Authentication
Currently no authentication required. All endpoints are publicly accessible.

## Common Response Format
All API responses follow this structure:
```json
{
  "data": <response_data>,
  "status": "success|error",
  "message": "Human readable message",
  "timestamp": "2025-09-18T20:30:00Z"
}
```

## Error Response Format
```json
{
  "status": "error",
  "message": "Error description",
  "error_code": "ERROR_CODE",
  "timestamp": "2025-09-18T20:30:00Z"
}
```

---

## 1. AGENTS API

### 1.1 Get All Agents
**Endpoint:** `GET /agents/`

**Query Parameters:**
- `skip` (optional): Number of records to skip (default: 0)
- `limit` (optional): Number of records to return (default: 100, max: 1000)

**Response:**
```json
[
  {
    "agent_id": "68cc2018c42da64f951fdce2",
    "name": "redis_env_file:.env",
    "type": "cache",
    "status": "active",
    "framework": "redis",
    "description": "",
    "endpoint": "",
    "path": "/Users/mannatsaini/Desktop/Code/elimentaryservices/.env",
    "metadata": {
      "source": "file:.env",
      "variable_count": 2,
      "has_api_key": false,
      "variables": {
        "REDIS_URL": "redis://localhost:6379",
        "REDIS_DB": "0"
      }
    },
    "discovered_at": "2025-09-18T15:07:08.708000",
    "last_seen": "2025-09-18T15:07:08.708000",
    "discovery_method": "path_scanner",
    "tags": [],
    "discovery_session": "e4f15e40-f4c5-4513-b571-ec9f390ea265"
  }
]
```

### 1.2 Get Specific Agent
**Endpoint:** `GET /agents/{agent_id}`

**Path Parameters:**
- `agent_id`: Unique identifier for the agent

**Response:**
```json
{
  "agent_id": "68cc2018c42da64f951fdce2",
  "name": "redis_env_file:.env",
  "type": "cache",
  "status": "active",
  "framework": "redis",
  "description": "",
  "endpoint": "",
  "path": "/Users/mannatsaini/Desktop/Code/elimentaryservices/.env",
  "metadata": {
    "source": "file:.env",
    "variable_count": 2,
    "has_api_key": false,
    "variables": {
      "REDIS_URL": "redis://localhost:6379",
      "REDIS_DB": "0"
    }
  },
  "discovered_at": "2025-09-18T15:07:08.708000",
  "last_seen": "2025-09-18T15:07:08.708000",
  "discovery_method": "path_scanner",
  "tags": [],
  "discovery_session": "e4f15e40-f4c5-4513-b571-ec9f390ea265"
}
```

### 1.3 Get Agent Statistics
**Endpoint:** `GET /agents/stats/summary`

**Response:**
```json
{
  "total_agents": 11,
  "active_agents": 11,
  "inactive_agents": 0,
  "by_framework": {
    "redis": 4,
    "bentoml": 4,
    "tensorboard": 2,
    "fastapi": 1
  },
  "by_type": {
    "cache": 4,
    "ml_service": 4,
    "monitoring": 2,
    "web_framework": 1
  },
  "by_status": {
    "active": 11,
    "inactive": 0
  },
  "recent_discoveries": 11,
  "last_scan": "2025-09-18T15:07:08.708000"
}
```

### 1.4 Get Agent Activity
**Endpoint:** `GET /agents/stats/activity`

**Query Parameters:**
- `hours` (optional): Number of hours to look back (default: 24)

**Response:**
```json
{
  "time_range": {
    "start": "2025-09-18T00:00:00Z",
    "end": "2025-09-18T20:30:00Z",
    "hours": 24
  },
  "activity_data": [
    {
      "timestamp": "2025-09-18T15:00:00Z",
      "agents_discovered": 5,
      "agents_updated": 2,
      "agents_removed": 0
    },
    {
      "timestamp": "2025-09-18T16:00:00Z",
      "agents_discovered": 6,
      "agents_updated": 1,
      "agents_removed": 0
    }
  ],
  "summary": {
    "total_discoveries": 11,
    "total_updates": 3,
    "total_removals": 0,
    "peak_activity_hour": "2025-09-18T16:00:00Z"
  }
}
```

### 1.5 Update Agent Status
**Endpoint:** `PUT /agents/{agent_id}/status`

**Path Parameters:**
- `agent_id`: Unique identifier for the agent

**Query Parameters:**
- `status`: New status (active, inactive, maintenance)

**Response:**
```json
{
  "agent_id": "68cc2018c42da64f951fdce2",
  "status": "active",
  "updated_at": "2025-09-18T20:30:00Z",
  "message": "Agent status updated successfully"
}
```

### 1.6 Delete Agent
**Endpoint:** `DELETE /agents/{agent_id}`

**Path Parameters:**
- `agent_id`: Unique identifier for the agent

**Response:**
```json
{
  "agent_id": "68cc2018c42da64f951fdce2",
  "deleted": true,
  "message": "Agent deleted successfully"
}
```

### 1.7 Trigger Agent Scan
**Endpoint:** `POST /agents/scan`

**Response:**
```json
{
  "message": "Agent discovery scan triggered",
  "task_id": "celery_task_id_here",
  "status": "started",
  "estimated_duration": "2-5 minutes"
}
```

---

## 2. MODELS API

### 2.1 Get All Models
**Endpoint:** `GET /models/`

**Query Parameters:**
- `skip` (optional): Number of records to skip (default: 0)
- `limit` (optional): Number of records to return (default: 100, max: 1000)

**Response:**
```json
[
  {
    "model_id": "68cc2018c42da64f951fdce3",
    "name": "GPT-4",
    "type": "llm_model",
    "provider": "openai",
    "status": "active",
    "description": "Large language model",
    "endpoint": "https://api.openai.com/v1/chat/completions",
    "metadata": {
      "version": "4.0",
      "parameters": "175B",
      "context_length": 8192
    },
    "discovered_at": "2025-09-18T15:07:08.708000",
    "last_seen": "2025-09-18T15:07:08.708000",
    "discovery_method": "environment_scanner",
    "tags": ["llm", "chat", "completion"],
    "discovery_session": "e4f15e40-f4c5-4513-b571-ec9f390ea265"
  }
]
```

### 2.2 Get Specific Model
**Endpoint:** `GET /models/{model_id}`

**Path Parameters:**
- `model_id`: Unique identifier for the model

**Response:** Same as individual model object above.

### 2.3 Get Model Statistics
**Endpoint:** `GET /models/stats/summary`

**Response:**
```json
{
  "total_models": 5,
  "active_models": 5,
  "inactive_models": 0,
  "by_provider": {
    "openai": 2,
    "anthropic": 1,
    "huggingface": 2
  },
  "by_type": {
    "llm_model": 3,
    "embedding_model": 2
  },
  "by_status": {
    "active": 5,
    "inactive": 0
  },
  "recent_discoveries": 5,
  "last_scan": "2025-09-18T15:07:08.708000"
}
```

### 2.4 Get Model Usage
**Endpoint:** `GET /models/stats/usage`

**Query Parameters:**
- `hours` (optional): Number of hours to look back (default: 24)

**Response:**
```json
{
  "time_range": {
    "start": "2025-09-18T00:00:00Z",
    "end": "2025-09-18T20:30:00Z",
    "hours": 24
  },
  "usage_data": [
    {
      "timestamp": "2025-09-18T15:00:00Z",
      "total_requests": 150,
      "successful_requests": 145,
      "failed_requests": 5,
      "average_response_time": 1.2
    }
  ],
  "summary": {
    "total_requests": 150,
    "success_rate": 96.7,
    "average_response_time": 1.2,
    "most_used_model": "GPT-4"
  }
}
```

### 2.5 Get Model Providers
**Endpoint:** `GET /models/providers`

**Response:**
```json
[
  "openai",
  "anthropic",
  "huggingface",
  "cohere",
  "replicate"
]
```

### 2.6 Get Model Types
**Endpoint:** `GET /models/types`

**Response:**
```json
[
  "llm_model",
  "embedding_model",
  "image_model",
  "audio_model",
  "multimodal_model"
]
```

### 2.7 Update Model Usage
**Endpoint:** `PUT /models/{model_id}/usage`

**Path Parameters:**
- `model_id`: Unique identifier for the model

**Request Body:**
```json
{
  "requests_count": 100,
  "successful_requests": 95,
  "failed_requests": 5,
  "average_response_time": 1.5,
  "last_used": "2025-09-18T20:30:00Z"
}
```

**Response:**
```json
{
  "model_id": "68cc2018c42da64f951fdce3",
  "usage_updated": true,
  "updated_at": "2025-09-18T20:30:00Z",
  "message": "Model usage statistics updated successfully"
}
```

### 2.8 Delete Model
**Endpoint:** `DELETE /models/{model_id}`

**Path Parameters:**
- `model_id`: Unique identifier for the model

**Response:**
```json
{
  "model_id": "68cc2018c42da64f951fdce3",
  "deleted": true,
  "message": "Model deleted successfully"
}
```

---

## 3. SCANNING API

### 3.1 Trigger Direct Scan
**Endpoint:** `POST /scan/trigger-direct`

**Request Body (optional):**
```json
{
  "scanner_types": ["path_scanner", "process_scanner", "port_scanner"]
}
```

**Response:**
```json
{
  "message": "Direct scan completed and results stored in MongoDB",
  "scanner_types": "all",
  "total_results": 392,
  "agents_found": 11,
  "models_found": 0,
  "session_id": "e4f15e40-f4c5-4513-b571-ec9f390ea265",
  "status": "completed"
}
```

### 3.2 Trigger Health Check Scan
**Endpoint:** `POST /scan/health-check`

**Request Body (optional):**
```json
{
  "target_hosts": ["localhost", "127.0.0.1"]
}
```

**Response:**
```json
{
  "message": "Health check scan completed",
  "targets_scanned": 2,
  "services_found": 5,
  "healthy_services": 4,
  "unhealthy_services": 1,
  "scan_duration": "30.5s"
}
```

---

## 4. MONITORING API

### 4.1 Get Monitoring Dashboard
**Endpoint:** `GET /monitoring/dashboard`

**Response:**
```json
{
  "workers": {
    "active_workers": 3,
    "total_workers": 3,
    "worker_details": [
      {
        "name": "celery@hostname-1",
        "status": "online",
        "active_tasks": 2,
        "completed_tasks": 150,
        "failed_tasks": 5
      }
    ]
  },
  "tasks": {
    "total_tasks": 200,
    "completed_tasks": 150,
    "failed_tasks": 5,
    "pending_tasks": 45,
    "success_rate": 96.8,
    "error_rate": 3.2
  },
  "discovery_sessions": {
    "total_sessions": 25,
    "active_sessions": 1,
    "completed_sessions": 24,
    "failed_sessions": 0
  },
  "agents": {
    "total_agents": 11,
    "active_agents": 11,
    "recent_discoveries": 11
  },
  "models": {
    "total_models": 0,
    "active_models": 0,
    "recent_discoveries": 0
  },
  "system_health": {
    "mongodb_status": "healthy",
    "redis_status": "healthy",
    "celery_status": "healthy",
    "last_updated": "2025-09-18T20:30:00Z"
  }
}
```

### 4.2 Get Worker Statistics
**Endpoint:** `GET /workers/stats/summary`

**Response:**
```json
{
  "total_workers": 3,
  "active_workers": 3,
  "inactive_workers": 0,
  "total_tasks": 200,
  "completed_tasks": 150,
  "failed_tasks": 5,
  "success_rate": 96.8,
  "average_task_duration": "45.2s",
  "worker_details": [
    {
      "name": "celery@hostname-1",
      "status": "online",
      "active_tasks": 2,
      "completed_tasks": 75,
      "failed_tasks": 2,
      "last_heartbeat": "2025-09-18T20:29:45Z"
    }
  ]
}
```

### 4.3 Get Worker Activity
**Endpoint:** `GET /workers/activity`

**Query Parameters:**
- `hours` (optional): Number of hours to look back (default: 24)

**Response:**
```json
{
  "time_range": {
    "start": "2025-09-18T00:00:00Z",
    "end": "2025-09-18T20:30:00Z",
    "hours": 24
  },
  "activity_data": [
    {
      "timestamp": "2025-09-18T15:00:00Z",
      "active_workers": 3,
      "completed_tasks": 25,
      "failed_tasks": 1,
      "success_rate": 96.0
    }
  ],
  "summary": {
    "peak_activity_hour": "2025-09-18T16:00:00Z",
    "average_success_rate": 96.8,
    "total_tasks_processed": 200
  }
}
```

---

## 5. CONFIGURATION API

### 5.1 Get Configuration
**Endpoint:** `GET /config/`

**Response:**
```json
{
  "scanner_configs": {
    "service_paths": {
      "service_paths": [
        "/Users/mannatsaini/Desktop/Code/elimentaryservices",
        "/opt/ai-services",
        "/usr/local/ai"
      ],
      "max_depth": 5,
      "follow_symlinks": true,
      "scan_hidden_dirs": true
    },
    "http_log": {
      "log_paths": [
        "/var/log/nginx/access.log",
        "/var/log/apache2/access.log"
      ],
      "max_lines_to_scan": 1000
    }
  },
  "auto_scan": {
    "enabled": false,
    "interval_minutes": 30
  },
  "last_updated": "2025-09-18T20:30:00Z"
}
```

### 5.2 Update Configuration
**Endpoint:** `PUT /config/`

**Request Body:**
```json
{
  "scanner_configs": {
    "service_paths": {
      "service_paths": [
        "/Users/mannatsaini/Desktop/Code/elimentaryservices",
        "/opt/ai-services"
      ],
      "max_depth": 3
    }
  },
  "auto_scan": {
    "enabled": true,
    "interval_minutes": 60
  }
}
```

**Response:**
```json
{
  "message": "Configuration updated successfully",
  "updated_at": "2025-09-18T20:30:00Z",
  "validation_errors": []
}
```

---

## 6. SYSTEM API

### 6.1 Health Check
**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-09-18T20:30:00Z",
  "services": {
    "mongodb": "healthy",
    "redis": "healthy",
    "celery": "healthy"
  },
  "version": "1.0.0"
}
```

### 6.2 Get Metrics
**Endpoint:** `GET /metrics`

**Response:**
```json
{
  "system_metrics": {
    "cpu_usage": 45.2,
    "memory_usage": 67.8,
    "disk_usage": 23.1
  },
  "application_metrics": {
    "total_agents": 11,
    "total_models": 0,
    "active_scans": 0,
    "total_discovery_sessions": 25
  },
  "timestamp": "2025-09-18T20:30:00Z"
}
```

---

## 7. ERROR CODES

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid parameters |
| 404 | Not Found - Resource not found |
| 422 | Unprocessable Entity - Validation error |
| 500 | Internal Server Error - Server error |
| 503 | Service Unavailable - Service temporarily unavailable |

---

## 8. RATE LIMITING

Currently no rate limiting is implemented. All endpoints are available without restrictions.

---

## 9. CORS

CORS is enabled for all origins. The API can be accessed from any domain.

---

## 10. EXAMPLE INTEGRATION

### JavaScript/React Example
```javascript
// Fetch all agents
const fetchAgents = async () => {
  try {
    const response = await fetch('http://localhost:8006/api/v1/agents/');
    const agents = await response.json();
    return agents;
  } catch (error) {
    console.error('Error fetching agents:', error);
    return [];
  }
};

// Trigger a scan
const triggerScan = async () => {
  try {
    const response = await fetch('http://localhost:8006/api/v1/scan/trigger-direct', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      }
    });
    const result = await response.json();
    return result;
  } catch (error) {
    console.error('Error triggering scan:', error);
    return null;
  }
};

// Get monitoring dashboard
const fetchDashboard = async () => {
  try {
    const response = await fetch('http://localhost:8006/api/v1/monitoring/dashboard');
    const dashboard = await response.json();
    return dashboard;
  } catch (error) {
    console.error('Error fetching dashboard:', error);
    return null;
  }
};
```

### Python Example
```python
import requests

# Fetch all agents
def fetch_agents():
    response = requests.get('http://localhost:8006/api/v1/agents/')
    return response.json()

# Trigger a scan
def trigger_scan():
    response = requests.post('http://localhost:8006/api/v1/scan/trigger-direct')
    return response.json()

# Get monitoring dashboard
def fetch_dashboard():
    response = requests.get('http://localhost:8006/api/v1/monitoring/dashboard')
    return response.json()
```
