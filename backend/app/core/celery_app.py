"""
Celery Configuration for AI Agent Discovery & Catalog
"""
from celery import Celery
from celery.signals import worker_ready, worker_shutdown
from kombu import Queue
import structlog
from .config import settings

logger = structlog.get_logger(__name__)

# Create Celery app
celery_app = Celery(
    "aadc",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "app.tasks.discovery_tasks",
        "app.tasks.scanner_tasks", 
        "app.tasks.maintenance_tasks",
        "app.tasks.monitoring_tasks",
        "app.tasks.single_scanner_task",
        "app.tasks.task_monitoring"
    ]
)

# Celery configuration
celery_app.conf.update(
    # Task routing
    task_routes={
        'app.tasks.discovery_tasks.*': {'queue': 'discovery'},
        'app.tasks.scanner_tasks.*': {'queue': 'scanners'},
        'app.tasks.maintenance_tasks.*': {'queue': 'maintenance'},
    },
    
    # Queue configuration
    task_default_queue='default',
    task_queues=(
        Queue('default', routing_key='default'),
        Queue('discovery', routing_key='discovery'),
        Queue('scanners', routing_key='scanners'),
        Queue('maintenance', routing_key='maintenance'),
    ),
    
    # Task execution
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    
    # Task time limits
    task_soft_time_limit=1800,  # 30 minutes
    task_time_limit=2400,       # 40 minutes
    worker_prefetch_multiplier=1,
    
    # Result backend settings
    result_expires=3600,  # 1 hour
    result_persistent=True,
    
    # Task retry settings
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    
    # Monitoring
    worker_send_task_events=True,
    task_send_sent_event=True,
    
    # Beat schedule for periodic tasks
    beat_schedule={
        'discovery-scan-every-5-minutes': {
            'task': 'app.tasks.discovery_tasks.run_scheduled_discovery_scan',
            'schedule': 300.0,  # 5 minutes
        },
        'cleanup-old-sessions-every-hour': {
            'task': 'app.tasks.maintenance_tasks.cleanup_old_discovery_sessions',
            'schedule': 3600.0,  # 1 hour
        },
        'update-agent-status-every-minute': {
            'task': 'app.tasks.maintenance_tasks.update_agent_status',
            'schedule': 60.0,  # 1 minute
        },
        'generate-daily-report': {
            'task': 'app.tasks.maintenance_tasks.generate_daily_report',
            'schedule': 86400.0,  # 24 hours
        },
        'update-task-monitoring': {
            'task': 'collect_monitoring_data',
            'schedule': 60.0,  # 1 minute
        },
    },
    
    # Worker configuration
    worker_pool=settings.celery_worker_pool,
    worker_concurrency=settings.celery_worker_concurrency,
    worker_max_tasks_per_child=1000,
    worker_disable_rate_limits=True,
    
    # Security
    worker_hijack_root_logger=False,
    worker_log_color=False,
)

@worker_ready.connect
def worker_ready_handler(sender=None, **kwargs):
    """Handler called when worker is ready"""
    logger.info("Celery worker is ready", worker=sender)

@worker_shutdown.connect  
def worker_shutdown_handler(sender=None, **kwargs):
    """Handler called when worker is shutting down"""
    logger.info("Celery worker is shutting down", worker=sender)

# Task base class with common functionality
class AADCTask(celery_app.Task):
    """Base task class for AADC with common functionality"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure"""
        logger.error(
            "Task failed",
            task_id=task_id,
            task_name=self.name,
            error=str(exc),
            traceback=str(einfo)
        )
    
    def on_success(self, retval, task_id, args, kwargs):
        """Handle task success"""
        logger.info(
            "Task completed successfully",
            task_id=task_id,
            task_name=self.name
        )
    
    def on_retry(self, exc, task_id, args, kwargs, einfo):
        """Handle task retry"""
        logger.warning(
            "Task retrying",
            task_id=task_id,
            task_name=self.name,
            retry_count=self.request.retries,
            error=str(exc)
        )

# Set the base task class
celery_app.Task = AADCTask

# Health check task
@celery_app.task(bind=True, name='health_check')
def health_check_task(self):
    """Health check task for Celery worker"""
    return {
        'status': 'healthy',
        'worker': self.request.hostname,
        'task_id': self.request.id
    }

# Get Celery app instance
def get_celery_app():
    """Get the configured Celery app instance"""
    return celery_app
