#!/usr/bin/env python3
"""
Updated storage functions for discovery_tasks.py with unique constraints
"""

def store_agents_in_db_sync(agents, session_id):
    """Store discovered agents in MongoDB synchronously with unique constraints"""
    from app.core.mongodb import mongodb_manager
    from app.core.config import settings
    import structlog
    import re
    import uuid
    from datetime import datetime, timezone
    
    logger = structlog.get_logger(__name__)
    
    try:
        agents_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_agents)
        
        stored_count = 0
        for agent in agents:
            # Extract server IP and port from metadata or endpoint
            server_ip = "unknown"
            port = None
            
            # Try to extract from metadata
            metadata = agent.get("metadata", {})
            if "host" in metadata:
                server_ip = metadata["host"]
            elif "endpoint" in agent and agent["endpoint"]:
                # Extract IP from endpoint URL
                url_match = re.search(r'://([^:/]+)', agent["endpoint"])
                if url_match:
                    server_ip = url_match.group(1)
            
            if "port" in metadata:
                port = metadata["port"]
            elif "endpoint" in agent and agent["endpoint"]:
                # Extract port from endpoint URL
                port_match = re.search(r':(\d+)', agent["endpoint"])
                if port_match:
                    port = int(port_match.group(1))
            
            # Generate a unique agent_id if not present
            if not agent.get("agent_id"):
                # Create a deterministic ID based on name, server_ip, and port
                name = agent.get("name", "Unknown Agent")
                agent_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{name}_{server_ip}_{port}_{session_id}"))
            else:
                agent_id = agent.get("agent_id")
            
            # Ensure agent has required fields with better defaults
            agent_data = {
                "agent_id": agent_id,
                "name": agent.get("name", "Unknown Agent"),
                "type": agent.get("type", "ai_agent"),
                "status": agent.get("status", "active"),
                "framework": agent.get("framework", "unknown"),
                "description": agent.get("description", ""),
                "endpoint": agent.get("endpoint", ""),
                "path": agent.get("path", ""),  # Add path information
                "server_ip": server_ip,
                "port": port,
                "metadata": agent.get("metadata", {}),
                "discovered_at": agent.get("discovered_at", datetime.now(timezone.utc)),
                "last_seen": datetime.now(timezone.utc),
                "discovery_method": agent.get("discovery_method", "path_scanner"),
                "tags": agent.get("tags", []),
                "discovery_session": session_id,
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
            
            # Use unique constraint: name + server_ip + port
            # If exists, update timestamps; if not, insert new
            result = agents_collection.update_one(
                {
                    "name": agent_data["name"],
                    "server_ip": agent_data["server_ip"],
                    "port": agent_data["port"]
                },
                {
                    "$set": {
                        **agent_data,
                        "updated_at": datetime.now(timezone.utc),
                        "last_seen": datetime.now(timezone.utc)
                    },
                    "$setOnInsert": {
                        "created_at": datetime.now(timezone.utc),
                        "discovered_at": agent_data["discovered_at"]
                    }
                },
                upsert=True
            )
            
            if result.upserted_id or result.modified_count > 0:
                stored_count += 1
            
        logger.info(f"Stored {stored_count} agents in database (processed {len(agents)} total)")
        
    except Exception as e:
        logger.error(f"Failed to store agents: {e}")

def store_models_in_db_sync(models, session_id):
    """Store discovered models in MongoDB synchronously with unique constraints"""
    from app.core.mongodb import mongodb_manager
    from app.core.config import settings
    import structlog
    import re
    import uuid
    from datetime import datetime, timezone
    
    logger = structlog.get_logger(__name__)
    
    try:
        models_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_models)
        
        stored_count = 0
        for model in models:
            # Extract server IP and port from metadata or endpoint
            server_ip = "unknown"
            port = None
            
            # Try to extract from metadata
            metadata = model.get("metadata", {})
            if "host" in metadata:
                server_ip = metadata["host"]
            elif "endpoint" in model and model["endpoint"]:
                # Extract IP from endpoint URL
                url_match = re.search(r'://([^:/]+)', model["endpoint"])
                if url_match:
                    server_ip = url_match.group(1)
            
            if "port" in metadata:
                port = metadata["port"]
            elif "endpoint" in model and model["endpoint"]:
                # Extract port from endpoint URL
                port_match = re.search(r':(\d+)', model["endpoint"])
                if port_match:
                    port = int(port_match.group(1))
            
            # Generate a unique model_id if not present
            if not model.get("model_id"):
                # Create a deterministic ID based on name, server_ip, and port
                name = model.get("name", "Unknown Model")
                model_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{name}_{server_ip}_{port}_{session_id}"))
            else:
                model_id = model.get("model_id")
            
            # Ensure model has required fields
            model_data = {
                "model_id": model_id,
                "name": model.get("name", "Unknown Model"),
                "type": model.get("type", "unknown"),
                "provider": model.get("provider", "unknown"),
                "status": model.get("status", "active"),
                "description": model.get("description", ""),
                "endpoint": model.get("endpoint", ""),
                "version": model.get("version", ""),
                "server_ip": server_ip,
                "port": port,
                "metadata": model.get("metadata", {}),
                "discovered_at": model.get("discovered_at", datetime.now(timezone.utc)),
                "last_seen": datetime.now(timezone.utc),
                "discovery_method": model.get("discovery_method", "unknown"),
                "tags": model.get("tags", []),
                "discovery_session": session_id,
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
            
            # Use unique constraint: name + server_ip + port
            # If exists, update timestamps; if not, insert new
            result = models_collection.update_one(
                {
                    "name": model_data["name"],
                    "server_ip": model_data["server_ip"],
                    "port": model_data["port"]
                },
                {
                    "$set": {
                        **model_data,
                        "updated_at": datetime.now(timezone.utc),
                        "last_seen": datetime.now(timezone.utc)
                    },
                    "$setOnInsert": {
                        "created_at": datetime.now(timezone.utc),
                        "discovered_at": model_data["discovered_at"]
                    }
                },
                upsert=True
            )
            
            if result.upserted_id or result.modified_count > 0:
                stored_count += 1
            
        logger.info(f"Stored {stored_count} models in database (processed {len(models)} total)")
        
    except Exception as e:
        logger.error(f"Failed to store models: {e}")

if __name__ == "__main__":
    print("Updated storage functions with unique constraints:")
    print("- name + server_ip + port for unique identification")
    print("- Upsert logic to update existing records")
    print("- Timestamp updates on rescan")
    print("\nThese functions should replace the existing ones in discovery_tasks.py")
