"""
Single Scanner Task for Celery Workers
"""

from celery import current_task
from ..core.celery_app import celery_app
from ..scanners import HTTPScanner, ProcessScanner, PortScanner, EnvironmentScanner
from ..scanners.health_check_scanner import HealthCheckScanner
from ..scanners.path_scanner_task import PathScannerTask
from ..config.config_manager import config_manager
import structlog
import asyncio
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import uuid

logger = structlog.get_logger(__name__)

@celery_app.task(bind=True, name='app.tasks.single_scanner_task.run_single_scanner_task')
def run_single_scanner_task(self, scanner_type: str, scanner_config: Dict[str, Any], timeout: int = 30, session_id: str = None):
    """
    Run a single scanner task using Celery worker
    
    Args:
        scanner_type: Type of scanner to run
        scanner_config: Configuration for the scanner
        timeout: Timeout in seconds
        session_id: Session ID for tracking
    """
    try:
        logger.info(f"Starting single scanner task: {scanner_type}")
        
        # Create scanner instance based on type
        if scanner_type.startswith('path_scanner_'):
            # Extract path and task type from scanner_type
            parts = scanner_type.split('_')
            if len(parts) >= 3:
                task_type = parts[2]  # service_path, python_env, application_dir
                path = scanner_config.get('path_pattern', '')
                
                # Get scanner config
                scanner_config_obj = config_manager.get_scanner_config('service_paths')
                scanner = PathScannerTask(scanner_config_obj, path, task_type)
            else:
                raise ValueError(f"Invalid path scanner type: {scanner_type}")
        elif scanner_type == 'http_scanner':
            scanner = HTTPScanner(scanner_config)
        elif scanner_type == 'process_scanner':
            scanner = ProcessScanner(scanner_config)
        elif scanner_type == 'port_scanner':
            scanner = PortScanner(scanner_config)
        elif scanner_type == 'environment_scanner':
            scanner = EnvironmentScanner(scanner_config)
        elif scanner_type == 'health_check_scanner':
            scanner = HealthCheckScanner(scanner_config)
        else:
            raise ValueError(f"Unknown scanner type: {scanner_type}")
        
        # Run the scanner
        results = asyncio.run(scanner.scan())
        
        logger.info(f"Completed single scanner task: {scanner_type}, found {len(results)} results")
        
        return {
            'scanner_type': scanner_type,
            'results': results,
            'status': 'completed',
            'session_id': session_id,
            'task_id': self.request.id
        }
        
    except Exception as e:
        logger.error(f"Single scanner task failed: {scanner_type}, error: {e}")
        return {
            'scanner_type': scanner_type,
            'results': [],
            'status': 'failed',
            'error': str(e),
            'session_id': session_id,
            'task_id': self.request.id
        }
