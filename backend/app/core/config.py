from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Database Configuration
    database_url: str = "mongodb://admin:password@mongodb:27017/"
    mongodb_database: str = "ai_agent_discovery"
    mongodb_collection_agents: str = "agents"
    mongodb_collection_models: str = "models"
    mongodb_collection_discovery_sessions: str = "discovery_sessions"
    mongodb_collection_detection_patterns: str = "detection_patterns"
    mongodb_collection_system_config: str = "system_config"
    mongodb_collection_audit_log: str = "audit_log"
    mongodb_collection_scan_execution_logs: str = "scan_execution_logs"
    mongodb_collection_workers: str = "workers"
    mongodb_collection_monitoring: str = "monitoring_data"  # Collection for monitoring data
    
    # MongoDB Local Settings
    mongodb_ssl: bool = False
    mongodb_retry_writes: bool = True
    mongodb_max_pool_size: int = 100
    mongodb_min_pool_size: int = 5
    mongodb_max_idle_time_ms: int = 30000
    mongodb_connect_timeout_ms: int = 10000
    mongodb_server_selection_timeout_ms: int = 5000
    
    # Other Services
    redis_url: str = "redis://localhost:6379"
    redis_db: int = 0
    elasticsearch_url: str = "http://localhost:9200"
    elasticsearch_index_prefix: str = "aadc"
    
    # Scanner settings
    scan_interval: int = 300  # 5 minutes
    log_paths: List[str] = [
        "/var/log/nginx/access.log",
        "/var/log/apache2/access.log",
        "/var/log/httpd/access_log",
        "/Users/mannatsaini/Desktop/Code/aadc/backend/server.log"
    ]
    target_hosts: List[str] = ["localhost", "127.0.0.1", "mongodb"]
    scanner_timeout: int = 5
    
    # API settings
    api_host: str = "0.0.0.0"
    api_port: int = 8005
    api_prefix: str = "/api/v1"
    
    # Security settings
    secret_key: str = "your-secret-key-change-in-production"
    jwt_secret: str = "your-jwt-secret-change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # CORS settings
    allowed_origins: List[str] = ["http://localhost:3000", "http://localhost:3001", "http://localhost:8080", "http://localhost:8005", "http://34.42.158.73:3000", "http://34.42.158.73:3001", "http://34.42.158.73:5555", "http://34.42.158.73:27017", "http://34.42.158.73:8005", "http://34.42.158.73:6379"]
    
    # Monitoring
    enable_metrics: bool = True
    metrics_port: int = 9090
    
    # Discovery Settings
    max_concurrent_scans: int = 5
    scan_timeout_seconds: int = 30
    default_scan_depth: str = "medium"
    
    # Auto-scan Configuration
    auto_scan_enabled: bool = False  # Disabled by default for manual testing
    auto_scan_frequency: str = "1_hour"  # Options: 30_min, 1_hour, 2_hours, 6_hours, 12_hours, 1_day, 7_days
    
    # Celery Configuration
    celery_worker_pool: str = "prefork"
    celery_worker_concurrency: int = 4
    
    # LLM Configuration
    llm_provider: str = "openai"  # Options: openai, anthropic, none
    llm_model: Optional[str] = None  # e.g., gpt-4, claude-3-sonnet-20240229
    llm_api_key: Optional[str] = None
    llm_enabled: bool = False  # Disable LLM enrichment by default
    
    # Environment
    environment: str = "development"
    debug: bool = True
    
    # Additional fields from env file
    log_level: str = "INFO"
    scan_interval_seconds: int = 300
    cors_origins: str = "http://localhost:3000,http://localhost:8080,http://localhost:8005, http://34.42.158.73:3000, http://34.42.158.73:3001, http://34.42.158.73:5555, http://34.42.158.73:27017, http://34.42.158.73:8005, http://34.42.158.73:6379"
    
    def _calculate_frequency_seconds(self, frequency: str) -> int:
        """Calculate frequency in seconds from string format"""
        frequency_map = {
            "30_min": 30 * 60,      # 30 minutes
            "1_hour": 60 * 60,      # 1 hour
            "2_hours": 2 * 60 * 60,  # 2 hours
            "6_hours": 6 * 60 * 60,  # 6 hours
            "12_hours": 12 * 60 * 60, # 12 hours
            "1_day": 24 * 60 * 60,   # 1 day
            "7_days": 7 * 24 * 60 * 60, # 7 days
        }
        return frequency_map.get(frequency, 3600)  # Default to 1 hour
    
    @property
    def auto_scan_frequency_seconds(self) -> int:
        """Calculate auto-scan frequency in seconds"""
        return self._calculate_frequency_seconds(self.auto_scan_frequency)
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from env file

# Create settings instance
settings = Settings()
