#!/usr/bin/env python3
"""
Fix Log File Scanning Configuration
This script updates the scanner configuration to enable log file scanning,
including support for zipped log files and common log directories.
"""

import sys
import os
sys.path.append('/Users/mannatsaini/Desktop/Code/aadc/backend')

from app.core.mongodb import mongodb_manager
from app.core.config import settings
from datetime import datetime, timezone

def fix_log_scanning():
    """Fix log file scanning configuration"""
    
    try:
        # Connect to MongoDB
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_system_config)
        
        # Get current configuration
        current_config = collection.find_one({"config_type": "scanner_config"})
        
        if current_config and current_config.get("config_data"):
            config_data = current_config["config_data"]
            
            # Update service_paths configuration
            if "service_paths" in config_data:
                # Add common log directories to service_paths
                config_data["service_paths"]["service_paths"] = [
                    "/opt/ai-services",
                    "/usr/local/ai", 
                    "/var/lib/ai-models",
                    "/home/user/ai-projects",
                    "/app/ai-services",
                    "/data/models",
                    # Add common log directories
                    "/var/log",
                    "/var/log/nginx",
                    "/var/log/apache2", 
                    "/var/log/httpd",
                    "/var/log/application",
                    "/var/log/ai-services",
                    "/var/log/ml-services",
                    "/opt/logs",
                    "/usr/local/logs",
                    "/app/logs",
                    "/data/logs",
                    "/tmp/logs",
                    "/home/*/logs",
                    "/home/*/ai-logs",
                    "/home/*/ml-logs"
                ]
                
                # Add log file patterns to model_file_patterns
                config_data["service_paths"]["model_file_patterns"] = [
                    "*.pkl", "*.joblib", "*.h5", "*.pb", "*.onnx", "*.pt", "*.pth",
                    "*.bin", "*.safetensors", "*.json", "*.yaml", "*.yml",
                    "config.json", "model.json", "tokenizer.json", "pytorch_model.bin",
                    "tf_model.h5", "model.onnx", "model.pkl", "requirements.txt",
                    "Dockerfile", "docker-compose.yml",
                    # Add log file patterns
                    "*.log", "*.log.*", "*.log.gz", "*.log.bz2", "*.log.xz",
                    "access.log", "access.log.*", "error.log", "error.log.*",
                    "application.log", "application.log.*", "ai.log", "ai.log.*",
                    "ml.log", "ml.log.*", "api.log", "api.log.*",
                    "openai.log", "anthropic.log", "huggingface.log",
                    "langchain.log", "langfuse.log", "n8n.log", "zapier.log"
                ]
                
                # Add log file patterns to config_file_patterns
                config_data["service_paths"]["config_file_patterns"] = [
                    "config.json", "config.yaml", "config.yml", ".env",
                    "settings.json", "settings.yaml", "settings.yml",
                    "app.json", "app.yaml", "app.yml",
                    "model.json", "model.yaml", "model.yml",
                    "requirements.txt", "package.json", "composer.json",
                    "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
                    # Add log-related config patterns
                    "logging.json", "logging.yaml", "logging.yml",
                    "log4j.properties", "logback.xml", "logback-spring.xml",
                    "nginx.conf", "apache.conf", "httpd.conf"
                ]
                
                # Remove *.log from exclude_patterns and add other useful exclusions
                config_data["service_paths"]["exclude_patterns"] = [
                    "*.tmp", "*.cache", "node_modules/*", ".git/*",
                    "__pycache__/*", "*.pyc", ".DS_Store", "Thumbs.db",
                    "*.swp", "*.swo", "*.bak", "*.backup",
                    "*.pid", "*.lock", "*.socket",
                    # Keep some log exclusions for very large system logs
                    "/var/log/syslog*", "/var/log/kern.log*", "/var/log/auth.log*",
                    "/var/log/daemon.log*", "/var/log/mail.log*", "/var/log/debug*"
                ]
                
                # Add framework indicators for log analysis
                config_data["service_paths"]["framework_indicators"] = {
                    "openai": {
                        "log_patterns": [
                            "openai", "gpt-", "dall-e", "whisper", "tiktoken",
                            "chat/completions", "embeddings", "fine-tunes"
                        ],
                        "type": "api_client",
                        "framework": "openai"
                    },
                    "anthropic": {
                        "log_patterns": [
                            "anthropic", "claude", "bedrock", "messages", "complete"
                        ],
                        "type": "api_client", 
                        "framework": "anthropic"
                    },
                    "huggingface": {
                        "log_patterns": [
                            "huggingface", "transformers", "hf-", "tokenizers",
                            "inference", "feature-extraction", "summarization"
                        ],
                        "type": "nlp_framework",
                        "framework": "huggingface"
                    },
                    "langchain": {
                        "log_patterns": [
                            "langchain", "langgraph", "langsmith", "chains", "agents"
                        ],
                        "type": "agent_framework",
                        "framework": "langchain"
                    },
                    "langfuse": {
                        "log_patterns": [
                            "langfuse", "tracing", "observability"
                        ],
                        "type": "agent_framework",
                        "framework": "langfuse"
                    },
                    "n8n": {
                        "log_patterns": [
                            "n8n", "workflow", "webhook", "execution"
                        ],
                        "type": "workflow_automation",
                        "framework": "n8n"
                    },
                    "zapier": {
                        "log_patterns": [
                            "zapier", "webhooks", "triggers", "actions"
                        ],
                        "type": "workflow_automation",
                        "framework": "zapier"
                    },
                    "tensorflow": {
                        "log_patterns": [
                            "tensorflow", "tf-", "tensorboard", "tflite"
                        ],
                        "type": "ml_framework",
                        "framework": "tensorflow"
                    },
                    "pytorch": {
                        "log_patterns": [
                            "pytorch", "torch", "torchserve", "torchscript"
                        ],
                        "type": "ml_framework",
                        "framework": "pytorch"
                    }
                }
                
                # Add service discovery paths for common AI service locations
                config_data["service_paths"]["service_discovery_paths"] = {
                    "ai_services": [
                        "/opt/ai-services",
                        "/usr/local/ai",
                        "/var/lib/ai-models",
                        "/app/ai-services",
                        "/data/models",
                        "/home/*/ai-projects",
                        "/home/*/ml-projects"
                    ],
                    "log_directories": [
                        "/var/log",
                        "/var/log/nginx",
                        "/var/log/apache2",
                        "/var/log/httpd", 
                        "/var/log/application",
                        "/var/log/ai-services",
                        "/var/log/ml-services",
                        "/opt/logs",
                        "/usr/local/logs",
                        "/app/logs",
                        "/data/logs",
                        "/tmp/logs"
                    ],
                    "config_directories": [
                        "/etc/ai-services",
                        "/etc/nginx",
                        "/etc/apache2",
                        "/etc/httpd",
                        "/opt/ai-services/config",
                        "/app/config",
                        "/home/*/.config/ai"
                    ]
                }
            
            # Update the document
            result = collection.replace_one(
                {"config_type": "scanner_config"},
                {
                    **current_config,
                    "config_data": config_data,
                    "updated_at": datetime.now(timezone.utc)
                }
            )
            
            print(f"✅ Updated log scanning configuration. Modified: {result.modified_count}")
            
        else:
            print("❌ No existing configuration found to update")
            return False
        
        print("\n🎯 Log File Scanning Configuration Updated!")
        print("📊 Changes made:")
        print("   • Removed '*.log' from exclude_patterns")
        print("   • Added common log directories to service_paths")
        print("   • Added log file patterns (*.log, *.log.gz, etc.)")
        print("   • Added framework indicators for log analysis")
        print("   • Added service discovery paths for AI services")
        print("   • Added support for zipped log files")
        print("\n🔍 The system will now scan:")
        print("   • /var/log/* - Standard log directories")
        print("   • *.log, *.log.gz, *.log.bz2 - Log files (including zipped)")
        print("   • AI-specific log patterns (openai.log, langchain.log, etc.)")
        print("   • Framework-specific log content analysis")
        
    except Exception as e:
        print(f"❌ Error updating log scanning configuration: {e}")
        return False
    
    return True

if __name__ == "__main__":
    fix_log_scanning()
