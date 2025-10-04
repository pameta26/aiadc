#!/usr/bin/env python3
"""
Create MongoDB System Configuration Collection
"""

import os
import sys
from datetime import datetime, timezone
from pymongo import MongoClient
from pymongo.errors import CollectionInvalid

# MongoDB connection details
MONGODB_URI = "mongodb+srv://aadc_db_user:iR5jQciB0lF3mXkQ@aadc.jkxj8lt.mongodb.net/"
DATABASE_NAME = "ai_agent_discovery"
COLLECTION_NAME = "system_config"

def create_system_config_collection():
    """Create system_config collection with proper schema and indexes"""
    try:
        # Connect to MongoDB
        client = MongoClient(MONGODB_URI)
        db = client[DATABASE_NAME]
        
        # Collection validation schema
        validator = {
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["config_type", "config_data", "version", "created_at", "updated_at"],
                "properties": {
                    "config_type": {
                        "bsonType": "string",
                        "description": "Type of configuration (e.g., scanner_config, app_settings)"
                    },
                    "config_data": {
                        "bsonType": "object",
                        "description": "The actual configuration data"
                    },
                    "version": {
                        "bsonType": "string",
                        "description": "Configuration version"
                    },
                    "created_at": {
                        "bsonType": "date",
                        "description": "Configuration creation timestamp"
                    },
                    "updated_at": {
                        "bsonType": "date",
                        "description": "Configuration last update timestamp"
                    },
                    "tags": {
                        "bsonType": "array",
                        "items": {
                            "bsonType": "string"
                        },
                        "description": "Optional tags for configuration categorization"
                    },
                    "description": {
                        "bsonType": "string",
                        "description": "Optional description of the configuration"
                    }
                }
            }
        }
        
        # Try to create collection with validation
        try:
            db.create_collection(COLLECTION_NAME, validator=validator)
            print(f"✅ Created collection '{COLLECTION_NAME}' with validation schema")
        except CollectionInvalid:
            print(f"ℹ️  Collection '{COLLECTION_NAME}' already exists")
        
        collection = db[COLLECTION_NAME]
        
        # Create indexes
        indexes = [
            {"key": [("config_type", 1)], "unique": True, "name": "config_type_index"},
            {"key": [("updated_at", -1)], "name": "updated_at_index"},
            {"key": [("config_type", 1), ("version", 1)], "name": "config_type_version_index"},
            {"key": [("tags", 1)], "name": "tags_index", "sparse": True}
        ]
        
        for index in indexes:
            try:
                collection.create_index(
                    index["key"],
                    unique=index.get("unique", False),
                    name=index["name"],
                    sparse=index.get("sparse", False),
                    background=True
                )
                print(f"✅ Created index: {index['name']}")
            except Exception as e:
                print(f"ℹ️  Index {index['name']} already exists or error: {e}")
        
        # Default configuration document
        default_config = {
            "config_type": "scanner_config",
            "config_data": {
                "http_log": {
                    "log_paths": [
                        "/var/log/nginx/access.log",
                        "/var/log/apache2/access.log",
                        "/var/log/httpd/access_log",
                        "/var/log/access.log"
                    ],
                    "max_lines_to_scan": 1000,
                    "ai_patterns": {
                        "openai": [
                            "/v1/chat/completions",
                            "/v1/completions",
                            "/v1/embeddings",
                            "/v1/images/generations",
                            "/v1/audio/transcriptions",
                            "/v1/audio/translations",
                            "/v1/fine-tunes",
                            "/v1/models"
                        ],
                        "anthropic": [
                            "/v1/messages",
                            "/v1/complete",
                            "/v1/claude"
                        ],
                        "huggingface": [
                            "/models/",
                            "/inference/",
                            "/feature-extraction/",
                            "/summarization/",
                            "/question-answering/",
                            "/text-generation/",
                            "/fill-mask/",
                            "/zero-shot-classification/",
                            "/sentiment-analysis/"
                        ]
                    }
                },
                "process": {
                    "scan_interval": 60,
                    "ai_process_patterns": [
                        "python.*main.py",
                        "python.*app.py",
                        "python.*server.py",
                        "uvicorn",
                        "gunicorn",
                        "fastapi",
                        "streamlit",
                        "gradio",
                        "jupyter",
                        "tensorboard",
                        "mlflow"
                    ]
                },
                "port": {
                    "target_hosts": ["localhost", "127.0.0.1"],
                    "ip_ranges": ["192.168.1.0/24", "10.0.0.0/8"],
                    "ports": [8000, 8001, 8002, 8080, 8081, 5000, 5001, 3000, 3001, 7860],
                    "scan_timeout": 5,
                    "max_concurrent_scans": 100
                },
                "environment": {
                    "scan_env_vars": True,
                    "scan_config_files": True,
                    "ai_env_patterns": [
                        "OPENAI_API_KEY",
                        "ANTHROPIC_API_KEY",
                        "HUGGINGFACE_API_TOKEN",
                        "GOOGLE_API_KEY",
                        "AZURE_OPENAI_API_KEY",
                        "COHERE_API_KEY",
                        "REPLICATE_API_TOKEN"
                    ]
                },
                "health_check": {
                    "enabled": True,
                    "timeout": 10,
                    "ai_health_endpoints": [
                        "/health", "/status", "/ping", "/ready", "/live", "/alive",
                        "/api/health", "/api/v1/health", "/api/status", "/api/v1/status",
                        "/v2/health/ready", "/v2/health/live", "/-/healthz"
                    ],
                    "standard_endpoints": [
                        "/health", "/status", "/ping", "/ready", "/live", "/alive",
                        "/metrics", "/api/metrics", "/api/v1/metrics", "/prometheus/metrics"
                    ]
                },
                "service_paths": {
                    "enabled": True,
                    "service_paths": [
                        "/opt/ai-services",
                        "/usr/local/ai",
                        "/var/lib/ai-models",
                        "/home/user/ai-projects",
                        "/app/ai-services",
                        "/data/models"
                    ],
                    "model_file_patterns": [
                        "*.pkl", "*.joblib", "*.h5", "*.pb", "*.onnx", "*.pt", "*.pth",
                        "*.bin", "*.safetensors", "*.json", "*.yaml", "*.yml",
                        "config.json", "model.json", "tokenizer.json", "pytorch_model.bin",
                        "tf_model.h5", "model.onnx", "model.pkl", "requirements.txt",
                        "Dockerfile", "docker-compose.yml"
                    ],
                    "config_file_patterns": [
                        "config.json", "config.yaml", "config.yml", ".env",
                        "settings.py", "settings.json", "app.yml", "service.yaml",
                        "model_config.json", "inference_config.yaml"
                    ],
                    "max_depth": 3,
                    "follow_symlinks": False,
                    "scan_hidden_dirs": False,
                    "max_file_size_mb": 100,
                    "timeout_seconds": 30,
                    "max_concurrent_scans": 10,
                    "enable_content_analysis": True
                },
                "file_system": {
                    "scan_paths": ["/opt", "/usr/local", "/var/lib"],
                    "file_patterns": ["*.py", "*.js", "*.json", "*.yaml", "*.yml"],
                    "exclude_patterns": ["*.log", "*.tmp", "node_modules", ".git"],
                    "max_file_size_mb": 10,
                    "scan_timeout": 30
                },
                "network": {
                    "scan_ports": [8000, 8080, 3000, 5000, 7860],
                    "network_ranges": ["127.0.0.1/32", "192.168.0.0/16", "10.0.0.0/8"],
                    "port_timeout": 5,
                    "max_concurrent_scans": 50
                },
                "scan_interval": 300,
                "scanner_timeout": 30,
                "max_retries": 3,
                "retry_delay": 5
            },
            "version": "1.0.0",
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "tags": ["default", "scanner"],
            "description": "Default scanner configuration for AI agent discovery"
        }
        
        # Insert default configuration if it doesn't exist
        if collection.count_documents({"config_type": "scanner_config"}) == 0:
            result = collection.insert_one(default_config)
            print(f"✅ Inserted default configuration with ID: {result.inserted_id}")
        else:
            print("ℹ️  Default scanner configuration already exists")
        
        print("\n🎉 System configuration collection setup completed!")
        print(f"📊 Collection: {COLLECTION_NAME}")
        print("🔧 Indexes: config_type (unique), updated_at, config_type_version, tags")
        print("✅ Validation: JSON Schema validation enabled")
        print("🚀 Ready for configuration storage!")
        
        # Close connection
        client.close()
        
    except Exception as e:
        print(f"❌ Error creating system config collection: {e}")
        sys.exit(1)

if __name__ == "__main__":
    create_system_config_collection()
