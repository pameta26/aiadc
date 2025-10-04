#!/usr/bin/env python3
"""
Setup script for local MongoDB database and collections
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
from datetime import datetime, timezone
import structlog

# Configure logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)

# Database configuration
MONGODB_URL = "mongodb://admin:password@localhost:27017/"
DATABASE_NAME = "ai_agent_discovery"

# Collection names
COLLECTIONS = {
    "agents": "agents",
    "models": "models", 
    "discovery_sessions": "discovery_sessions",
    "detection_patterns": "detection_patterns",
    "system_config": "system_config",
    "audit_log": "audit_log",
    "scan_execution_logs": "scan_execution_logs",
    "workers": "workers",
    "monitoring_data": "monitoring_data"
}

async def setup_database():
    """Setup the MongoDB database and collections with indexes"""
    
    try:
        # Connect to MongoDB
        client = AsyncIOMotorClient(MONGODB_URL)
        db = client[DATABASE_NAME]
        
        logger.info("Connected to MongoDB", database=DATABASE_NAME)
        
        # Create collections and indexes
        for collection_name in COLLECTIONS.values():
            collection = db[collection_name]
            
            # Create the collection (if it doesn't exist)
            await collection.create_index("_id")
            logger.info(f"Created collection: {collection_name}")
        
        # Create specific indexes for each collection
        await create_agents_indexes(db)
        await create_models_indexes(db)
        await create_sessions_indexes(db)
        await create_monitoring_indexes(db)
        await create_workers_indexes(db)
        await create_system_config_indexes(db)
        
        # Insert initial system configuration
        await insert_initial_config(db)
        
        logger.info("Database setup completed successfully")
        
    except Exception as e:
        logger.error("Failed to setup database", error=str(e))
        raise
    finally:
        client.close()

async def create_agents_indexes(db):
    """Create indexes for agents collection"""
    collection = db["agents"]
    
    indexes = [
        ("agent_id", 1),
        ("name", 1),
        ("status", 1),
        ("type", 1),
        ("discovery_method", 1),
        ("last_seen", -1),
        ("created_at", -1),
        ("name", 1, "text"),
        ("description", 1, "text")
    ]
    
    for index in indexes:
        try:
            if len(index) == 3:  # Text index
                await collection.create_index([(index[0], index[1])], name=f"{index[0]}_text")
            else:  # Regular index
                await collection.create_index([(index[0], index[1])])
            logger.info(f"Created index on agents.{index[0]}")
        except Exception as e:
            logger.warning(f"Failed to create index on agents.{index[0]}: {e}")

async def create_models_indexes(db):
    """Create indexes for models collection"""
    collection = db["models"]
    
    indexes = [
        ("model_id", 1),
        ("name", 1),
        ("status", 1),
        ("type", 1),
        ("framework", 1),
        ("discovery_method", 1),
        ("last_seen", -1),
        ("created_at", -1),
        ("name", 1, "text"),
        ("description", 1, "text")
    ]
    
    for index in indexes:
        try:
            if len(index) == 3:  # Text index
                await collection.create_index([(index[0], index[1])], name=f"{index[0]}_text")
            else:  # Regular index
                await collection.create_index([(index[0], index[1])])
            logger.info(f"Created index on models.{index[0]}")
        except Exception as e:
            logger.warning(f"Failed to create index on models.{index[0]}: {e}")

async def create_sessions_indexes(db):
    """Create indexes for discovery_sessions collection"""
    collection = db["discovery_sessions"]
    
    indexes = [
        ("session_id", 1),
        ("status", 1),
        ("started_at", -1),
        ("completed_at", -1),
        ("trigger_type", 1),
        ("created_at", -1)
    ]
    
    for index in indexes:
        try:
            await collection.create_index([(index[0], index[1])])
            logger.info(f"Created index on discovery_sessions.{index[0]}")
        except Exception as e:
            logger.warning(f"Failed to create index on discovery_sessions.{index[0]}: {e}")

async def create_monitoring_indexes(db):
    """Create indexes for monitoring_data collection"""
    collection = db["monitoring_data"]
    
    indexes = [
        ("session_id", 1),
        ("timestamp", -1),
        ("data_source", 1),
        ("update_type", 1),
        ("created_at", -1)
    ]
    
    for index in indexes:
        try:
            await collection.create_index([(index[0], index[1])])
            logger.info(f"Created index on monitoring_data.{index[0]}")
        except Exception as e:
            logger.warning(f"Failed to create index on monitoring_data.{index[0]}: {e}")

async def create_workers_indexes(db):
    """Create indexes for workers collection"""
    collection = db["workers"]
    
    indexes = [
        ("worker_id", 1),
        ("name", 1),
        ("status", 1),
        ("last_seen", -1),
        ("created_at", -1)
    ]
    
    for index in indexes:
        try:
            await collection.create_index([(index[0], index[1])])
            logger.info(f"Created index on workers.{index[0]}")
        except Exception as e:
            logger.warning(f"Failed to create index on workers.{index[0]}: {e}")

async def create_system_config_indexes(db):
    """Create indexes for system_config collection"""
    collection = db["system_config"]
    
    indexes = [
        ("config_key", 1),
        ("config_type", 1),
        ("created_at", -1),
        ("updated_at", -1)
    ]
    
    for index in indexes:
        try:
            await collection.create_index([(index[0], index[1])])
            logger.info(f"Created index on system_config.{index[0]}")
        except Exception as e:
            logger.warning(f"Failed to create index on system_config.{index[0]}: {e}")

async def insert_initial_config(db):
    """Insert initial system configuration"""
    collection = db["system_config"]
    
    initial_config = {
        "config_key": "scanner_config",
        "config_type": "scanner",
        "config_data": {
            "service_discovery_paths": [
                "/opt",
                "/usr/local",
                "/var/log",
                "/var",
                "/etc",
                "/home",
                "/Users"
            ],
            "python_environments": [
                "/opt/homebrew/lib/python*/site-packages",
                "/usr/local/lib/python*/site-packages",
                "/Users/*/Desktop/Code/*/venv/lib/python*/site-packages",
                "/Users/*/Desktop/Code/*/env/lib/python*/site-packages",
                "/Users/*/Desktop/Code/*/.venv/lib/python*/site-packages"
            ],
            "application_dirs": [
                "/Applications",
                "/usr/local/bin",
                "/opt/homebrew/bin"
            ],
            "scan_timeout": 300,
            "max_file_size": 10485760,  # 10MB
            "excluded_dirs": [
                "/proc",
                "/sys",
                "/dev"
            ]
        },
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
        "version": "1.0.0"
    }
    
    try:
        await collection.insert_one(initial_config)
        logger.info("Inserted initial scanner configuration")
    except Exception as e:
        logger.warning(f"Failed to insert initial config: {e}")

def test_connection():
    """Test MongoDB connection"""
    try:
        client = MongoClient(MONGODB_URL)
        db = client[DATABASE_NAME]
        
        # Test connection
        result = db.command("ping")
        logger.info("MongoDB connection test successful", result=result)
        
        # List collections
        collections = db.list_collection_names()
        logger.info("Available collections", collections=collections)
        
        client.close()
        return True
        
    except Exception as e:
        logger.error("MongoDB connection test failed", error=str(e))
        return False

if __name__ == "__main__":
    print("Setting up local MongoDB database...")
    
    # Test connection first
    if test_connection():
        print("✓ MongoDB connection successful")
        
        # Setup database
        asyncio.run(setup_database())
        print("✓ Database setup completed")
        
        # Test again
        if test_connection():
            print("✓ Final connection test successful")
            print("\n🎉 Local MongoDB setup completed successfully!")
            print(f"Database: {DATABASE_NAME}")
            print(f"Collections: {list(COLLECTIONS.values())}")
        else:
            print("❌ Final connection test failed")
    else:
        print("❌ MongoDB connection failed")
        print("Make sure MongoDB is running: docker ps | grep mongo")
