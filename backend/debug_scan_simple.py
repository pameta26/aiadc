#!/usr/bin/env python3
"""
Simple debug script to test individual scanners and understand what's happening
"""

import sys
import os
import time
from datetime import datetime

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings
from app.core.mongodb import mongodb_manager
from app.scanners import HTTPScanner, ProcessScanner, PortScanner, EnvironmentScanner

def test_individual_scanners():
    """Test each scanner individually to see which ones are causing issues"""
    print("=== TESTING INDIVIDUAL SCANNERS ===")
    
    # Get scanner configs
    from app.config.config_manager import ConfigManager
    config_manager = ConfigManager()
    
    # Get configs for each scanner type
    http_config = config_manager.get_scanner_config('http_log')
    process_config = config_manager.get_scanner_config('process')
    port_config = config_manager.get_scanner_config('port')
    env_config = config_manager.get_scanner_config('environment')
    
    scanners = {
        'http_log': HTTPScanner(http_config),
        'process': ProcessScanner(process_config), 
        'port': PortScanner(port_config),
        'environment': EnvironmentScanner(env_config)
    }
    
    results = {}
    
    for name, scanner in scanners.items():
        print(f"\n--- Testing {name} scanner ---")
        try:
            start_time = time.time()
            # Run the async scan function
            import asyncio
            result = asyncio.run(scanner.scan())
            execution_time = time.time() - start_time
            
            print(f"✓ {name} completed in {execution_time:.2f}s")
            print(f"  Results: {len(result)} items found")
            if result:
                print(f"  Sample: {result[0] if result else 'None'}")
            
            results[name] = {
                'status': 'success',
                'time': execution_time,
                'count': len(result),
                'results': result[:3]  # First 3 items
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            print(f"✗ {name} failed after {execution_time:.2f}s: {e}")
            results[name] = {
                'status': 'error',
                'time': execution_time,
                'error': str(e)
            }
    
    return results

def test_mongodb_connection():
    """Test MongoDB connection"""
    print("\n=== TESTING MONGODB CONNECTION ===")
    try:
        # Test sync connection
        collection = mongodb_manager.get_sync_collection("test_collection")
        print("✓ MongoDB sync connection successful")
        
        # Test async connection
        import asyncio
        async def test_async():
            collection = mongodb_manager.get_collection("test_collection")
            return True
        
        asyncio.run(test_async())
        print("✓ MongoDB async connection successful")
        return True
        
    except Exception as e:
        print(f"✗ MongoDB connection failed: {e}")
        return False

def test_celery_tasks():
    """Test Celery task creation"""
    print("\n=== TESTING CELERY TASKS ===")
    try:
        from app.tasks.single_scanner_task import run_single_scanner_task
        
        # Test creating a simple task
        task = run_single_scanner_task.delay('http')
        print(f"✓ Celery task created: {task.id}")
        
        # Test getting result with short timeout
        try:
            result = task.get(timeout=5)
            print(f"✓ Celery task completed: {len(result)} results")
        except Exception as e:
            print(f"⚠ Celery task timed out or failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"✗ Celery task creation failed: {e}")
        return False

def main():
    """Run all tests"""
    print(f"Starting debug tests at {datetime.now()}")
    print(f"Working directory: {os.getcwd()}")
    print(f"Python path: {sys.path[:3]}...")
    
    # Test MongoDB first
    mongo_ok = test_mongodb_connection()
    
    # Test individual scanners
    scanner_results = test_individual_scanners()
    
    # Test Celery
    celery_ok = test_celery_tasks()
    
    # Summary
    print("\n=== SUMMARY ===")
    print(f"MongoDB: {'✓' if mongo_ok else '✗'}")
    print(f"Celery: {'✓' if celery_ok else '✗'}")
    print("\nScanner Results:")
    for name, result in scanner_results.items():
        status = result['status']
        time_taken = result['time']
        if status == 'success':
            print(f"  {name}: ✓ {time_taken:.2f}s ({result['count']} items)")
        else:
            print(f"  {name}: ✗ {time_taken:.2f}s ({result['error']})")

if __name__ == "__main__":
    main()
