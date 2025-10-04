# AI Agent Discovery & Catalog - Configuration System

## 🎯 Configuration System Overview

I've successfully moved all hardcoded configurations to a centralized, manageable system. This makes the AADC system highly configurable and maintainable.

## 📁 Configuration Structure

### **Centralized Configuration Files**

```
backend/app/config/
├── scanner_configs.py      # Configuration schemas and defaults
├── config_manager.py       # Configuration management logic
├── init_config.py          # Configuration initialization
└── __init__.py
```

### **Configuration Storage**

```
config/
├── scanner_config.json     # Main configuration file
├── sample_config.json      # Sample configuration
└── backups/               # Configuration backups
    ├── config_backup_20241201_120000.json
    └── config_backup_20241201_130000.json
```

## 🔧 What Was Moved to Configuration

### **1. HTTP Log Scanner Configuration**
- **Log paths**: `/var/log/nginx/access.log`, `/var/log/apache2/access.log`, etc.
- **AI API patterns**: OpenAI, Anthropic, HuggingFace, Azure, Google AI, AWS Bedrock, Cohere, Replicate, etc.
- **Scan limits**: Max lines to scan, supported log formats
- **Custom patterns**: Easy to add new AI service patterns

### **2. Process Scanner Configuration**
- **AI frameworks**: TensorFlow, PyTorch, LangChain, OpenAI, Anthropic, etc.
- **System settings**: Include system processes, minimum memory threshold
- **Framework patterns**: Process names, command-line patterns
- **Custom frameworks**: Easy to add new AI frameworks

### **3. Port Scanner Configuration**
- **AI service ports**: 8501 (TensorFlow Serving), 8080 (MLflow), 7860 (Gradio), etc.
- **Target hosts**: localhost, 127.0.0.1, custom hosts
- **Service endpoints**: `/health`, `/status`, `/api/health`, etc.
- **Scan settings**: Timeout, concurrent connections

### **4. Environment Scanner Configuration**
- **Environment patterns**: API keys, endpoints, configurations
- **File paths**: `.env`, `.env.local`, `.env.production`, etc.
- **AI providers**: OpenAI, Anthropic, HuggingFace, Azure, Google, AWS, etc.
- **Scan scope**: System, user, Docker environments

### **5. File System Scanner Configuration**
- **Scan paths**: `/opt`, `/usr/local`, `/home`, `/var`, etc.
- **Model file extensions**: `.pkl`, `.h5`, `.onnx`, `.pt`, `.bin`, etc.
- **Config file patterns**: `config.json`, `requirements.txt`, `Dockerfile`, etc.
- **Exclude paths**: `/proc`, `/sys`, `/dev`, etc.

### **6. Network Scanner Configuration**
- **Port ranges**: Common AI service ports
- **Network ranges**: Local networks, custom IP ranges
- **Scan settings**: Timeout, concurrent scans

## 🚀 Configuration Management Features

### **1. API Endpoints**
```bash
# Get all configuration
GET /api/v1/config/

# Get scanner-specific configuration
GET /api/v1/config/scanner/{scanner_type}

# Update configuration
PUT /api/v1/config/scanner/{scanner_type}

# Export configuration
GET /api/v1/config/export?format=json

# Import configuration
POST /api/v1/config/import

# Reset to defaults
POST /api/v1/config/reset

# Get configuration history
GET /api/v1/config/history

# Restore from backup
POST /api/v1/config/restore/{backup_file}
```

### **2. Frontend Configuration Management**
- **Visual configuration editor** with tabs for each scanner
- **Real-time editing** of configuration values
- **Import/Export** functionality
- **Configuration history** with restore capability
- **Validation** before saving changes

### **3. Configuration Validation**
- **Pydantic models** for type validation
- **Schema validation** before saving
- **Error reporting** for invalid configurations
- **Backup creation** before changes

## 📝 Configuration Examples

### **Adding Custom AI Service**

```json
{
  "http_log": {
    "ai_patterns": {
      "custom_ai_service": [
        "/api/v1/ai/predict",
        "/ml/inference",
        "/ai/chat"
      ]
    }
  }
}
```

### **Adding Custom Framework**

```json
{
  "process": {
    "ai_frameworks": {
      "my_ai_framework": {
        "patterns": ["my-ai-app", "custom-ml", "ai-service"],
        "type": "custom_framework",
        "framework": "my_ai"
      }
    }
  }
}
```

### **Adding Custom Ports**

```json
{
  "port": {
    "ai_ports": {
      9001: {"service": "custom_ai_service", "type": "ai_service"},
      9002: {"service": "ml_pipeline", "type": "ml_service"}
    }
  }
}
```

### **Adding Custom Environment Variables**

```json
{
  "environment": {
    "ai_env_patterns": {
      "custom_ai": {
        "patterns": ["CUSTOM_AI_API_KEY", "CUSTOM_AI_ENDPOINT"],
        "type": "custom_client",
        "framework": "custom"
      }
    }
  }
}
```

## 🔄 Dynamic Configuration Updates

### **Hot Reloading**
- **Runtime updates** without service restart
- **Immediate effect** on new scans
- **Backup creation** before changes
- **Rollback capability** if issues occur

### **Configuration Inheritance**
- **Default values** from schema
- **Environment overrides** via .env files
- **Runtime updates** via API
- **Validation** at each level

## 🛡️ Security & Backup

### **Backup System**
- **Automatic backups** before configuration changes
- **Timestamped backups** for easy identification
- **Retention policy** for backup cleanup
- **Restore functionality** from any backup

### **Validation**
- **Type validation** using Pydantic
- **Range validation** for numeric values
- **Pattern validation** for regex patterns
- **Schema validation** for complex objects

## 📊 Monitoring & Logging

### **Configuration Changes**
- **Audit trail** of all configuration changes
- **Change timestamps** and user information
- **Backup references** for each change
- **Validation results** logging

### **Performance Impact**
- **Lazy loading** of configuration
- **Caching** of frequently accessed values
- **Minimal overhead** on scanner performance
- **Efficient validation** using compiled schemas

## 🎛️ Usage Examples

### **1. Adding New AI Provider**

```bash
# Update HTTP patterns for new provider
curl -X PUT "http://localhost:8000/api/v1/config/scanner/http_log" \
  -H "Content-Type: application/json" \
  -d '{
    "ai_patterns": {
      "new_provider": [
        "/v1/chat",
        "/v1/completions"
      ]
    }
  }'
```

### **2. Adding Custom Hosts**

```bash
# Update port scanner targets
curl -X PUT "http://localhost:8000/api/v1/config/scanner/port" \
  -H "Content-Type: application/json" \
  -d '{
    "target_hosts": [
      "localhost",
      "127.0.0.1",
      "192.168.1.100",
      "10.0.0.50"
    ]
  }'
```

### **3. Exporting Configuration**

```bash
# Export current configuration
curl "http://localhost:8000/api/v1/config/export?format=json" \
  > my-config.json
```

### **4. Importing Configuration**

```bash
# Import configuration from file
curl -X POST "http://localhost:8000/api/v1/config/import" \
  -H "Content-Type: application/json" \
  -d '{
    "config_data": "$(cat my-config.json)",
    "format": "json"
  }'
```

## 🎉 Benefits of Centralized Configuration

### **1. Maintainability**
- **Single source of truth** for all configurations
- **Easy updates** without code changes
- **Version control** for configuration changes
- **Documentation** built into schemas

### **2. Flexibility**
- **Runtime configuration** updates
- **Environment-specific** configurations
- **Easy customization** for different deployments
- **Plugin-like** extensibility

### **3. Security**
- **Validation** of all configuration changes
- **Backup and restore** capabilities
- **Audit trail** of changes
- **Access control** via API authentication

### **4. User Experience**
- **Web-based configuration** management
- **Visual editing** with validation
- **Import/Export** for backup and sharing
- **History tracking** with restore options

## 🚀 Ready to Use!

The configuration system is now fully integrated and ready to use:

1. **Access the configuration page** at `/configuration`
2. **Edit scanner settings** through the web interface
3. **Add custom AI services** and frameworks
4. **Export/Import configurations** for backup and sharing
5. **Monitor configuration history** with restore capability

All hardcoded configurations have been successfully moved to the centralized system, making the AADC system highly configurable and maintainable!
