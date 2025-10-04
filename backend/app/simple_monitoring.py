#!/usr/bin/env python3
"""
Simple monitoring script that directly updates MongoDB with task details
"""

import asyncio
import sys
import os
import time
from datetime import datetime, timezone

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.mongodb import mongodb_manager
from app.core.config import settings
from app.core.celery_app import celery_app

async def update_monitoring_with_scan_details(session_id: str, total_tasks: int, parallel_tasks: int, queued_tasks: int):
    """Update monitoring collection with scan task details"""
    try:
        print(f"Updating monitoring for session {session_id}...")
        
        # Connect to MongoDB
        await mongodb_manager.connect()
        
        # Get current Celery stats
        inspect = celery_app.control.inspect()
        worker_stats = inspect.stats()
        active_workers = inspect.active()
        
        # Calculate metrics
        total_workers = len(worker_stats) if worker_stats else 0
        active_worker_count = len(active_workers) if active_workers else 0
        
        # Count active tasks
        total_active_tasks = 0
        if active_workers:
            for worker, tasks in active_workers.items():
                total_active_tasks += len(tasks)
        
        # Create monitoring document
        monitoring_doc = {
            'session_id': session_id,
            'timestamp': datetime.now(timezone.utc),
            'data_source': 'scan_trigger',
            'scan_details': {
                'total_tasks': total_tasks,
                'parallel_tasks': parallel_tasks,
                'queued_tasks': queued_tasks,
                'status': 'queued'
            },
            'worker_stats': {
                'total_workers': total_workers,
                'active_workers': active_worker_count,
                'active_tasks': total_active_tasks,
                'worker_details': worker_stats or {}
            },
            'summary': {
                'total_workers': total_workers,
                'active_workers': active_worker_count,
                'total_tasks_queued': total_tasks,
                'parallel_tasks_running': parallel_tasks,
                'queued_tasks_waiting': queued_tasks,
                'active_tasks': total_active_tasks
            },
            'metadata': {
                'update_type': 'scan_trigger',
                'version': '1.0.0'
            }
        }
        
        # Store in monitoring collection
        monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        result = monitoring_collection.insert_one(monitoring_doc)
        
        print(f"✓ Stored monitoring data. Document ID: {result.inserted_id}")
        print(f"  Session ID: {session_id}")
        print(f"  Total Tasks: {total_tasks}")
        print(f"  Parallel Tasks: {parallel_tasks}")
        print(f"  Queued Tasks: {queued_tasks}")
        print(f"  Total Workers: {total_workers}")
        print(f"  Active Workers: {active_worker_count}")
        print(f"  Active Tasks: {total_active_tasks}")
        
        return result.inserted_id
        
    except Exception as e:
        print(f"Error updating monitoring: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await mongodb_manager.disconnect()

async def update_monitoring_with_completion(session_id: str, completed_tasks: int, failed_tasks: int, discoveries_found: int):
    """Update monitoring collection with task completion details"""
    try:
        print(f"Updating completion monitoring for session {session_id}...")
        
        # Connect to MongoDB
        await mongodb_manager.connect()
        
        # Get current Celery stats
        inspect = celery_app.control.inspect()
        worker_stats = inspect.stats()
        active_workers = inspect.active()
        
        # Calculate metrics
        total_workers = len(worker_stats) if worker_stats else 0
        active_worker_count = len(active_workers) if active_workers else 0
        
        # Create completion monitoring document
        completion_doc = {
            'session_id': session_id,
            'timestamp': datetime.now(timezone.utc),
            'data_source': 'scan_completion',
            'completion_details': {
                'completed_tasks': completed_tasks,
                'failed_tasks': failed_tasks,
                'total_processed': completed_tasks + failed_tasks,
                'discoveries_found': discoveries_found,
                'status': 'completed'
            },
            'worker_stats': {
                'total_workers': total_workers,
                'active_workers': active_worker_count,
                'worker_details': worker_stats or {}
            },
            'summary': {
                'total_workers': total_workers,
                'active_workers': active_worker_count,
                'tasks_completed': completed_tasks,
                'tasks_failed': failed_tasks,
                'success_rate': (completed_tasks / (completed_tasks + failed_tasks)) * 100 if (completed_tasks + failed_tasks) > 0 else 0,
                'discoveries_found': discoveries_found
            },
            'metadata': {
                'update_type': 'scan_completion',
                'version': '1.0.0'
            }
        }
        
        # Store in monitoring collection
        monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        result = monitoring_collection.insert_one(completion_doc)
        
        print(f"✓ Stored completion monitoring. Document ID: {result.inserted_id}")
        print(f"  Session ID: {session_id}")
        print(f"  Completed Tasks: {completed_tasks}")
        print(f"  Failed Tasks: {failed_tasks}")
        print(f"  Discoveries Found: {discoveries_found}")
        print(f"  Success Rate: {completion_doc['summary']['success_rate']:.2f}%")
        
        return result.inserted_id
        
    except Exception as e:
        print(f"Error updating completion monitoring: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await mongodb_manager.disconnect()

async def check_monitoring_data():
    """Check what monitoring data is stored"""
    try:
        await mongodb_manager.connect()
        monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        latest_docs = list(monitoring_collection.find().sort('timestamp', -1).limit(5))
        
        print(f"\nFound {len(latest_docs)} monitoring documents:")
        for i, doc in enumerate(latest_docs):
            print(f"\nDocument {i+1}:")
            print(f"  Session ID: {doc.get('session_id', 'N/A')}")
            print(f"  Timestamp: {doc.get('timestamp')}")
            print(f"  Data Source: {doc.get('data_source', 'N/A')}")
            print(f"  Update Type: {doc.get('metadata', {}).get('update_type', 'N/A')}")
            
            if 'scan_details' in doc:
                scan_details = doc['scan_details']
                print(f"  Total Tasks: {scan_details.get('total_tasks', 0)}")
                print(f"  Parallel Tasks: {scan_details.get('parallel_tasks', 0)}")
                print(f"  Queued Tasks: {scan_details.get('queued_tasks', 0)}")
            
            if 'completion_details' in doc:
                completion_details = doc['completion_details']
                print(f"  Completed Tasks: {completion_details.get('completed_tasks', 0)}")
                print(f"  Failed Tasks: {completion_details.get('failed_tasks', 0)}")
                print(f"  Discoveries Found: {completion_details.get('discoveries_found', 0)}")
            
            if 'summary' in doc:
                summary = doc['summary']
                print(f"  Total Workers: {summary.get('total_workers', 0)}")
                print(f"  Active Workers: {summary.get('active_workers', 0)}")
                if 'success_rate' in summary:
                    print(f"  Success Rate: {summary.get('success_rate', 0):.2f}%")
        
        await mongodb_manager.disconnect()
        
    except Exception as e:
        print(f"Error checking monitoring data: {e}")

async def main():
    """Test the simple monitoring approach"""
    print("Testing simple monitoring approach...")
    
    # Test scan trigger monitoring
    session_id = "test-session-simple"
    await update_monitoring_with_scan_details(session_id, 10, 5, 5)
    
    # Wait a bit
    print("\nWaiting 2 seconds...")
    time.sleep(2)
    
    # Test completion monitoring
    await update_monitoring_with_completion(session_id, 8, 2, 15)
    
    # Check stored data
    await check_monitoring_data()

# Synchronous versions for use in main.py
def update_monitoring_with_scan_details_sync(session_id: str, total_tasks: int, parallel_tasks: int, queued_tasks: int):
    """Synchronous version of update_monitoring_with_scan_details"""
    try:
        print(f"Updating monitoring for session {session_id}...")
        
        # Get current time
        current_time = datetime.now(timezone.utc)
        
        # Get worker stats
        try:
            inspect = celery_app.control.inspect()
            active_workers = len(inspect.active() or {})
            total_workers = len(inspect.stats() or {})
        except Exception as e:
            print(f"Warning: Could not get worker stats: {e}")
            active_workers = 0
            total_workers = 0
        
        # Create monitoring document
        monitoring_doc = {
            "session_id": session_id,
            "data_source": "scan_trigger",
            "timestamp": current_time,
            "task_details": {
                "total_tasks": total_tasks,
                "parallel_tasks": parallel_tasks,
                "queued_tasks": queued_tasks,
                "completed_tasks": 0,
                "failed_tasks": 0
            },
            "worker_details": {
                "total_workers": total_workers,
                "active_workers": active_workers,
                "active_tasks": 0
            },
            "scan_details": {
                "session_id": session_id,
                "triggered_at": current_time,
                "status": "triggered"
            }
        }
        
        # Store in monitoring collection
        monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        result = monitoring_collection.insert_one(monitoring_doc)
        
        print(f"✓ Stored monitoring data. Document ID: {result.inserted_id}")
        print(f"  Session ID: {session_id}")
        print(f"  Total Tasks: {total_tasks}")
        print(f"  Parallel Tasks: {parallel_tasks}")
        print(f"  Queued Tasks: {queued_tasks}")
        print(f"  Total Workers: {total_workers}")
        print(f"  Active Workers: {active_workers}")
        print(f"  Active Tasks: 0")
        
    except Exception as e:
        print(f"Error updating monitoring: {e}")

def update_monitoring_with_completion_sync(session_id: str, completed_tasks: int, failed_tasks: int, discoveries_found: int):
    """Synchronous version of update_monitoring_with_completion"""
    try:
        print(f"Updating completion monitoring for session {session_id}...")
        
        # Get current time
        current_time = datetime.now(timezone.utc)
        
        # Create completion document
        completion_doc = {
            "session_id": session_id,
            "data_source": "scan_completion",
            "timestamp": current_time,
            "completion_details": {
                "completed_tasks": completed_tasks,
                "failed_tasks": failed_tasks,
                "discoveries_found": discoveries_found,
                "completion_time": current_time
            },
            "summary": {
                "total_tasks": completed_tasks + failed_tasks,
                "success_rate": (completed_tasks / (completed_tasks + failed_tasks) * 100) if (completed_tasks + failed_tasks) > 0 else 0,
                "discoveries_found": discoveries_found
            }
        }
        
        # Store in monitoring collection
        monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        result = monitoring_collection.insert_one(completion_doc)
        
        print(f"✓ Stored completion monitoring. Document ID: {result.inserted_id}")
        print(f"  Session ID: {session_id}")
        print(f"  Completed Tasks: {completed_tasks}")
        print(f"  Failed Tasks: {failed_tasks}")
        print(f"  Discoveries Found: {discoveries_found}")
        print(f"  Success Rate: {completion_doc['summary']['success_rate']:.1f}%")
        
    except Exception as e:
        print(f"Error updating completion monitoring: {e}")

if __name__ == "__main__":
    asyncio.run(main())
