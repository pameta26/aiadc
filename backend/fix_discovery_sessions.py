#!/usr/bin/env python3
"""
Fix script to recreate missing discovery sessions based on agents data
"""

import asyncio
import sys
import os
from datetime import datetime, timezone
import uuid

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.mongodb import mongodb_manager
from app.core.config import settings

async def fix_discovery_sessions():
    """Recreate missing discovery sessions based on agents data"""
    try:
        print("Fixing discovery sessions...")
        
        # Initialize MongoDB connection
        print("Initializing MongoDB connection...")
        await mongodb_manager.connect()
        print("MongoDB connection established")
        
        # Get agents collection
        agents_collection = mongodb_manager.get_collection(settings.mongodb_collection_agents)
        
        # Get all unique discovery session IDs from agents
        print("Finding unique discovery session IDs from agents...")
        pipeline = [
            {"$match": {"discovery_session": {"$exists": True}}},
            {"$group": {"_id": "$discovery_session", "count": {"$sum": 1}, "first_discovered": {"$min": "$discovered_at"}}}
        ]
        
        session_groups = []
        async for doc in agents_collection.aggregate(pipeline):
            session_groups.append({
                "session_id": doc["_id"],
                "agent_count": doc["count"],
                "first_discovered": doc["first_discovered"]
            })
        
        print(f"Found {len(session_groups)} unique discovery sessions referenced by agents")
        
        # Get discovery sessions collection
        sessions_collection = mongodb_manager.get_collection(settings.mongodb_collection_discovery_sessions)
        
        # Check which sessions are missing
        missing_sessions = []
        for session_group in session_groups:
            session_id = session_group["session_id"]
            existing_session = await sessions_collection.find_one({"session_id": session_id})
            if not existing_session:
                missing_sessions.append(session_group)
                print(f"Missing session: {session_id} (referenced by {session_group['agent_count']} agents)")
        
        print(f"Found {len(missing_sessions)} missing discovery sessions")
        
        # Recreate missing sessions
        for session_group in missing_sessions:
            session_id = session_group["session_id"]
            agent_count = session_group["agent_count"]
            first_discovered = session_group["first_discovered"]
            
            print(f"Recreating session: {session_id}")
            
            # Create a reconstructed discovery session
            reconstructed_session = {
                'session_id': session_id,
                'started_at': first_discovered,
                'completed_at': first_discovered,
                'status': 'completed',
                'config': {
                    'scanner_types': ['unknown'],
                    'total_scanners': 1,
                    'completed_scanners': 1
                },
                'results': {
                    'total_discoveries': agent_count,
                    'agents_found': agent_count,
                    'models_found': 0,
                    'scanners_completed': 1,
                    'total_scanners': 1
                },
                'discoveries': {
                    'ai_frameworks': [],
                    'ai_services': [],
                    'ai_models': [],
                    'ai_apis': [],
                    'ai_tools': []
                },
                'execution_log': [],
                'scanner_details': {},
                'errors': [],
                'warnings': [],
                'trigger': {
                    'type': 'reconstructed',
                    'triggered_by': 'fix_script',
                    'trigger_data': {
                        'reconstructed_from_agents': True,
                        'agent_count': agent_count
                    }
                },
                'metadata': {
                    'user_friendly': True,
                    'show_progress': False,
                    'real_time_updates': False,
                    'reconstructed': True
                },
                'created_at': first_discovered,
                'updated_at': datetime.now(timezone.utc)
            }
            
            # Insert the reconstructed session
            try:
                result = await sessions_collection.insert_one(reconstructed_session)
                print(f"  Successfully recreated session: {session_id} (MongoDB ID: {result.inserted_id})")
            except Exception as e:
                print(f"  Error recreating session {session_id}: {e}")
        
        # Verify the fix
        print("\nVerifying fix...")
        total_sessions = await sessions_collection.count_documents({})
        print(f"Total discovery sessions in database: {total_sessions}")
        
        # Check if all referenced sessions now exist
        all_referenced_sessions_exist = True
        for session_group in session_groups:
            session_id = session_group["session_id"]
            existing_session = await sessions_collection.find_one({"session_id": session_id})
            if not existing_session:
                print(f"  WARNING: Session {session_id} still missing!")
                all_referenced_sessions_exist = False
            else:
                print(f"  ✓ Session {session_id} exists")
        
        if all_referenced_sessions_exist:
            print("\n✓ All discovery sessions have been successfully recreated!")
        else:
            print("\n✗ Some discovery sessions could not be recreated")
            
    except Exception as e:
        print(f"Error fixing discovery sessions: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(fix_discovery_sessions())
