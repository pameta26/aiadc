#!/usr/bin/env python3
"""
Monitoring Tasks for Redis/Celery Worker Data Collection
"""
from celery import shared_task
from datetime import datetime, timezone, timedelta
import logging
import redis
import json
from typing import Dict, List, Any, Optional

from ..core.celery_app import celery_app
from ..core.mongodb import mongodb_manager
from ..core.config import settings

logger = logging.getLogger(__name__)

def get_redis_connection():
    """Get Redis connection"""
    try:
        return redis.from_url(settings.redis_url, decode_responses=True)
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")
        return None

def get_celery_worker_stats():
    """Get comprehensive Celery worker statistics (robust to varying payload types)."""
    def as_int(v):
        try:
            if isinstance(v, bool):
                return int(v)
            if isinstance(v, (int, float)):
                return int(v)
            return int(v)
        except Exception:
            return 0

    try:
        inspect = celery_app.control.inspect()

        stats = inspect.stats() or {}
        active = inspect.active() or {}
        scheduled = inspect.scheduled() or {}
        registered = inspect.registered_tasks() or {}

        total_workers = len(stats)
        active_workers = 0
        total_tasks = 0
        completed_tasks = 0
        failed_tasks = 0
        active_tasks = 0
        scheduled_tasks = 0

        worker_details = {}

        for worker_name, worker_stats in stats.items():
            total_v = as_int(worker_stats.get('total'))
            active_v = as_int(worker_stats.get('active'))
            succ_v = as_int(worker_stats.get('succeeded'))
            fail_v = as_int(worker_stats.get('failed'))

            if total_v > 0 or active_v > 0:
                active_workers += 1

            total_tasks += total_v
            completed_tasks += succ_v
            failed_tasks += fail_v
            active_tasks += active_v

            worker_details[worker_name] = {
                'name': worker_name,
                'hostname': worker_name.split('@')[1] if '@' in worker_name else worker_name,
                'status': 'online' if (total_v > 0 or active_v > 0) else 'offline',
                'total_tasks': total_v,
                'completed_tasks': succ_v,
                'failed_tasks': fail_v,
                'active_tasks': active_v,
                'cpu_percent': worker_stats.get('rusage', {}).get('utime', 0) * 100 if worker_stats.get('rusage') else 0,
                'memory_mb': worker_stats.get('rusage', {}).get('maxrss', 0) / 1024 if worker_stats.get('rusage') else 0,
                'last_seen': datetime.now(timezone.utc),
                'metadata': worker_stats
            }

        for worker_name, tasks in scheduled.items():
            scheduled_tasks += len(tasks or [])

        success_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        error_rate = (failed_tasks / total_tasks * 100) if total_tasks > 0 else 0

        return {
            'total_workers': total_workers,
            'active_workers': active_workers,
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'failed_tasks': failed_tasks,
            'active_tasks': active_tasks,
            'scheduled_tasks': scheduled_tasks,
            'success_rate': round(success_rate, 2),
            'error_rate': round(error_rate, 2),
            'worker_details': worker_details,
            'registered_tasks': list(registered.keys()) if registered else [],
            'timestamp': datetime.now(timezone.utc)
        }

    except Exception as e:
        logger.error(f"Failed to get Celery worker stats: {e}")
        return {}

def get_redis_monitoring_data():
    """Get Redis monitoring data"""
    try:
        redis_conn = get_redis_connection()
        if not redis_conn:
            return {}
        
        # Get Redis info
        info = redis_conn.info()
        
        # Get Celery-specific keys
        celery_keys = redis_conn.keys('celery*')
        task_keys = redis_conn.keys('celery-task-meta-*')
        
        # Count different types of keys
        active_keys = redis_conn.keys('celery-task-meta-*')
        scheduled_keys = redis_conn.keys('celery-task-schedule-*')
        revoked_keys = redis_conn.keys('celery-task-revoked-*')
        
        return {
            'redis_info': {
                'used_memory': info.get('used_memory', 0),
                'used_memory_human': info.get('used_memory_human', '0B'),
                'connected_clients': info.get('connected_clients', 0),
                'total_commands_processed': info.get('total_commands_processed', 0),
                'keyspace_hits': info.get('keyspace_hits', 0),
                'keyspace_misses': info.get('keyspace_misses', 0),
                'uptime_in_seconds': info.get('uptime_in_seconds', 0)
            },
            'celery_keys': {
                'total_keys': len(celery_keys),
                'task_meta_keys': len(task_keys),
                'active_tasks': len(active_keys),
                'scheduled_tasks': len(scheduled_keys),
                'revoked_tasks': len(revoked_keys)
            },
            'timestamp': datetime.now(timezone.utc)
        }
        
    except Exception as e:
        logger.error(f"Failed to get Redis monitoring data: {e}")
        return {}

def get_system_metrics():
    """Get system-level metrics"""
    try:
        import psutil
        
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        
        # Memory usage
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_available = memory.available
        memory_total = memory.total
        
        # Disk usage
        disk = psutil.disk_usage('/')
        disk_percent = disk.percent
        disk_free = disk.free
        disk_total = disk.total
        
        return {
            'cpu': {
                'percent': cpu_percent,
                'count': cpu_count
            },
            'memory': {
                'percent': memory_percent,
                'available_bytes': memory_available,
                'total_bytes': memory_total,
                'available_gb': round(memory_available / (1024**3), 2),
                'total_gb': round(memory_total / (1024**3), 2)
            },
            'disk': {
                'percent': disk_percent,
                'free_bytes': disk_free,
                'total_bytes': disk_total,
                'free_gb': round(disk_free / (1024**3), 2),
                'total_gb': round(disk_total / (1024**3), 2)
            },
            'timestamp': datetime.now(timezone.utc)
        }
        
    except ImportError:
        logger.warning("psutil not available, skipping system metrics")
        return {}
    except Exception as e:
        logger.error(f"Failed to get system metrics: {e}")
        return {}

@shared_task(bind=True, name="collect_monitoring_data")
def collect_monitoring_data(self):
    """
    Collect comprehensive monitoring data from Redis/Celery and store in MongoDB
    """
    logger.info("Starting monitoring data collection task")
    
    try:
        # Collect all monitoring data
        celery_stats = get_celery_worker_stats()
        redis_data = get_redis_monitoring_data()
        system_metrics = get_system_metrics()
        
        # Create comprehensive monitoring document
        monitoring_doc = {
            'collection_timestamp': datetime.now(timezone.utc),
            'data_source': 'redis_celery_system',
            'celery_workers': celery_stats,
            'redis_data': redis_data,
            'system_metrics': system_metrics,
            'summary': {
                'total_workers': celery_stats.get('total_workers', 0),
                'active_workers': celery_stats.get('active_workers', 0),
                'total_tasks': celery_stats.get('total_tasks', 0),
                'success_rate': celery_stats.get('success_rate', 0),
                'error_rate': celery_stats.get('error_rate', 0),
                'redis_memory_usage': redis_data.get('redis_info', {}).get('used_memory_human', '0B'),
                'system_cpu_percent': system_metrics.get('cpu', {}).get('percent', 0),
                'system_memory_percent': system_metrics.get('memory', {}).get('percent', 0)
            },
            'metadata': {
                'task_id': self.request.id,
                'collection_method': 'celery_task',
                'version': '1.0.0'
            }
        }
        
        # Store in MongoDB
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        
        # Insert new monitoring record
        result = collection.insert_one(monitoring_doc)
        
        # Clean up old records (keep last 1000 records)
        collection.delete_many({
            'collection_timestamp': {
                '$lt': datetime.now(timezone.utc) - timedelta(days=7)
            }
        })
        
        # Also update workers collection with latest data
        if celery_stats.get('worker_details'):
            workers_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_workers)
            
            for worker_name, worker_data in celery_stats['worker_details'].items():
                workers_collection.update_one(
                    {'name': worker_name},
                    {'$set': worker_data},
                    upsert=True
                )
        
        logger.info(f"Successfully collected and stored monitoring data. Document ID: {result.inserted_id}")
        
        return {
            'status': 'success',
            'document_id': str(result.inserted_id),
            'workers_count': celery_stats.get('total_workers', 0),
            'tasks_count': celery_stats.get('total_tasks', 0),
            'success_rate': celery_stats.get('success_rate', 0),
            'error_rate': celery_stats.get('error_rate', 0)
        }
        
    except Exception as e:
        logger.error(f"Failed to collect monitoring data: {e}", exc_info=True)
        return {
            'status': 'error',
            'error': str(e)
        }

@shared_task(bind=True, name="update_task_monitoring")
def update_task_monitoring(self, session_id: str, total_tasks: int, parallel_tasks: int, 
                          queued_tasks: int, task_ids: list, scanner_types: list):
    """
    Update monitoring collections with task details when tasks are created and queued
    """
    try:
        logger.info(f"Updating task monitoring for session {session_id}")
        
        # Get current worker stats
        celery_stats = get_celery_worker_stats()
        
        # Create task monitoring document
        task_monitoring_doc = {
            'session_id': session_id,
            'timestamp': datetime.now(timezone.utc),
            'task_details': {
                'total_tasks': total_tasks,
                'parallel_tasks': parallel_tasks,
                'queued_tasks': queued_tasks,
                'task_ids': task_ids,
                'scanner_types': scanner_types,
                'status': 'queued'
            },
            'worker_stats': celery_stats,
            'summary': {
                'total_workers': celery_stats.get('total_workers', 0),
                'active_workers': celery_stats.get('active_workers', 0),
                'total_tasks_queued': total_tasks,
                'parallel_tasks_running': parallel_tasks,
                'queued_tasks_waiting': queued_tasks
            },
            'metadata': {
                'task_id': self.request.id,
                'update_type': 'task_creation',
                'version': '1.0.0'
            }
        }
        
        # Store in monitoring collection
        monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        result = monitoring_collection.insert_one(task_monitoring_doc)
        
        # Update workers collection with current stats
        if celery_stats.get('worker_details'):
            workers_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_workers)
            
            for worker_name, worker_data in celery_stats['worker_details'].items():
                workers_collection.update_one(
                    {'name': worker_name},
                    {'$set': {
                        **worker_data,
                        'last_updated': datetime.now(timezone.utc),
                        'current_session_id': session_id,
                        'tasks_handled': worker_data.get('tasks_handled', 0) + 1
                    }},
                    upsert=True
                )
        
        logger.info(f"Successfully updated task monitoring. Document ID: {result.inserted_id}")
        
        return {
            'status': 'success',
            'document_id': str(result.inserted_id),
            'session_id': session_id,
            'total_tasks': total_tasks,
            'parallel_tasks': parallel_tasks,
            'queued_tasks': queued_tasks
        }
        
    except Exception as e:
        logger.error(f"Failed to update task monitoring: {e}", exc_info=True)
        return {
            'status': 'error',
            'error': str(e)
        }

@shared_task(bind=True, name="update_task_completion")
def update_task_completion(self, session_id: str, completed_tasks: int, failed_tasks: int,
                          agents_found: int, models_found: int, queued_tasks: int):
    """
    Update monitoring collections when tasks complete
    """
    try:
        logger.info(f"Updating task completion monitoring for session {session_id}")
        
        # Get current worker stats
        celery_stats = get_celery_worker_stats()
        
        # Create task completion monitoring document
        completion_doc = {
            'session_id': session_id,
            'timestamp': datetime.now(timezone.utc),
            'completion_details': {
                'completed_tasks': completed_tasks,
                'failed_tasks': failed_tasks,
                'total_processed': completed_tasks + failed_tasks,
                'queued_tasks': queued_tasks,
                'agents_found': agents_found,
                'models_found': models_found,
                'status': 'completed'
            },
            'worker_stats': celery_stats,
            'summary': {
                'total_workers': celery_stats.get('total_workers', 0),
                'active_workers': celery_stats.get('active_workers', 0),
                'tasks_completed': completed_tasks,
                'tasks_failed': failed_tasks,
                'success_rate': (completed_tasks / (completed_tasks + failed_tasks)) * 100 if (completed_tasks + failed_tasks) > 0 else 0,
                'discoveries_found': agents_found + models_found
            },
            'metadata': {
                'task_id': self.request.id,
                'update_type': 'task_completion',
                'version': '1.0.0'
            }
        }
        
        # Store in monitoring collection
        monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        result = monitoring_collection.insert_one(completion_doc)
        
        # Update workers collection with completion stats
        if celery_stats.get('worker_details'):
            workers_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_workers)
            
            for worker_name, worker_data in celery_stats['worker_details'].items():
                workers_collection.update_one(
                    {'name': worker_name},
                    {'$set': {
                        **worker_data,
                        'last_updated': datetime.now(timezone.utc),
                        'last_session_id': session_id,
                        'tasks_completed': worker_data.get('tasks_completed', 0) + completed_tasks,
                        'tasks_failed': worker_data.get('tasks_failed', 0) + failed_tasks
                    }},
                    upsert=True
                )
        
        logger.info(f"Successfully updated task completion monitoring. Document ID: {result.inserted_id}")
        
        return {
            'status': 'success',
            'document_id': str(result.inserted_id),
            'session_id': session_id,
            'completed_tasks': completed_tasks,
            'failed_tasks': failed_tasks,
            'discoveries_found': agents_found + models_found
        }
        
    except Exception as e:
        logger.error(f"Failed to update task completion monitoring: {e}", exc_info=True)
        return {
            'status': 'error',
            'error': str(e)
        }

@shared_task(bind=True, name="get_latest_monitoring_data")
def get_latest_monitoring_data(self):
    """
    Get the latest monitoring data from MongoDB
    """
    try:
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        
        # Get the most recent monitoring data
        latest_doc = collection.find_one(
            {},
            sort=[('collection_timestamp', -1)]
        )
        
        if not latest_doc:
            return {
                'status': 'no_data',
                'message': 'No monitoring data found'
            }
        
        # Convert ObjectId to string
        latest_doc['_id'] = str(latest_doc['_id'])
        
        return {
            'status': 'success',
            'data': latest_doc
        }
        
    except Exception as e:
        logger.error(f"Failed to get latest monitoring data: {e}")
        return {
            'status': 'error',
            'error': str(e)
        }
