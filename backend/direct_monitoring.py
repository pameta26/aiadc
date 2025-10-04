#!/usr/bin/env python3
"""
Direct monitoring script that pulls data from Celery/Redis and stores in MongoDB
"""

import asyncio
import sys
import os
from datetime import datetime, timezone

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.mongodb import mongodb_manager
from app.core.config import settings
from app.core.celery_app import celery_app

async def get_celery_monitoring_data():
    """Get monitoring data directly from Celery/Redis"""
    try:
        # Get Celery inspect instance
        inspect = celery_app.control.inspect()
        
        # Get worker stats
        worker_stats = inspect.stats()
        active_workers = inspect.active()
        registered_tasks = inspect.registered()
        
        # Calculate metrics
        total_workers = len(worker_stats) if worker_stats else 0
        active_worker_count = len(active_workers) if active_workers else 0
        
        # Count tasks
        total_active_tasks = 0
        if active_workers:
            for worker, tasks in active_workers.items():
                total_active_tasks += len(tasks)
        
        # Get task statistics from Redis
        from celery.result import AsyncResult
        from celery import current_app
        
        # Get task counts from Redis
        redis_client = current_app.backend.client
        task_keys = redis_client.keys('celery-task-meta-*')
        total_tasks_in_redis = len(task_keys)
        
        # Count successful and failed tasks
        successful_tasks = 0
        failed_tasks = 0
        
        for key in task_keys:
            try:
                task_data = redis_client.get(key)
                if task_data:
                    import json
                    task_info = json.loads(task_data)
                    if task_info.get('status') == 'SUCCESS':
                        successful_tasks += 1
                    elif task_info.get('status') == 'FAILURE':
                        failed_tasks += 1
            except Exception as e:
                print(f"Error processing task {key}: {e}")
                continue
        
        return {
            'total_workers': total_workers,
            'active_workers': active_worker_count,
            'total_tasks': total_tasks_in_redis,
            'active_tasks': total_active_tasks,
            'successful_tasks': successful_tasks,
            'failed_tasks': failed_tasks,
            'success_rate': (successful_tasks / (successful_tasks + failed_tasks)) * 100 if (successful_tasks + failed_tasks) > 0 else 0,
            'worker_details': worker_stats or {},
            'active_task_details': active_workers or {},
            'registered_tasks': registered_tasks or {}
        }
        
    except Exception as e:
        print(f"Error getting Celery monitoring data: {e}")
        return {
            'total_workers': 0,
            'active_workers': 0,
            'total_tasks': 0,
            'active_tasks': 0,
            'successful_tasks': 0,
            'failed_tasks': 0,
            'success_rate': 0,
            'worker_details': {},
            'active_task_details': {},
            'registered_tasks': {}
        }

async def store_monitoring_data(session_id: str = None):
    """Store monitoring data in MongoDB"""
    try:
        print("Connecting to MongoDB...")
        await mongodb_manager.connect()
        print("✓ Connected to MongoDB")
        
        # Get monitoring data
        print("Getting Celery monitoring data...")
        celery_data = await get_celery_monitoring_data()
        
        # Create monitoring document
        monitoring_doc = {
            'session_id': session_id or f"monitoring-{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'timestamp': datetime.now(timezone.utc),
            'data_source': 'celery_redis_direct',
            'celery_stats': celery_data,
            'summary': {
                'total_workers': celery_data['total_workers'],
                'active_workers': celery_data['active_workers'],
                'total_tasks': celery_data['total_tasks'],
                'active_tasks': celery_data['active_tasks'],
                'successful_tasks': celery_data['successful_tasks'],
                'failed_tasks': celery_data['failed_tasks'],
                'success_rate': celery_data['success_rate']
            },
            'metadata': {
                'collection_method': 'direct_celery_inspect',
                'version': '1.0.0'
            }
        }
        
        # Store in monitoring collection
        monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        result = monitoring_collection.insert_one(monitoring_doc)
        
        print(f"✓ Stored monitoring data. Document ID: {result.inserted_id}")
        print(f"  Total Workers: {celery_data['total_workers']}")
        print(f"  Active Workers: {celery_data['active_workers']}")
        print(f"  Total Tasks: {celery_data['total_tasks']}")
        print(f"  Active Tasks: {celery_data['active_tasks']}")
        print(f"  Successful Tasks: {celery_data['successful_tasks']}")
        print(f"  Failed Tasks: {celery_data['failed_tasks']}")
        print(f"  Success Rate: {celery_data['success_rate']:.2f}%")
        
        # Also update workers collection
        if celery_data['worker_details']:
            workers_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_workers)
            
            for worker_name, worker_data in celery_data['worker_details'].items():
                worker_doc = {
                    'name': worker_name,
                    'hostname': worker_data.get('hostname', 'unknown'),
                    'status': 'online',
                    'active_tasks': len(celery_data['active_task_details'].get(worker_name, [])),
                    'total_tasks': worker_data.get('total', {}).get('tasks', 0),
                    'last_seen': datetime.now(timezone.utc),
                    'metadata': {
                        'pool': worker_data.get('pool', {}),
                        'prefetch_count': worker_data.get('prefetch_count', 0),
                        'rusage': worker_data.get('rusage', {}),
                        'clock': worker_data.get('clock', 0)
                    }
                }
                
                workers_collection.update_one(
                    {'name': worker_name},
                    {'$set': worker_doc},
                    upsert=True
                )
            
            print(f"✓ Updated {len(celery_data['worker_details'])} workers")
        
        return monitoring_doc
        
    except Exception as e:
        print(f"Error storing monitoring data: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await mongodb_manager.disconnect()
        print("Disconnected from MongoDB")

async def main():
    """Main function"""
    print("Starting direct monitoring data collection...")
    
    # Test with a specific session ID
    session_id = "test-session-direct-monitoring"
    await store_monitoring_data(session_id)
    
    print("\nChecking stored monitoring data...")
    await mongodb_manager.connect()
    monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
    latest_docs = list(monitoring_collection.find().sort('timestamp', -1).limit(3))
    
    print(f"\nFound {len(latest_docs)} monitoring documents:")
    for i, doc in enumerate(latest_docs):
        print(f"\nDocument {i+1}:")
        print(f"  Session ID: {doc.get('session_id', 'N/A')}")
        print(f"  Timestamp: {doc.get('timestamp')}")
        print(f"  Data Source: {doc.get('data_source', 'N/A')}")
        if 'summary' in doc:
            summary = doc['summary']
            print(f"  Total Workers: {summary.get('total_workers', 0)}")
            print(f"  Active Workers: {summary.get('active_workers', 0)}")
            print(f"  Total Tasks: {summary.get('total_tasks', 0)}")
            print(f"  Successful Tasks: {summary.get('successful_tasks', 0)}")
            print(f"  Failed Tasks: {summary.get('failed_tasks', 0)}")
            print(f"  Success Rate: {summary.get('success_rate', 0):.2f}%")
    
    await mongodb_manager.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
