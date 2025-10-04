#!/usr/bin/env python3
"""
Script to create unique compound indexes on MongoDB collections
for agents and models based on name + server_ip + port
"""

import sys
import os
sys.path.append('/Users/mannatsaini/Desktop/Code/aadc/backend')

from app.core.mongodb import mongodb_manager
from app.core.config import settings
import structlog

logger = structlog.get_logger(__name__)

def create_unique_indexes():
    """Create unique compound indexes on agents and models collections"""
    try:
        # Get collections
        agents_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_agents)
        models_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_models)
        
        print("Creating unique compound indexes...")
        
        # Create unique index for agents: name + server_ip + port
        agents_index_result = agents_collection.create_index(
            [
                ("name", 1),
                ("server_ip", 1), 
                ("port", 1)
            ],
            unique=True,
            name="unique_agent_name_server_port"
        )
        print(f"✅ Created unique index for agents: {agents_index_result}")
        
        # Create unique index for models: name + server_ip + port
        models_index_result = models_collection.create_index(
            [
                ("name", 1),
                ("server_ip", 1),
                ("port", 1)
            ],
            unique=True,
            name="unique_model_name_server_port"
        )
        print(f"✅ Created unique index for models: {models_index_result}")
        
        # Also create indexes for better query performance
        print("\nCreating additional performance indexes...")
        
        # Index on discovery_method for filtering
        agents_collection.create_index("discovery_method")
        models_collection.create_index("discovery_method")
        
        # Index on status for filtering
        agents_collection.create_index("status")
        models_collection.create_index("status")
        
        # Index on framework for filtering
        agents_collection.create_index("framework")
        models_collection.create_index("framework")
        
        # Index on discovered_at for sorting
        agents_collection.create_index("discovered_at")
        models_collection.create_index("discovered_at")
        
        print("✅ Created additional performance indexes")
        
        # List all indexes to verify
        print("\n📋 Current indexes on agents collection:")
        for index in agents_collection.list_indexes():
            print(f"  - {index['name']}: {index['key']}")
        
        print("\n📋 Current indexes on models collection:")
        for index in models_collection.list_indexes():
            print(f"  - {index['name']}: {index['key']}")
        
        print("\n🎉 Unique constraints successfully implemented!")
        return True
        
    except Exception as e:
        print(f"❌ Error creating unique indexes: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = create_unique_indexes()
    if success:
        print("\n✅ Unique constraints are now active!")
        print("   - Duplicate agents/models will be updated instead of inserted")
        print("   - Timestamps will be updated on rescan")
    else:
        print("\n❌ Failed to create unique constraints")
