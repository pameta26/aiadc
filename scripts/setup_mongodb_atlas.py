#!/usr/bin/env python3
"""
MongoDB Atlas Setup Script for AI Agent Discovery & Catalog
This script sets up the database schema and initial data in MongoDB Atlas
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
from app.core.config import settings
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def setup_mongodb_atlas():
    """Set up MongoDB Atlas database with collections and initial data"""
    
    logger.info("🚀 Setting up MongoDB Atlas for AI Agent Discovery & Catalog")
    logger.info(f"Database URL: {settings.database_url}")
    logger.info(f"Database Name: {settings.mongodb_database}")
    
    try:
        # Connect to MongoDB Atlas
        client = AsyncIOMotorClient(
            settings.database_url,
            ssl=settings.mongodb_ssl,
            retryWrites=settings.mongodb_retry_writes,
            maxPoolSize=settings.mongodb_max_pool_size,
            minPoolSize=settings.mongodb_min_pool_size,
            maxIdleTimeMS=settings.mongodb_max_idle_time_ms,
            connectTimeoutMS=settings.mongodb_connect_timeout_ms,
            serverSelectionTimeoutMS=settings.mongodb_server_selection_timeout_ms,
        )
        
        # Test connection
        await client.admin.command('ping')
        logger.info("✅ Successfully connected to MongoDB Atlas")
        
        # Get database
        db = client[settings.mongodb_database]
        
        # Create collections with validation
        await create_collections(db)
        
        # Create indexes
        await create_indexes(db)
        
        # Insert initial data
        await insert_initial_data(db)
        
        # Verify setup
        await verify_setup(db)
        
        logger.info("🎉 MongoDB Atlas setup completed successfully!")
        
        # Close connection
        client.close()
        
    except Exception as e:
        logger.error(f"❌ Failed to setup MongoDB Atlas: {e}")
        raise

async def create_collections(db):
    """Create collections with validation schemas"""
    logger.info("📋 Creating collections with validation...")
    
    # Agents collection
    try:
        await db.create_collection("agents", validator={
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["agent_id", "name", "type", "status", "discovered_at", "last_seen"],
                "properties": {
                    "agent_id": {"bsonType": "string"},
                    "name": {"bsonType": "string"},
                    "type": {"bsonType": "string"},
                    "status": {"bsonType": "string", "enum": ["active", "inactive", "error", "unknown"]},
                    "discovered_at": {"bsonType": "date"},
                    "last_seen": {"bsonType": "date"},
                    "discovery_method": {"bsonType": "string"},
                    "discovery_confidence": {"bsonType": "double", "minimum": 0, "maximum": 1}
                }
            }
        })
        logger.info("✅ Agents collection created")
    except Exception as e:
        logger.info(f"Agents collection already exists or error: {e}")
    
    # Models collection
    try:
        await db.create_collection("models", validator={
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["model_id", "name", "type", "provider", "discovered_at", "last_seen"],
                "properties": {
                    "model_id": {"bsonType": "string"},
                    "name": {"bsonType": "string"},
                    "type": {"bsonType": "string"},
                    "provider": {"bsonType": "string"},
                    "status": {"bsonType": "string", "enum": ["active", "inactive", "error", "unknown"]},
                    "discovered_at": {"bsonType": "date"},
                    "last_seen": {"bsonType": "date"},
                    "discovery_method": {"bsonType": "string"},
                    "discovery_confidence": {"bsonType": "double", "minimum": 0, "maximum": 1}
                }
            }
        })
        logger.info("✅ Models collection created")
    except Exception as e:
        logger.info(f"Models collection already exists or error: {e}")
    
    # Discovery sessions collection
    try:
        await db.create_collection("discovery_sessions", validator={
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["session_id", "started_at", "status"],
                "properties": {
                    "session_id": {"bsonType": "string"},
                    "started_at": {"bsonType": "date"},
                    "status": {"bsonType": "string", "enum": ["running", "completed", "failed", "cancelled"]}
                }
            }
        })
        logger.info("✅ Discovery sessions collection created")
    except Exception as e:
        logger.info(f"Discovery sessions collection already exists or error: {e}")
    
    # Detection patterns collection
    try:
        await db.create_collection("detection_patterns", validator={
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["pattern_id", "name", "type", "pattern", "category", "active"],
                "properties": {
                    "pattern_id": {"bsonType": "string"},
                    "name": {"bsonType": "string"},
                    "type": {"bsonType": "string"},
                    "pattern": {"bsonType": "string"},
                    "category": {"bsonType": "string"},
                    "active": {"bsonType": "bool"}
                }
            }
        })
        logger.info("✅ Detection patterns collection created")
    except Exception as e:
        logger.info(f"Detection patterns collection already exists or error: {e}")
    
    # System config collection
    try:
        await db.create_collection("system_config")
        logger.info("✅ System config collection created")
    except Exception as e:
        logger.info(f"System config collection already exists or error: {e}")
    
    # Audit log collection
    try:
        await db.create_collection("audit_log")
        logger.info("✅ Audit log collection created")
    except Exception as e:
        logger.info(f"Audit log collection already exists or error: {e}")

async def create_indexes(db):
    """Create indexes for optimal query performance"""
    logger.info("🔍 Creating indexes...")
    
    # Agents collection indexes
    agents_collection = db["agents"]
    await agents_collection.create_index("agent_id", unique=True)
    await agents_collection.create_index("name")
    await agents_collection.create_index("type")
    await agents_collection.create_index("status")
    await agents_collection.create_index("framework")
    await agents_collection.create_index("provider")
    await agents_collection.create_index("discovered_at")
    await agents_collection.create_index("last_seen")
    await agents_collection.create_index("discovery_method")
    await agents_collection.create_index([("type", 1), ("status", 1)])
    await agents_collection.create_index([("framework", 1), ("provider", 1)])
    await agents_collection.create_index([("last_seen", -1), ("status", 1)])
    logger.info("✅ Agents collection indexes created")
    
    # Models collection indexes
    models_collection = db["models"]
    await models_collection.create_index("model_id", unique=True)
    await models_collection.create_index("name")
    await models_collection.create_index("type")
    await models_collection.create_index("provider")
    await models_collection.create_index("status")
    await models_collection.create_index("discovered_at")
    await models_collection.create_index("last_seen")
    await models_collection.create_index("discovery_method")
    await models_collection.create_index([("type", 1), ("provider", 1)])
    await models_collection.create_index([("provider", 1), ("status", 1)])
    await models_collection.create_index([("last_seen", -1), ("status", 1)])
    logger.info("✅ Models collection indexes created")
    
    # Discovery sessions collection indexes
    sessions_collection = db["discovery_sessions"]
    await sessions_collection.create_index("session_id", unique=True)
    await sessions_collection.create_index([("started_at", -1)])
    await sessions_collection.create_index("status")
    await sessions_collection.create_index([("status", 1), ("started_at", -1)])
    logger.info("✅ Discovery sessions collection indexes created")
    
    # Detection patterns collection indexes
    patterns_collection = db["detection_patterns"]
    await patterns_collection.create_index("pattern_id", unique=True)
    await patterns_collection.create_index("name")
    await patterns_collection.create_index("type")
    await patterns_collection.create_index("category")
    await patterns_collection.create_index("active")
    await patterns_collection.create_index([("category", 1), ("active", 1)])
    logger.info("✅ Detection patterns collection indexes created")
    
    # System config collection indexes
    config_collection = db["system_config"]
    await config_collection.create_index("config_key", unique=True)
    await config_collection.create_index("category")
    logger.info("✅ System config collection indexes created")
    
    # Audit log collection indexes
    audit_collection = db["audit_log"]
    await audit_collection.create_index([("timestamp", -1)])
    await audit_collection.create_index([("action", 1), ("timestamp", -1)])
    await audit_collection.create_index([("collection", 1), ("timestamp", -1)])
    await audit_collection.create_index("user")
    logger.info("✅ Audit log collection indexes created")

async def insert_initial_data(db):
    """Insert initial system configuration and sample data"""
    logger.info("📊 Inserting initial data...")
    
    # Insert default system configuration
    config_collection = db["system_config"]
    
    # Check if config already exists
    existing_config = await config_collection.find_one({"config_key": "scanner.interval"})
    if not existing_config:
        await config_collection.insert_many([
            {
                "config_key": "scanner.interval",
                "config_value": 300,
                "description": "Default scanner interval in seconds",
                "category": "scanner",
                "updated_at": "2024-12-01T12:00:00Z",
                "updated_by": "system"
            },
            {
                "config_key": "scanner.timeout",
                "config_value": 30,
                "description": "Default scanner timeout in seconds",
                "category": "scanner",
                "updated_at": "2024-12-01T12:00:00Z",
                "updated_by": "system"
            },
            {
                "config_key": "discovery.max_concurrent_scans",
                "config_value": 5,
                "description": "Maximum number of concurrent discovery scans",
                "category": "discovery",
                "updated_at": "2024-12-01T12:00:00Z",
                "updated_by": "system"
            },
            {
                "config_key": "retention.days",
                "config_value": 90,
                "description": "Number of days to retain discovery data",
                "category": "retention",
                "updated_at": "2024-12-01T12:00:00Z",
                "updated_by": "system"
            }
        ])
        logger.info("✅ Default system configuration inserted")
    else:
        logger.info("ℹ️ System configuration already exists")
    
    # Insert sample detection patterns
    patterns_collection = db["detection_patterns"]
    
    # Check if patterns already exist
    existing_pattern = await patterns_collection.find_one({"pattern_id": "openai_chat_completions"})
    if not existing_pattern:
        await patterns_collection.insert_many([
            {
                "pattern_id": "openai_chat_completions",
                "name": "OpenAI Chat Completions API",
                "type": "regex",
                "pattern": "/v1/chat/completions",
                "category": "http_log",
                "active": True,
                "details": {
                    "description": "Detects OpenAI Chat Completions API calls",
                    "confidence_score": 0.95,
                    "priority": 9,
                    "case_sensitive": False,
                    "multiline": False
                },
                "targets": {
                    "agent_types": ["http_api"],
                    "frameworks": ["openai"],
                    "providers": ["openai"],
                    "model_types": ["llm"]
                },
                "tags": ["openai", "chat", "api", "llm"],
                "ownership": {
                    "created_by": "system",
                    "maintained_by": "system",
                    "contact_email": "admin@example.com"
                },
                "created_at": "2024-12-01T12:00:00Z",
                "updated_at": "2024-12-01T12:00:00Z"
            },
            {
                "pattern_id": "langchain_process",
                "name": "LangChain Process Detection",
                "type": "string",
                "pattern": "langchain",
                "category": "process",
                "active": True,
                "details": {
                    "description": "Detects LangChain framework processes",
                    "confidence_score": 0.85,
                    "priority": 8,
                    "case_sensitive": False,
                    "multiline": False
                },
                "targets": {
                    "agent_types": ["agent_framework"],
                    "frameworks": ["langchain"],
                    "providers": ["langchain"],
                    "model_types": ["llm", "embedding"]
                },
                "tags": ["langchain", "framework", "agent", "python"],
                "ownership": {
                    "created_by": "system",
                    "maintained_by": "system",
                    "contact_email": "admin@example.com"
                },
                "created_at": "2024-12-01T12:00:00Z",
                "updated_at": "2024-12-01T12:00:00Z"
            }
        ])
        logger.info("✅ Sample detection patterns inserted")
    else:
        logger.info("ℹ️ Detection patterns already exist")

async def verify_setup(db):
    """Verify the database setup"""
    logger.info("🔍 Verifying database setup...")
    
    # List all collections
    collections = await db.list_collection_names()
    logger.info(f"Collections created: {collections}")
    
    # Verify indexes
    for collection_name in collections:
        collection = db[collection_name]
        indexes = await collection.list_indexes().to_list(length=None)
        logger.info(f"{collection_name}: {len(indexes)} indexes")
    
    # Count documents
    for collection_name in collections:
        collection = db[collection_name]
        count = await collection.count_documents({})
        logger.info(f"{collection_name}: {count} documents")
    
    # Test queries
    agents_count = await db["agents"].count_documents({})
    models_count = await db["models"].count_documents({})
    patterns_count = await db["detection_patterns"].count_documents({})
    
    logger.info(f"✅ Verification complete:")
    logger.info(f"   - Agents: {agents_count}")
    logger.info(f"   - Models: {models_count}")
    logger.info(f"   - Detection patterns: {patterns_count}")

if __name__ == "__main__":
    print("🚀 Starting MongoDB Atlas setup for AI Agent Discovery & Catalog")
    print(f"Database: {settings.mongodb_database}")
    print(f"Connection: {settings.database_url}")
    print()
    
    try:
        asyncio.run(setup_mongodb_atlas())
        print("\n🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Start the FastAPI application")
        print("2. Access the API documentation at http://localhost:8000/docs")
        print("3. Begin discovering AI agents and models")
        
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)
