#!/usr/bin/env python3
"""
Script to clean up MongoDB indexes and recreate only essential ones
"""

import asyncio
import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.mongodb import mongodb_manager
from app.core.config import settings

async def cleanup_and_recreate_indexes():
    """Clean up all indexes and recreate only essential ones"""
    try:
        print("Connecting to MongoDB...")
        await mongodb_manager.connect()
        print("✓ Connected to MongoDB")
        
        # Collections to clean up
        collections = [
            settings.mongodb_collection_agents,
            settings.mongodb_collection_models,
            settings.mongodb_collection_discovery_sessions,
            settings.mongodb_collection_detection_patterns,
            settings.mongodb_collection_scan_execution_logs,
            settings.mongodb_collection_system_config,
            settings.mongodb_collection_audit_log
        ]
        
        print("\nCleaning up existing indexes...")
        for collection_name in collections:
            try:
                collection = mongodb_manager.get_collection(collection_name)
                
                # Get existing indexes
                existing_indexes = await collection.list_indexes().to_list(length=None)
                print(f"\n{collection_name}: Found {len(existing_indexes)} existing indexes")
                
                # Drop all indexes except _id_
                for index in existing_indexes:
                    if index['name'] != '_id_':
                        try:
                            await collection.drop_index(index['name'])
                            print(f"  ✓ Dropped index: {index['name']}")
                        except Exception as e:
                            print(f"  ⚠ Failed to drop index {index['name']}: {e}")
                            
            except Exception as e:
                print(f"  ⚠ Error processing collection {collection_name}: {e}")
        
        print("\nCreating essential indexes...")
        
        # Agents collection - only essential indexes
        agents_collection = mongodb_manager.get_collection(settings.mongodb_collection_agents)
        await agents_collection.create_index("agent_id", unique=True)
        print("  ✓ Created agents.agent_id (unique)")
        await agents_collection.create_index("status")
        print("  ✓ Created agents.status")
        await agents_collection.create_index([("status", 1), ("last_seen", -1)])
        print("  ✓ Created agents.status + last_seen compound")
        
        # Models collection - only essential indexes
        models_collection = mongodb_manager.get_collection(settings.mongodb_collection_models)
        await models_collection.create_index("model_id", unique=True)
        print("  ✓ Created models.model_id (unique)")
        await models_collection.create_index("status")
        print("  ✓ Created models.status")
        await models_collection.create_index([("status", 1), ("last_seen", -1)])
        print("  ✓ Created models.status + last_seen compound")
        
        # Discovery sessions - only essential indexes
        sessions_collection = mongodb_manager.get_collection(settings.mongodb_collection_discovery_sessions)
        await sessions_collection.create_index("session_id", unique=True)
        print("  ✓ Created discovery_sessions.session_id (unique)")
        await sessions_collection.create_index([("started_at", -1)])
        print("  ✓ Created discovery_sessions.started_at")
        
        # System config - only essential index
        config_collection = mongodb_manager.get_collection(settings.mongodb_collection_system_config)
        await config_collection.create_index("config_key", unique=True)
        print("  ✓ Created system_config.config_key (unique)")
        
        print("\n✓ Index cleanup and recreation completed successfully!")
        
        # Verify indexes
        print("\nVerifying final index counts:")
        for collection_name in collections:
            try:
                collection = mongodb_manager.get_collection(collection_name)
                indexes = await collection.list_indexes().to_list(length=None)
                print(f"  {collection_name}: {len(indexes)} indexes")
            except Exception as e:
                print(f"  {collection_name}: Error - {e}")
        
    except Exception as e:
        print(f"Error during index cleanup: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await mongodb_manager.disconnect()
        print("\nDisconnected from MongoDB")

if __name__ == "__main__":
    asyncio.run(cleanup_and_recreate_indexes())
