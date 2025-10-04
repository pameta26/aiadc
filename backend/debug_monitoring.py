#!/usr/bin/env python3
"""
Debug script to check monitoring data structure
"""

import asyncio
from app.core.mongodb import mongodb_manager
from app.core.config import settings

async def debug_monitoring_data():
    """Debug the monitoring data structure"""
    try:
        monitoring_collection = mongodb_manager.get_collection(settings.mongodb_collection_monitoring)
        
        # Get all monitoring documents
        docs = list(await monitoring_collection.find().to_list(length=10))
        
        print(f"Found {len(docs)} monitoring documents")
        
        for i, doc in enumerate(docs):
            print(f"\n=== Document {i+1} ===")
            print(f"Keys: {list(doc.keys())}")
            
            # Check for scan_trigger data
            if doc.get("update_type") == "scan_trigger":
                print("  -> SCAN TRIGGER DOCUMENT")
                if "task_details" in doc:
                    print(f"    task_details: {doc['task_details']}")
                if "scan_details" in doc:
                    print(f"    scan_details: {doc['scan_details']}")
                if "summary" in doc:
                    print(f"    summary: {doc['summary']}")
            
            # Check for scan_completion data
            elif doc.get("update_type") == "scan_completion":
                print("  -> SCAN COMPLETION DOCUMENT")
                if "completion_details" in doc:
                    print(f"    completion_details: {doc['completion_details']}")
                if "summary" in doc:
                    print(f"    summary: {doc['summary']}")
            
            # Check for any other relevant data
            else:
                print(f"  -> OTHER DOCUMENT (update_type: {doc.get('update_type')})")
                if "summary" in doc:
                    print(f"    summary: {doc['summary']}")
        
        # Test the dashboard logic
        print("\n=== TESTING DASHBOARD LOGIC ===")
        total_tasks = 0
        total_completed_tasks = 0
        total_failed_tasks = 0
        total_discoveries = 0
        
        for doc in docs:
            if doc.get("update_type") == "scan_trigger":
                if "task_details" in doc:
                    total_tasks += doc["task_details"].get("total_tasks", 0)
                elif "scan_details" in doc:
                    total_tasks += doc["scan_details"].get("total_tasks", 0)
                elif "summary" in doc:
                    total_tasks += doc["summary"].get("total_tasks_queued", 0)
            elif doc.get("update_type") == "scan_completion":
                if "completion_details" in doc:
                    total_completed_tasks += doc["completion_details"].get("completed_tasks", 0)
                    total_failed_tasks += doc["completion_details"].get("failed_tasks", 0)
                    total_discoveries += doc["completion_details"].get("discoveries_found", 0)
                elif "summary" in doc:
                    total_completed_tasks += doc["summary"].get("tasks_completed", 0)
                    total_failed_tasks += doc["summary"].get("tasks_failed", 0)
                    total_discoveries += doc["summary"].get("discoveries_found", 0)
        
        print(f"Calculated totals:")
        print(f"  total_tasks: {total_tasks}")
        print(f"  total_completed_tasks: {total_completed_tasks}")
        print(f"  total_failed_tasks: {total_failed_tasks}")
        print(f"  total_discoveries: {total_discoveries}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_monitoring_data())
