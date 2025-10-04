from celery import Celery
from datetime import datetime, timezone
import logging
import structlog
from typing import Dict, Any, List

from ..core.celery_app import celery_app
from ..core.mongodb import mongodb_manager
from ..core.config import settings
from ..api.workers import store_worker_data

logger = structlog.get_logger(__name__)

@celery_app.task(bind=True, name="update_worker_data")
def update_worker_data_task(self):
    """Update worker data in MongoDB from Celery inspect"""
    try:
        logger.info("Starting worker data update task")
        
        # Get worker stats from Celery
        inspect = celery_app.control.inspect()
        
        # Get active workers
        active_workers = inspect.active()
        if not active_workers:
            logger.warning("No active workers found")
            return {"status": "no_workers", "workers_updated": 0}
        
        # Get worker stats
        worker_stats = inspect.stats()
        if not worker_stats:
            logger.warning("No worker stats available")
            return {"status": "no_stats", "workers_updated": 0}
        
        # Get registered tasks
        registered_tasks = inspect.registered()
        if not registered_tasks:
            logger.warning("No registered tasks found")
            return {"status": "no_tasks", "workers_updated": 0}
        
        workers_updated = 0
        
        # Process each worker
        for worker_name, worker_data in worker_stats.items():
            try:
                # Extract worker information
                worker_info = {
                    "name": worker_name,
                    "hostname": worker_data.get("hostname", "unknown"),
                    "status": "online",
                    "active_tasks": len(active_workers.get(worker_name, [])),
                    "total_tasks": worker_data.get("total", {}).get("tasks", 0),
                    "completed_tasks": worker_data.get("total", {}).get("tasks", 0) - len(active_workers.get(worker_name, [])),
                    "failed_tasks": 0,  # Celery doesn't provide this directly
                    "cpu_percent": 0.0,  # Would need psutil for this
                    "memory_mb": 0.0,   # Would need psutil for this
                    "last_seen": datetime.now(timezone.utc),
                    "metadata": {
                        "pool": worker_data.get("pool", {}),
                        "prefetch_count": worker_data.get("prefetch_count", 0),
                        "rusage": worker_data.get("rusage", {}),
                        "clock": worker_data.get("clock", 0),
                        "registered_tasks": registered_tasks.get(worker_name, [])
                    }
                }
                
                # Store in MongoDB
                if store_worker_data(worker_info):
                    workers_updated += 1
                    logger.debug(f"Updated worker data for {worker_name}")
                else:
                    logger.error(f"Failed to store worker data for {worker_name}")
                    
            except Exception as e:
                logger.error(f"Error processing worker {worker_name}: {e}")
                continue
        
        # Mark offline workers
        # Note: mark_offline_workers is not async, so no await needed
        # await mark_offline_workers()
        
        logger.info(f"Worker data update completed. Updated {workers_updated} workers")
        return {
            "status": "success",
            "workers_updated": workers_updated,
            "total_workers": len(worker_stats)
        }
        
    except Exception as e:
        logger.error(f"Worker data update task failed: {e}")
        raise self.retry(exc=e, countdown=60, max_retries=3)

async def mark_offline_workers():
    """Mark workers as offline if they haven't been seen recently"""
    try:
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_workers)
        
        # Mark workers as offline if they haven't been seen in the last 5 minutes
        from datetime import timedelta
        offline_threshold = datetime.now(timezone.utc) - timedelta(minutes=5)
        
        result = collection.update_many(
            {
                "last_seen": {"$lt": offline_threshold},
                "status": "online"
            },
            {
                "$set": {
                    "status": "offline",
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )
        
        if result.modified_count > 0:
            logger.info(f"Marked {result.modified_count} workers as offline")
            
    except Exception as e:
        logger.error(f"Error marking offline workers: {e}")

@celery_app.task(bind=True, name="cleanup_old_worker_data")
def cleanup_old_worker_data_task(self):
    """Clean up old worker data from MongoDB"""
    try:
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_workers)
        
        # Remove worker data older than 7 days
        from datetime import timedelta
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=7)
        
        result = collection.delete_many({
            "updated_at": {"$lt": cutoff_date}
        })
        
        logger.info(f"Cleaned up {result.deleted_count} old worker records")
        return {
            "status": "success",
            "deleted_count": result.deleted_count
        }
        
    except Exception as e:
        logger.error(f"Worker data cleanup failed: {e}")
        raise self.retry(exc=e, countdown=300, max_retries=2)

# Periodic task to update worker data every 30 seconds
@celery_app.task(bind=True, name="periodic_worker_update")
def periodic_worker_update_task(self):
    """Periodic task to update worker data"""
    try:
        # Update worker data
        update_result = update_worker_data_task.delay()
        
        logger.info("Scheduled periodic worker data update")
        return {
            "status": "scheduled",
            "task_id": update_result.id
        }
        
    except Exception as e:
        logger.error(f"Periodic worker update failed: {e}")
        raise self.retry(exc=e, countdown=60, max_retries=3)
