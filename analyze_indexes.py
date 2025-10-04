#!/usr/bin/env python3
"""
MongoDB Index Analysis and Optimization Script
"""
import pymongo
from pymongo import MongoClient
import json
from datetime import datetime, timezone

def analyze_mongodb_indexes():
    """Analyze current MongoDB indexes and query performance"""
    
    # Connect to MongoDB Atlas
    client = MongoClient('mongodb+srv://aadc_db_user:iR5jQciB0lF3mXkQ@aadc.jkxj8lt.mongodb.net/')
    db = client['ai_agent_discovery']
    
    print("=== MONGODB INDEX ANALYSIS ===")
    print(f"Database: {db.name}")
    print(f"Analysis Time: {datetime.now(timezone.utc).isoformat()}")
    
    collections = ['agents', 'models', 'workers', 'discovery_sessions', 'system_config']
    
    for collection_name in collections:
        collection = db[collection_name]
        print(f"\n{'='*50}")
        print(f"COLLECTION: {collection_name.upper()}")
        print(f"{'='*50}")
        
        # Get document count
        doc_count = collection.count_documents({})
        print(f"Document Count: {doc_count}")
        
        # Get current indexes
        indexes = list(collection.list_indexes())
        print(f"\nCurrent Indexes ({len(indexes)}):")
        for idx in indexes:
            print(f"  - {idx['name']}: {idx['key']}")
            if 'unique' in idx:
                print(f"    Unique: {idx['unique']}")
            if 'sparse' in idx:
                print(f"    Sparse: {idx['sparse']}")
        
        # Analyze query patterns based on API usage
        print(f"\nQuery Pattern Analysis:")
        
        if collection_name == 'agents':
            print("  Common queries:")
            print("    - Find by _id (ObjectId)")
            print("    - Find by agent_id")
            print("    - Sort by last_seen desc")
            print("    - Filter by status")
            print("    - Filter by type")
            
            # Test query performance
            print("\n  Testing query performance:")
            try:
                # Test _id query
                result = collection.find({}).limit(1)
                sample_doc = next(result, None)
                if sample_doc:
                    test_id = sample_doc['_id']
                    explain = collection.find({"_id": test_id}).explain()
                    print(f"    _id query: {explain['executionStats']['executionTimeMillis']}ms")
                    
                    # Test agent_id query if exists
                    if 'agent_id' in sample_doc:
                        explain = collection.find({"agent_id": sample_doc['agent_id']}).explain()
                        print(f"    agent_id query: {explain['executionStats']['executionTimeMillis']}ms")
            except Exception as e:
                print(f"    Error testing queries: {e}")
                
        elif collection_name == 'models':
            print("  Common queries:")
            print("    - Find by _id (ObjectId)")
            print("    - Find by model_id")
            print("    - Sort by last_seen desc")
            print("    - Filter by status")
            print("    - Filter by provider")
            print("    - Filter by type")
            
        elif collection_name == 'workers':
            print("  Common queries:")
            print("    - Find by _id (ObjectId)")
            print("    - Find by hostname")
            print("    - Sort by last_seen desc")
            print("    - Filter by status")
            print("    - Aggregate for stats")
            
        elif collection_name == 'discovery_sessions':
            print("  Common queries:")
            print("    - Find by _id (ObjectId)")
            print("    - Sort by created_at desc")
            print("    - Filter by status")
            print("    - Limit results for pagination")
    
    print(f"\n{'='*50}")
    print("RECOMMENDED INDEXES")
    print(f"{'='*50}")
    
    # Recommended indexes
    recommendations = {
        'agents': [
            {"key": {"_id": 1}, "name": "_id_", "unique": True},
            {"key": {"agent_id": 1}, "name": "agent_id_1", "unique": True, "sparse": True},
            {"key": {"status": 1, "last_seen": -1}, "name": "status_last_seen"},
            {"key": {"type": 1, "last_seen": -1}, "name": "type_last_seen"},
            {"key": {"last_seen": -1}, "name": "last_seen_desc"},
            {"key": {"created_at": -1}, "name": "created_at_desc"}
        ],
        'models': [
            {"key": {"_id": 1}, "name": "_id_", "unique": True},
            {"key": {"model_id": 1}, "name": "model_id_1", "unique": True, "sparse": True},
            {"key": {"status": 1, "last_seen": -1}, "name": "status_last_seen"},
            {"key": {"provider": 1, "last_seen": -1}, "name": "provider_last_seen"},
            {"key": {"type": 1, "last_seen": -1}, "name": "type_last_seen"},
            {"key": {"last_seen": -1}, "name": "last_seen_desc"},
            {"key": {"created_at": -1}, "name": "created_at_desc"}
        ],
        'workers': [
            {"key": {"_id": 1}, "name": "_id_", "unique": True},
            {"key": {"hostname": 1}, "name": "hostname_1", "unique": True},
            {"key": {"status": 1, "last_seen": -1}, "name": "status_last_seen"},
            {"key": {"last_seen": -1}, "name": "last_seen_desc"},
            {"key": {"created_at": -1}, "name": "created_at_desc"},
            {"key": {"name": 1, "hostname": 1}, "name": "name_hostname", "unique": True}
        ],
        'discovery_sessions': [
            {"key": {"_id": 1}, "name": "_id_", "unique": True},
            {"key": {"status": 1, "created_at": -1}, "name": "status_created_at"},
            {"key": {"created_at": -1}, "name": "created_at_desc"},
            {"key": {"session_id": 1}, "name": "session_id_1", "unique": True, "sparse": True}
        ]
    }
    
    for collection_name, indexes in recommendations.items():
        print(f"\n{collection_name.upper()}:")
        for idx in indexes:
            print(f"  - {idx['name']}: {idx['key']}")
            if idx.get('unique'):
                print(f"    Unique: True")
            if idx.get('sparse'):
                print(f"    Sparse: True")

if __name__ == "__main__":
    analyze_mongodb_indexes()
