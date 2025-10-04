"""
Configuration Management System
Handles loading, validation, and updating of scanner configurations
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, Union
from datetime import datetime
import structlog

from .scanner_configs import ScannerConfigs, HTTPLogConfig, ProcessScannerConfig, PortScannerConfig, EnvironmentScannerConfig, FileSystemScannerConfig, NetworkScannerConfig, HealthCheckScannerConfig

logger = structlog.get_logger(__name__)

class ConfigManager:
    """Manages scanner configurations with validation and persistence"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        self._config: Optional[ScannerConfigs] = None
        self._config_file = self.config_dir / "scanner_config.json"
        self._backup_dir = self.config_dir / "backups"
        self._backup_dir.mkdir(exist_ok=True)
    
    def load_config(self, config_source: Optional[Union[str, Dict[str, Any]]] = None) -> ScannerConfigs:
        """Load configuration preferring MongoDB, then file, then defaults"""
        try:
            if config_source is None:
                # 1) Try to load from MongoDB system_config
                try:
                    config_data = self._load_from_mongodb()
                    if config_data is not None:
                        self._config = ScannerConfigs(**config_data)
                        logger.info("Configuration loaded from MongoDB")
                        return self._config
                except Exception as e:
                    logger.warning("Could not load configuration from MongoDB, falling back to file", error=str(e))

                # 2) Try to load from file
                if self._config_file.exists():
                    config_source = self._config_file
                else:
                    # 3) Use default configuration
                    config_source = self._get_default_config()
            
            if isinstance(config_source, (str, Path)):
                config_source = Path(config_source)
                if config_source.suffix == '.yaml' or config_source.suffix == '.yml':
                    with open(config_source, 'r') as f:
                        config_data = yaml.safe_load(f)
                elif config_source.suffix == '.json':
                    with open(config_source, 'r') as f:
                        config_data = json.load(f)
                else:
                    raise ValueError(f"Unsupported config file format: {config_source.suffix}")
            else:
                config_data = config_source
            
            # Validate and create configuration
            self._config = ScannerConfigs(**config_data)
            logger.info("Configuration loaded successfully", source=str(config_source))
            return self._config
            
        except Exception as e:
            logger.error("Failed to load configuration", error=str(e))
            # Fallback to default configuration
            self._config = self._get_default_config()
            return self._config
    
    def save_config(self, config: Optional[ScannerConfigs] = None) -> bool:
        """Save configuration to both MongoDB and file"""
        try:
            if config is None:
                config = self._config
            
            if config is None:
                logger.error("No configuration to save")
                return False
            
            # Save to MongoDB first
            mongodb_success = self._save_to_mongodb(config)
            
            # Create backup before saving to file
            self._create_backup()
            
            # Save configuration to file as backup
            with open(self._config_file, 'w') as f:
                json.dump(config.dict(), f, indent=2, default=str)
            
            logger.info("Configuration saved successfully", 
                       mongodb=mongodb_success, 
                       file=str(self._config_file))
            return True
            
        except Exception as e:
            logger.error("Failed to save configuration", error=str(e))
            return False
    
    def _save_to_mongodb(self, config: ScannerConfigs) -> bool:
        """Save configuration to MongoDB"""
        try:
            from ..core.mongodb import mongodb_manager
            from ..core.config import settings
            from datetime import datetime, timezone
            
            collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_system_config)
            
            # Prepare configuration document
            config_document = {
                "config_type": "scanner_config",
                "config_data": config.dict(),
                "version": "1.0.0",
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
            
            # Upsert configuration (update if exists, create if not)
            result = collection.replace_one(
                {"config_type": "scanner_config"},
                config_document,
                upsert=True
            )
            
            logger.info("Configuration saved to MongoDB", 
                       upserted=bool(result.upserted_id),
                       modified=result.modified_count)
            return True
            
        except Exception as e:
            logger.error("Failed to save configuration to MongoDB", error=str(e))
            return False

    def _load_from_mongodb(self) -> Optional[Dict[str, Any]]:
        """Attempt to load configuration from MongoDB system_config"""
        try:
            from ..core.mongodb import mongodb_manager
            from ..core.config import settings
            collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_system_config)
            stored = collection.find_one({"config_type": "scanner_config"})
            if stored and stored.get("config_data"):
                return stored["config_data"]
            return None
        except Exception as e:
            logger.warning("Failed to load configuration from MongoDB", error=str(e))
            return None
    
    def update_config(self, updates: Dict[str, Any]) -> bool:
        """Update specific configuration sections"""
        try:
            if self._config is None:
                self.load_config()
            
            # Update configuration
            current_config = self._config.dict()
            
            # For health_check updates, use remove_missing=True to clean up old fields
            if 'health_check' in updates:
                self._deep_update(current_config, updates, remove_missing=True)
            else:
                self._deep_update(current_config, updates)
            
            # Validate updated configuration
            updated_config = ScannerConfigs(**current_config)
            self._config = updated_config
            
            # Save updated configuration
            return self.save_config()
            
        except Exception as e:
            logger.error("Failed to update configuration", error=str(e))
            return False
    
    def get_config(self) -> ScannerConfigs:
        """Get current configuration"""
        if self._config is None:
            self.load_config()
        return self._config
    
    def get_scanner_config(self, scanner_type: str) -> Dict[str, Any]:
        """Get configuration for specific scanner"""
        config = self.get_config()
        
        scanner_configs = {
            'http_log': config.http_log,
            'process': config.process,
            'port': config.port,
            'environment': config.environment,
            'file_system': config.file_system,
            'network': config.network,
            'health_check': config.health_check,
            'service_paths': getattr(config, 'service_paths', None)
        }
        
        if scanner_type not in scanner_configs:
            raise ValueError(f"Unknown scanner type: {scanner_type}")
        
        return scanner_configs[scanner_type].dict() if scanner_configs[scanner_type] is not None else {}
    
    def validate_config(self, config_data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate configuration data"""
        try:
            ScannerConfigs(**config_data)
            return True, None
        except Exception as e:
            return False, str(e)
    
    def export_config(self, format: str = 'json') -> str:
        """Export configuration in specified format"""
        config = self.get_config()
        
        if format == 'json':
            return json.dumps(config.dict(), indent=2, default=str)
        elif format == 'yaml':
            return yaml.dump(config.dict(), default_flow_style=False)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def import_config(self, config_data: str, format: str = 'json') -> bool:
        """Import configuration from string"""
        try:
            if format == 'json':
                data = json.loads(config_data)
            elif format == 'yaml':
                data = yaml.safe_load(config_data)
            else:
                raise ValueError(f"Unsupported import format: {format}")
            
            # Validate imported configuration
            is_valid, error = self.validate_config(data)
            if not is_valid:
                logger.error("Invalid configuration data", error=error)
                return False
            
            # Load and save configuration
            self.load_config(data)
            return self.save_config()
            
        except Exception as e:
            logger.error("Failed to import configuration", error=str(e))
            return False
    
    def reset_to_defaults(self) -> bool:
        """Reset configuration to defaults"""
        try:
            self._config = self._get_default_config()
            return self.save_config()
        except Exception as e:
            logger.error("Failed to reset configuration", error=str(e))
            return False
    
    def get_config_history(self) -> list[Dict[str, Any]]:
        """Get configuration change history"""
        history = []
        
        for backup_file in self._backup_dir.glob("*.json"):
            try:
                stat = backup_file.stat()
                history.append({
                    'file': backup_file.name,
                    'timestamp': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'size': stat.st_size
                })
            except Exception as e:
                logger.warning("Failed to read backup file", file=str(backup_file), error=str(e))
        
        # Sort by timestamp (newest first)
        history.sort(key=lambda x: x['timestamp'], reverse=True)
        return history
    
    def restore_config(self, backup_file: str) -> bool:
        """Restore configuration from backup"""
        try:
            backup_path = self._backup_dir / backup_file
            if not backup_path.exists():
                logger.error("Backup file not found", file=backup_file)
                return False
            
            self.load_config(backup_path)
            return self.save_config()
            
        except Exception as e:
            logger.error("Failed to restore configuration", error=str(e))
            return False
    
    def _get_default_config(self) -> ScannerConfigs:
        """Get default configuration"""
        return ScannerConfigs()
    
    def _create_backup(self) -> None:
        """Create backup of current configuration"""
        if self._config_file.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = self._backup_dir / f"config_backup_{timestamp}.json"
            
            try:
                import shutil
                shutil.copy2(self._config_file, backup_file)
                logger.info("Configuration backup created", backup=str(backup_file))
            except Exception as e:
                logger.warning("Failed to create backup", error=str(e))
    
    def _deep_update(self, base_dict: Dict[str, Any], update_dict: Dict[str, Any], remove_missing: bool = False) -> None:
        """Deep update dictionary with support for field removal"""
        if remove_missing:
            # Remove fields that are not in update_dict
            keys_to_remove = [key for key in base_dict.keys() if key not in update_dict]
            logger.info(f"Removing missing fields: {keys_to_remove}")
            for key in keys_to_remove:
                del base_dict[key]
        
        for key, value in update_dict.items():
            if value is None:
                # Remove field if value is None
                if key in base_dict:
                    logger.info(f"Removing field {key} (set to None)")
                    del base_dict[key]
            elif key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                self._deep_update(base_dict[key], value, remove_missing)
            else:
                base_dict[key] = value

# Global configuration manager instance
config_manager = ConfigManager()
