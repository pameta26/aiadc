"""
Task monitoring handlers for Celery events
"""

from celery import signals
from celery.signals import task_success, task_failure, task_received
from datetime import datetime, timezone
import structlog
from ..core.mongodb import mongodb_manager
from ..core.config import settings

logger = structlog.get_logger(__name__)

# Global counters for tracking tasks
task_counters = {
    'total_received': 0,
    'total_started': 0,
    'total_successful': 0,
    'total_failed': 0,
    'active_tasks': 0
}

@task_received.connect
def task_received_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, **kwds):
    """Handle task received event"""
    try:
        task_counters['total_received'] += 1
        task_counters['active_tasks'] += 1
        
        task_name = (getattr(task, 'name', None) or getattr(sender, 'name', None) or 'unknown')
        logger.info(f"Task received: {task_id} - {task_name}")
        
        # Update monitoring collection
        update_task_monitoring(
            task_id=task_id,
            task_name=task_name,
            status='received',
            event_type='task_received'
        )
        
    except Exception as e:
        logger.error(f"Error in task_received_handler: {e}")

# Note: task_started signal is not available in this Celery version
# We'll track started tasks in the success/failure handlers

@task_success.connect
def task_success_handler(sender=None, task_id=None, result=None, **kwds):
    """Handle task success event"""
    try:
        task_counters['total_successful'] += 1
        task_counters['active_tasks'] = max(0, task_counters['active_tasks'] - 1)
        
        logger.info(f"Task completed successfully: {task_id}")
        
        # Update monitoring collection
        update_task_monitoring(
            task_id=task_id,
            task_name=sender.name if sender else 'unknown',
            status='success',
            event_type='task_success',
            result=result
        )
        
    except Exception as e:
        logger.error(f"Error in task_success_handler: {e}")

@task_failure.connect
def task_failure_handler(sender=None, task_id=None, exception=None, traceback=None, **kwds):
    """Handle task failure event"""
    try:
        task_counters['total_failed'] += 1
        task_counters['active_tasks'] = max(0, task_counters['active_tasks'] - 1)
        
        logger.error(f"Task failed: {task_id} - {exception}")
        
        # Update monitoring collection
        update_task_monitoring(
            task_id=task_id,
            task_name=sender.name if sender else 'unknown',
            status='failure',
            event_type='task_failure',
            error=str(exception) if exception else None
        )
        
    except Exception as e:
        logger.error(f"Error in task_failure_handler: {e}")

def update_task_monitoring(task_id: str, task_name: str, status: str, event_type: str, result=None, error=None):
    """Update monitoring collection with task event"""
    try:
        # Get current worker stats
        from .monitoring_tasks import get_celery_worker_stats
        celery_stats = get_celery_worker_stats()
        
        # Create task event document
        task_event_doc = {
            'task_id': task_id,
            'task_name': task_name,
            'status': status,
            'event_type': event_type,
            'timestamp': datetime.now(timezone.utc),
            'counters': task_counters.copy(),
            'worker_stats': celery_stats,
            'result': result,
            'error': error,
            'summary': {
                'total_received': task_counters['total_received'],
                'total_started': task_counters['total_started'],
                'total_successful': task_counters['total_successful'],
                'total_failed': task_counters['total_failed'],
                'active_tasks': task_counters['active_tasks'],
                'success_rate': (task_counters['total_successful'] / max(1, task_counters['total_successful'] + task_counters['total_failed'])) * 100,
                'total_workers': celery_stats.get('total_workers', 0),
                'active_workers': celery_stats.get('active_workers', 0)
            },
            'metadata': {
                'collection_method': 'celery_signal_handler',
                'version': '1.0.0'
            }
        }
        
        # Store in monitoring collection
        monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        result = monitoring_collection.insert_one(task_event_doc)
        
        logger.debug(f"Updated monitoring for task {task_id} - {status}")
        
        # Also update workers collection with current stats
        if celery_stats.get('worker_details'):
            workers_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_workers)
            
            for worker_name, worker_data in celery_stats['worker_details'].items():
                workers_collection.update_one(
                    {'name': worker_name},
                    {'$set': {
                        **worker_data,
                        'last_updated': datetime.now(timezone.utc),
                        'last_task_id': task_id,
                        'tasks_handled': worker_data.get('tasks_handled', 0) + 1
                    }},
                    upsert=True
                )
        
    except Exception as e:
        logger.error(f"Failed to update task monitoring: {e}")

def get_task_counters():
    """Get current task counters"""
    return task_counters.copy()

def reset_task_counters():
    """Reset task counters"""
    global task_counters
    task_counters = {
        'total_received': 0,
        'total_started': 0,
        'total_successful': 0,
        'total_failed': 0,
        'active_tasks': 0
    }
