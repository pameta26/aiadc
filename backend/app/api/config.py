"""
Configuration Management API
Endpoints for managing scanner configurations
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
import json
from datetime import datetime
import structlog
import ipaddress
import re

from ..config.config_manager import config_manager
from ..config.scanner_configs import ScannerConfigs
from ..core.mongodb import mongodb_manager
from ..core.config import settings

logger = structlog.get_logger(__name__)

def expand_ip_ranges(ip_ranges: List[str]) -> List[str]:
    """Expand IP ranges into individual IP addresses"""
    expanded_ips = []
    
    for ip_range in ip_ranges:
        try:
            # Handle CIDR notation (e.g., 192.168.1.0/24)
            if '/' in ip_range:
                network = ipaddress.IPv4Network(ip_range, strict=False)
                expanded_ips.extend([str(ip) for ip in network.hosts()])
            # Handle range notation (e.g., 192.168.1.1-192.168.1.100)
            elif '-' in ip_range:
                start_ip, end_ip = ip_range.split('-', 1)
                start = ipaddress.IPv4Address(start_ip.strip())
                end = ipaddress.IPv4Address(end_ip.strip())
                
                current = start
                while current <= end:
                    expanded_ips.append(str(current))
                    current += 1
            # Single IP address
            else:
                expanded_ips.append(ip_range.strip())
        except (ipaddress.AddressValueError, ValueError) as e:
            logger.warning(f"Invalid IP range format: {ip_range}, error: {e}")
            continue
    
    return expanded_ips

def get_all_target_hosts(config: Dict[str, Any]) -> List[str]:
    """Get all target hosts including expanded IP ranges"""
    all_hosts = set()
    
    # Add individual target hosts
    port_config = config.get('port', {})
    target_hosts = port_config.get('target_hosts', [])
    all_hosts.update(target_hosts)
    
    # Expand IP ranges
    ip_ranges = port_config.get('ip_ranges', [])
    expanded_ips = expand_ip_ranges(ip_ranges)
    all_hosts.update(expanded_ips)
    
    return list(all_hosts)

def convert_int_keys_to_strings(data: Any) -> Any:
    """Convert integer keys to strings for MongoDB compatibility"""
    if isinstance(data, dict):
        return {str(k): convert_int_keys_to_strings(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [convert_int_keys_to_strings(item) for item in data]
    else:
        return data

router = APIRouter()

class ConfigUpdateRequest(BaseModel):
    """Request model for configuration updates"""
    updates: Dict[str, Any]
    validate: bool = True
    model_config = {
        'protected_namespaces': ()
    }

class ConfigImportRequest(BaseModel):
    """Request model for configuration import"""
    config_data: str
    format: str = "json"
    validate: bool = True

class ConfigResponse(BaseModel):
    """Response model for configuration data"""
    config: Dict[str, Any]
    last_updated: Optional[str] = None
    version: str = "1.0.0"

@router.get("/", response_model=ConfigResponse)
async def get_configuration():
    """Get current scanner configuration"""
    try:
        # Try to load from MongoDB first
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_system_config)
        stored_config = collection.find_one({"config_type": "scanner_config"})
        
        if stored_config:
            config_data = stored_config.get("config_data", {})
            last_updated = stored_config.get("updated_at")
            # Convert datetime to string if needed
            if last_updated and hasattr(last_updated, 'isoformat'):
                last_updated = last_updated.isoformat()
            logger.info("Loaded configuration from MongoDB")
        else:
            # Fallback to file-based config
            config = config_manager.get_config()
            config_data = config.dict()
            last_updated = None
            if config_manager._config_file.exists():
                timestamp = config_manager._config_file.stat().st_mtime
                last_updated = datetime.fromtimestamp(timestamp).isoformat()
            logger.info("Loaded configuration from file")
        
        return ConfigResponse(
            config=config_data,
            last_updated=last_updated,
            version="1.0.0"
        )
    except Exception as e:
        logger.error("Failed to load configuration", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to get configuration: {str(e)}")

@router.get("/targets/expanded")
async def get_expanded_targets():
    """Get all target hosts including expanded IP ranges"""
    try:
        # Get current configuration
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_system_config)
        stored_config = collection.find_one({"config_type": "scanner_config"})
        
        if stored_config:
            config_data = stored_config.get("config_data", {})
        else:
            config = config_manager.get_config()
            config_data = config.dict()
        
        # Get all target hosts including expanded IP ranges
        all_hosts = get_all_target_hosts(config_data)
        
        return {
            "target_hosts": all_hosts,
            "total_count": len(all_hosts),
            "individual_hosts": config_data.get('port', {}).get('target_hosts', []),
            "ip_ranges": config_data.get('port', {}).get('ip_ranges', [])
        }
    except Exception as e:
        logger.error("Failed to get expanded targets", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to get expanded targets: {str(e)}")

class TargetUpdateRequest(BaseModel):
    """Update targets for scanning"""
    hosts: Optional[List[str]] = None
    ports: Optional[List[int]] = None
    paths: Optional[List[str]] = None


@router.put("/targets")
async def update_targets(payload: TargetUpdateRequest):
    """Update hosts, ports, and paths used by scanners"""
    try:
        config = config_manager.get_config()
        updates: Dict[str, Any] = {}

        if payload.hosts is not None:
            updates.setdefault('port', {})['target_hosts'] = payload.hosts
            updates.setdefault('health_check', {})['target_hosts'] = payload.hosts
        if payload.ports is not None:
            updates.setdefault('network', {})['scan_ports'] = payload.ports
        if payload.paths is not None:
            updates.setdefault('file_system', {})['scan_paths'] = payload.paths

        if not updates:
            return {"updated": False, "message": "No changes provided"}

        ok = config_manager.update_config(updates)
        if not ok:
            raise HTTPException(status_code=400, detail="Failed to update targets")

        return {"updated": True, "config": config_manager.get_config().dict()}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update targets: {str(e)}")


class ConfigValidateResponse(BaseModel):
    valid: bool
    reasons: List[str] = []
    normalized: Dict[str, Any]


@router.post("/validate", response_model=ConfigValidateResponse)
async def validate_configuration(config_override: Optional[Dict[str, Any]] = Body(None)):
    """Validate current or provided configuration and report allow/deny with reasons"""
    try:
        current = config_override or config_manager.get_config().dict()

        reasons: List[str] = []
        # Basic checks for user clarity
        hosts = current.get('port', {}).get('target_hosts', [])
        if not hosts:
            reasons.append("No target hosts configured (e.g. ['localhost'])")
        ports = current.get('network', {}).get('scan_ports', [])
        if not ports:
            reasons.append("No ports configured to scan")
        paths = current.get('file_system', {}).get('scan_paths', [])
        if not paths:
            reasons.append("No file system paths configured")

        # Structural validation via pydantic
        is_valid, err = config_manager.validate_config(current)
        if not is_valid:
            reasons.append(err or "Invalid configuration structure")

        return ConfigValidateResponse(
            valid=is_valid and len(reasons) == 0,
            reasons=reasons,
            normalized=ScannerConfigs(**current).dict(),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")


@router.get("/scanner/{scanner_type}")
async def get_scanner_config(scanner_type: str):
    """Get configuration for specific scanner"""
    try:
        config = config_manager.get_scanner_config(scanner_type)
        return {"scanner_type": scanner_type, "config": config}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get scanner configuration: {str(e)}")

@router.put("/scanner/{scanner_type}")
async def update_scanner_config(
    scanner_type: str,
    config_data: Dict[str, Any]
):
    """Update configuration for specific scanner"""
    try:
        # Get current full configuration
        current_config = config_manager.get_config().dict()
        
        # Update specific scanner configuration
        if scanner_type not in current_config:
            raise HTTPException(status_code=400, detail=f"Unknown scanner type: {scanner_type}")
        
        current_config[scanner_type] = config_data
        
        # Validate and save
        is_valid, error = config_manager.validate_config(current_config)
        if not is_valid:
            raise HTTPException(status_code=400, detail=f"Invalid configuration: {error}")
        
        config_manager.load_config(current_config)
        success = config_manager.save_config()
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to save configuration")
        
        return {"message": f"Configuration updated for {scanner_type}", "success": True}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update configuration: {str(e)}")

@router.put("/", response_model=Dict[str, Any])
async def update_configuration(request: ConfigUpdateRequest):
    """Update configuration with validation"""
    try:
        # Update the config manager
        success = config_manager.update_config(request.updates)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update configuration")
        
        # Save to MongoDB
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_system_config)
        config_data = config_manager.get_config().dict()
        
        # Convert integer keys to strings for MongoDB compatibility
        config_data_converted = convert_int_keys_to_strings(config_data)
        
        # Store/update configuration in MongoDB
        collection.update_one(
            {"config_type": "scanner_config"},
            {
                "$set": {
                    "config_type": "scanner_config",
                    "config_data": config_data_converted,
                    "updated_at": datetime.utcnow(),
                    "version": "1.0.0"
                }
            },
            upsert=True
        )
        
        logger.info("Configuration updated and saved to MongoDB")
        return {"message": "Configuration updated successfully", "success": True}
        
    except Exception as e:
        logger.error("Failed to update configuration", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to update configuration: {str(e)}")

@router.get("/scanners")
async def get_scanner_configs():
    """Get all scanner configurations"""
    try:
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_system_config)
        stored_config = collection.find_one({"config_type": "scanner_config"})
        
        if stored_config:
            config_data = stored_config.get("config_data", {})
        else:
            config = config_manager.get_config()
            config_data = config.dict()
        
        return {
            "scanners": {
                "http_log": config_data.get('http_log', {}),
                "process": config_data.get('process', {}),
                "port": config_data.get('port', {}),
                "environment": config_data.get('environment', {}),
                "file_system": config_data.get('file_system', {}),
                "network": config_data.get('network', {}),
                "health_check": config_data.get('health_check', {}),
                "service_paths": config_data.get('service_paths', {})
            },
            "global_settings": {
                "scan_interval": config_data.get('scan_interval', 300),
                "scanner_timeout": config_data.get('scanner_timeout', 30),
                "max_retries": config_data.get('max_retries', 3),
                "retry_delay": config_data.get('retry_delay', 5)
            }
        }
    except Exception as e:
        logger.error("Failed to get scanner configurations", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to get scanner configurations: {str(e)}")

@router.put("/scanners/{scanner_type}")
async def update_scanner_config(scanner_type: str, config_data: Dict[str, Any]):
    """Update specific scanner configuration"""
    try:
        # Validate scanner type
        valid_scanners = ['http_log', 'process', 'port', 'environment', 'file_system', 'network', 'health_check', 'service_paths']
        if scanner_type not in valid_scanners:
            raise HTTPException(status_code=400, detail=f"Invalid scanner type. Must be one of: {valid_scanners}")
        
        # Get current configuration
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_system_config)
        stored_config = collection.find_one({"config_type": "scanner_config"})
        
        if stored_config:
            current_config = stored_config.get("config_data", {})
        else:
            config = config_manager.get_config()
            current_config = config.dict()
        
        # Update the specific scanner configuration
        current_config[scanner_type] = config_data
        
        # Update the config manager
        success = config_manager.update_config({scanner_type: config_data})
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update scanner configuration")
        
        # Convert integer keys to strings for MongoDB compatibility
        current_config_converted = convert_int_keys_to_strings(current_config)
        
        # Save to MongoDB
        collection.update_one(
            {"config_type": "scanner_config"},
            {
                "$set": {
                    "config_type": "scanner_config",
                    "config_data": current_config_converted,
                    "updated_at": datetime.utcnow(),
                    "version": "1.0.0"
                }
            },
            upsert=True
        )
        
        logger.info(f"Updated {scanner_type} scanner configuration and saved to MongoDB")
        return {"message": f"{scanner_type} scanner configuration updated successfully", "success": True}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update {scanner_type} scanner configuration", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to update scanner configuration: {str(e)}")

@router.post("/import")
async def import_configuration(request: ConfigImportRequest):
    """Import configuration from JSON/YAML string"""
    try:
        success = config_manager.import_config(
            request.config_data, 
            request.format
        )
        
        if not success:
            raise HTTPException(status_code=400, detail="Failed to import configuration")
        
        return {"message": "Configuration imported successfully", "success": True}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to import configuration: {str(e)}")

@router.get("/export")
async def export_configuration(
    format: str = Query("json", regex="^(json|yaml)$")
):
    """Export configuration in JSON or YAML format"""
    try:
        config_data = config_manager.export_config(format)
        return {
            "format": format,
            "config": config_data,
            "success": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export configuration: {str(e)}")

@router.post("/reset")
async def reset_configuration():
    """Reset configuration to defaults"""
    try:
        success = config_manager.reset_to_defaults()
        if not success:
            raise HTTPException(status_code=500, detail="Failed to reset configuration")
        
        return {"message": "Configuration reset to defaults", "success": True}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reset configuration: {str(e)}")

@router.get("/history")
async def get_configuration_history():
    """Get configuration change history"""
    try:
        history = config_manager.get_config_history()
        return {"history": history, "success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get configuration history: {str(e)}")

@router.post("/restore/{backup_file}")
async def restore_configuration(backup_file: str):
    """Restore configuration from backup"""
    try:
        success = config_manager.restore_config(backup_file)
        if not success:
            raise HTTPException(status_code=400, detail="Failed to restore configuration")
        
        return {"message": f"Configuration restored from {backup_file}", "success": True}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to restore configuration: {str(e)}")


@router.get("/scanners")
async def get_available_scanners():
    """Get list of available scanner types"""
    return {
        "scanners": [
            {
                "type": "http_log",
                "name": "HTTP Log Scanner",
                "description": "Scans web server logs for AI API calls"
            },
            {
                "type": "process",
                "name": "Process Scanner", 
                "description": "Identifies running AI processes"
            },
            {
                "type": "port",
                "name": "Port Scanner",
                "description": "Discovers AI services on common ports"
            },
            {
                "type": "environment",
                "name": "Environment Scanner",
                "description": "Finds AI configurations in environment variables"
            },
            {
                "type": "file_system",
                "name": "File System Scanner",
                "description": "Locates AI model files and configurations"
            },
            {
                "type": "network",
                "name": "Network Scanner",
                "description": "Monitors network traffic for AI API calls"
            }
        ],
        "success": True
    }

@router.get("/patterns")
async def get_patterns():
    """Get all AI detection patterns"""
    try:
        config = config_manager.get_config()
        
        patterns = {
            "http_patterns": config.http_log.ai_patterns,
            "process_frameworks": config.process.ai_frameworks,
            "port_services": config.port.ai_ports,
            "env_patterns": config.environment.ai_env_patterns,
            "file_extensions": config.file_system.model_file_extensions,
            "network_ports": config.network.scan_ports
        }
        
        return {"patterns": patterns, "success": True}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get patterns: {str(e)}")

@router.put("/patterns/{pattern_type}")
async def update_patterns(
    pattern_type: str,
    patterns: Dict[str, Any] = Body(...)
):
    """Update AI detection patterns for specific type"""
    try:
        config = config_manager.get_config()
        current_config = config.dict()
        
        # Update specific pattern type
        pattern_mapping = {
            "http_patterns": ("http_log", "ai_patterns"),
            "process_frameworks": ("process", "ai_frameworks"),
            "port_services": ("port", "ai_ports"),
            "env_patterns": ("environment", "ai_env_patterns"),
            "file_extensions": ("file_system", "model_file_extensions"),
            "network_ports": ("network", "scan_ports")
        }
        
        if pattern_type not in pattern_mapping:
            raise HTTPException(status_code=400, detail=f"Unknown pattern type: {pattern_type}")
        
        scanner_type, pattern_key = pattern_mapping[pattern_type]
        current_config[scanner_type][pattern_key] = patterns
        
        # Validate and save
        is_valid, error = config_manager.validate_config(current_config)
        if not is_valid:
            raise HTTPException(status_code=400, detail=f"Invalid configuration: {error}")
        
        config_manager.load_config(current_config)
        success = config_manager.save_config()
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to save patterns")
        
        return {"message": f"Patterns updated for {pattern_type}", "success": True}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update patterns: {str(e)}")

# Auto-scan Configuration Models
class AutoScanConfig(BaseModel):
    enabled: bool
    frequency: str  # 30_min, 1_hour, 2_hours, 6_hours, 12_hours, 1_day, 7_days

class AutoScanStatus(BaseModel):
    enabled: bool
    frequency: str
    frequency_seconds: int
    next_scan_time: Optional[str] = None

@router.get("/auto-scan", response_model=AutoScanStatus)
async def get_auto_scan_config():
    """Get current auto-scan configuration"""
    try:
        return AutoScanStatus(
            enabled=settings.auto_scan_enabled,
            frequency=settings.auto_scan_frequency,
            frequency_seconds=settings.auto_scan_frequency_seconds,
            next_scan_time=None  # Could be calculated if needed
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get auto-scan config: {str(e)}")

@router.post("/auto-scan")
async def update_auto_scan_config(config: AutoScanConfig):
    """Update auto-scan configuration"""
    try:
        # Validate frequency
        valid_frequencies = ["30_min", "1_hour", "2_hours", "6_hours", "12_hours", "1_day", "7_days"]
        if config.frequency not in valid_frequencies:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid frequency. Must be one of: {', '.join(valid_frequencies)}"
            )
        
        # Update settings (this will require a restart to take effect)
        settings.auto_scan_enabled = config.enabled
        settings.auto_scan_frequency = config.frequency
        settings.auto_scan_frequency_seconds = settings._calculate_frequency_seconds(config.frequency)
        
        logger.info("Auto-scan configuration updated", 
                   enabled=config.enabled, 
                   frequency=config.frequency)
        
        return {
            "message": "Auto-scan configuration updated successfully",
            "config": {
                "enabled": config.enabled,
                "frequency": config.frequency,
                "frequency_seconds": settings.auto_scan_frequency_seconds
            },
            "note": "Configuration will take effect after restart"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update auto-scan config: {str(e)}")

@router.post("/auto-scan/toggle")
async def toggle_auto_scan():
    """Toggle auto-scan on/off"""
    try:
        settings.auto_scan_enabled = not settings.auto_scan_enabled
        
        logger.info("Auto-scan toggled", enabled=settings.auto_scan_enabled)
        
        return {
            "message": f"Auto-scan {'enabled' if settings.auto_scan_enabled else 'disabled'}",
            "enabled": settings.auto_scan_enabled,
            "note": "Configuration will take effect after restart"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to toggle auto-scan: {str(e)}")
