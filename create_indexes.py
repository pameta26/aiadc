#!/usr/bin/env python3
"""
MongoDB Index Creation Script
Creates optimized indexes for better query performance
"""
import pymongo
from pymongo import MongoClient, ASCENDING, DESCENDING
from datetime import datetime, timezone

def create_optimized_indexes():
    """Create optimized indexes for all collections"""
    
    # Connect to MongoDB Atlas
    client = MongoClient('mongodb+srv://aadc_db_user:iR5jQciB0lF3mXkQ@aadc.jkxj8lt.mongodb.net/')
    db = client['ai_agent_discovery']
    
    print("=== CREATING MONGODB INDEXES ===")
    print(f"Database: {db.name}")
    print(f"Creation Time: {datetime.now(timezone.utc).isoformat()}")
    
    # Define indexes for each collection
    indexes_to_create = {
        'workers': [
            # Basic indexes
            {"key": [("hostname", ASCENDING)], "name": "hostname_1", "unique": True},
            {"key": [("status", ASCENDING), ("last_seen", DESCENDING)], "name": "status_last_seen"},
            {"key": [("last_seen", DESCENDING)], "name": "last_seen_desc"},
            {"key": [("created_at", DESCENDING)], "name": "created_at_desc"},
            {"key": [("name", ASCENDING), ("hostname", ASCENDING)], "name": "name_hostname", "unique": True},
            # Additional performance indexes
            {"key": [("status", ASCENDING)], "name": "status_1"},
            {"key": [("active_tasks", DESCENDING)], "name": "active_tasks_desc"},
            {"key": [("total_tasks", DESCENDING)], "name": "total_tasks_desc"},
        ],
        
        'discovery_sessions': [
            # Additional indexes for better performance
            {"key": [("status", ASCENDING), ("created_at", DESCENDING)], "name": "status_created_at"},
            {"key": [("created_at", DESCENDING)], "name": "created_at_desc"},
            {"key": [("session_id", ASCENDING)], "name": "session_id_1", "unique": True, "sparse": True},
        ],
        
        'agents': [
            # Additional compound indexes for better performance
            {"key": [("status", ASCENDING), ("last_seen", DESCENDING)], "name": "status_last_seen_compound"},
            {"key": [("type", ASCENDING), ("last_seen", DESCENDING)], "name": "type_last_seen_compound"},
            {"key": [("framework", ASCENDING), ("last_seen", DESCENDING)], "name": "framework_last_seen_compound"},
            {"key": [("provider", ASCENDING), ("last_seen", DESCENDING)], "name": "provider_last_seen_compound"},
        ],
        
        'models': [
            # Additional compound indexes for better performance
            {"key": [("status", ASCENDING), ("last_seen", DESCENDING)], "name": "status_last_seen_compound"},
            {"key": [("provider", ASCENDING), ("last_seen", DESCENDING)], "name": "provider_last_seen_compound"},
            {"key": [("type", ASCENDING), ("last_seen", DESCENDING)], "name": "type_last_seen_compound"},
        ]
    }
    
    results = {}
    
    for collection_name, indexes in indexes_to_create.items():
        print(f"\n{'='*50}")
        print(f"PROCESSING: {collection_name.upper()}")
        print(f"{'='*50}")
        
        collection = db[collection_name]
        results[collection_name] = []
        
        for index_spec in indexes:
            try:
                # Check if index already exists
                existing_indexes = [idx['name'] for idx in collection.list_indexes()]
                
                if index_spec['name'] in existing_indexes:
                    print(f"  ✓ Index '{index_spec['name']}' already exists")
                    results[collection_name].append({
                        'name': index_spec['name'],
                        'status': 'exists',
                        'message': 'Index already exists'
                    })
                else:
                    # Create the index
                    collection.create_index(
                        index_spec['key'],
                        name=index_spec['name'],
                        unique=index_spec.get('unique', False),
                        sparse=index_spec.get('sparse', False),
                        background=True  # Create in background to avoid blocking
                    )
                    print(f"  ✓ Created index '{index_spec['name']}': {index_spec['key']}")
                    results[collection_name].append({
                        'name': index_spec['name'],
                        'status': 'created',
                        'message': 'Index created successfully'
                    })
                    
            except Exception as e:
                print(f"  ✗ Failed to create index '{index_spec['name']}': {e}")
                results[collection_name].append({
                    'name': index_spec['name'],
                    'status': 'error',
                    'message': str(e)
                })
    
    # Summary
    print(f"\n{'='*50}")
    print("INDEX CREATION SUMMARY")
    print(f"{'='*50}")
    
    for collection_name, result_list in results.items():
        created = len([r for r in result_list if r['status'] == 'created'])
        exists = len([r for r in result_list if r['status'] == 'exists'])
        errors = len([r for r in result_list if r['status'] == 'error'])
        
        print(f"\n{collection_name.upper()}:")
        print(f"  Created: {created}")
        print(f"  Already exists: {exists}")
        print(f"  Errors: {errors}")
        
        if errors > 0:
            print("  Error details:")
            for result in result_list:
                if result['status'] == 'error':
                    print(f"    - {result['name']}: {result['message']}")
    
    print(f"\n{'='*50}")
    print("PERFORMANCE TESTING")
    print(f"{'='*50}")
    
    # Test query performance
    test_queries = {
        'workers': [
            {"query": {"status": "online"}, "sort": [("last_seen", DESCENDING)]},
            {"query": {}, "sort": [("last_seen", DESCENDING)]},
            {"query": {"hostname": "test"}, "sort": []},
        ],
        'discovery_sessions': [
            {"query": {}, "sort": [("created_at", DESCENDING)]},
            {"query": {"status": "completed"}, "sort": [("created_at", DESCENDING)]},
        ],
        'agents': [
            {"query": {}, "sort": [("last_seen", DESCENDING)]},
            {"query": {"status": "active"}, "sort": [("last_seen", DESCENDING)]},
        ]
    }
    
    for collection_name, queries in test_queries.items():
        collection = db[collection_name]
        doc_count = collection.count_documents({})
        
        if doc_count > 0:
            print(f"\n{collection_name.upper()} Query Performance:")
            for i, query_spec in enumerate(queries):
                try:
                    explain = collection.find(query_spec['query']).sort(query_spec['sort']).limit(10).explain()
                    execution_time = explain['executionStats']['executionTimeMillis']
                    index_used = explain['executionStats'].get('totalKeysExamined', 0) > 0
                    
                    print(f"  Query {i+1}: {execution_time}ms {'(indexed)' if index_used else '(no index)'}")
                except Exception as e:
                    print(f"  Query {i+1}: Error - {e}")
        else:
            print(f"\n{collection_name.upper()}: No documents to test")

if __name__ == "__main__":
    create_optimized_indexes()
