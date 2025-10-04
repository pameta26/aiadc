#!/usr/bin/env python3
"""
Periodic Monitoring Tasks
"""
from celery import shared_task
from celery.schedules import crontab
from datetime import datetime, timezone
import logging

from ..core.celery_app import celery_app
from .monitoring_tasks import collect_monitoring_data

logger = logging.getLogger(__name__)

# Configure periodic tasks
@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    """Setup periodic monitoring tasks"""
    
    # Collect monitoring data every 30 seconds
    sender.add_periodic_task(
        30.0,  # Every 30 seconds
        collect_monitoring_data.s(),
        name='collect-monitoring-data-30s'
    )
    
    # Collect monitoring data every 5 minutes (backup)
    sender.add_periodic_task(
        300.0,  # Every 5 minutes
        collect_monitoring_data.s(),
        name='collect-monitoring-data-5m'
    )

@shared_task(bind=True, name="start_monitoring_collection")
def start_monitoring_collection(self):
    """
    Start the monitoring data collection process
    """
    logger.info("Starting periodic monitoring collection")
    
    try:
        # Trigger immediate collection
        result = collect_monitoring_data.delay()
        
        return {
            'status': 'started',
            'task_id': result.id,
            'message': 'Monitoring collection started'
        }
        
    except Exception as e:
        logger.error(f"Failed to start monitoring collection: {e}")
        return {
            'status': 'error',
            'error': str(e)
        }

@shared_task(bind=True, name="stop_monitoring_collection")
def stop_monitoring_collection(self):
    """
    Stop the monitoring data collection process
    """
    logger.info("Stopping periodic monitoring collection")
    
    try:
        # Revoke periodic tasks
        celery_app.control.revoke('collect-monitoring-data-30s')
        celery_app.control.revoke('collect-monitoring-data-5m')
        
        return {
            'status': 'stopped',
            'message': 'Monitoring collection stopped'
        }
        
    except Exception as e:
        logger.error(f"Failed to stop monitoring collection: {e}")
        return {
            'status': 'error',
            'error': str(e)
        }
