"""
Configuration Initialization
Initialize default configuration files on startup
"""

import json
from pathlib import Path
import structlog

from .config_manager import config_manager
from .scanner_configs import ScannerConfigs

logger = structlog.get_logger(__name__)

def initialize_configuration():
    """Initialize configuration system with default values"""
    try:
        # Create config directory if it doesn't exist
        config_dir = Path("config")
        config_dir.mkdir(exist_ok=True)
        
        # Check if configuration file exists
        config_file = config_dir / "scanner_config.json"
        
        if not config_file.exists():
            logger.info("No configuration file found, creating default configuration")
            
            # Create default configuration
            default_config = ScannerConfigs()
            
            # Save default configuration
            with open(config_file, 'w') as f:
                json.dump(default_config.dict(), f, indent=2, default=str)
            
            logger.info("Default configuration created", file=str(config_file))
        else:
            logger.info("Configuration file found, loading existing configuration")
        
        # Load configuration (from file or defaults)
        config_manager.load_config()

        # Persist current configuration to MongoDB (and keep file as backup)
        # This guarantees the default config exists in system_config on first boot
        saved = config_manager.save_config()
        if saved:
            logger.info("Configuration persisted to MongoDB and file")
        else:
            logger.warning("Configuration could not be persisted; continuing with in-memory config")
        
        logger.info("Configuration system initialized successfully")
        
        return True
        
    except Exception as e:
        logger.error("Failed to initialize configuration", error=str(e))
        return False

def create_sample_config():
    """Create a sample configuration file with common customizations"""
    try:
        config_dir = Path("config")
        config_dir.mkdir(exist_ok=True)
        
        sample_config = {
            "http_log": {
                "log_paths": [
                    "/var/log/nginx/access.log",
                    "/var/log/apache2/access.log",
                    "/var/log/httpd/access_log",
                    "/var/log/access.log",
                    "/opt/ai-apps/logs/access.log"  # Custom log path
                ],
                "max_lines_to_scan": 2000,
                "ai_patterns": {
                    "custom_ai_service": [
                        r'/api/v1/ai/',
                        r'/ml/predict',
                        r'/ai/inference'
                    ]
                }
            },
            "process": {
                "include_system_processes": False,
                "min_memory_mb": 5,
                "ai_frameworks": {
                    "custom_framework": {
                        "patterns": ["my-ai-app", "custom-ml"],
                        "type": "custom_framework",
                        "framework": "custom"
                    }
                }
            },
            "port": {
                "target_hosts": [
                    "localhost",
                    "127.0.0.1",
                    "192.168.1.100",  # Custom host
                    "10.0.0.50"       # Another custom host
                ],
                "ai_ports": {
                    9001: {"service": "custom_ai_service", "type": "ai_service"},
                    9002: {"service": "ml_pipeline", "type": "ml_service"}
                }
            },
            "environment": {
                "ai_env_patterns": {
                    "custom_ai": {
                        "patterns": ["CUSTOM_AI_API_KEY", "CUSTOM_AI_ENDPOINT"],
                        "type": "custom_client",
                        "framework": "custom"
                    }
                }
            },
            "scan_interval": 180,  # 3 minutes
            "scanner_timeout": 10
        }
        
        sample_file = config_dir / "sample_config.json"
        with open(sample_file, 'w') as f:
            json.dump(sample_config, f, indent=2)
        
        logger.info("Sample configuration created", file=str(sample_file))
        return True
        
    except Exception as e:
        logger.error("Failed to create sample configuration", error=str(e))
        return False

if __name__ == "__main__":
    # Initialize configuration when run directly
    initialize_configuration()
    create_sample_config()
