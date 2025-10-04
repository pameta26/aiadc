"""
MongoDB Database Configuration and Connection Management
"""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import MongoClient
from typing import Optional
import asyncio
import logging
from .config import settings

logger = logging.getLogger(__name__)

class MongoDBManager:
    """MongoDB connection manager for both sync and async operations"""
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.sync_client: Optional[MongoClient] = None
        self.database: Optional[AsyncIOMotorDatabase] = None
        self.sync_database = None
        
    async def connect(self):
        """Initialize async MongoDB connection"""
        try:
            logger.info(f"Attempting to connect to MongoDB: {settings.database_url}")
            
            # MongoDB connection options - conditional SSL based on URL
            is_local_mongodb = any(host in settings.database_url for host in ["localhost", "127.0.0.1", "mongodb"])
            
            connection_options = {
                "ssl": not is_local_mongodb,  # Only use SSL for remote MongoDB
                "retryWrites": True,
                "maxPoolSize": 20,  # Increased pool size
                "minPoolSize": 2,   # Increased min pool size
                "maxIdleTimeMS": 60000,  # Increased idle time
                "connectTimeoutMS": 120000,  # Increased to 2 minutes
                "serverSelectionTimeoutMS": 120000,  # Increased to 2 minutes
                "socketTimeoutMS": 120000,  # Increased to 2 minutes
                "heartbeatFrequencyMS": 10000,  # More frequent heartbeats
                "retryReads": True,  # Enable retry reads
                "w": "majority",  # Write concern
                "readPreference": "primaryPreferred",  # Read preference
            }
            
            # Only add TLS options for remote MongoDB
            if not is_local_mongodb:
                connection_options["tlsInsecure"] = True
            
            logger.info(f"Connection options: {connection_options}")
            
            # Create async client
            self.client = AsyncIOMotorClient(
                settings.database_url,
                **connection_options
            )
            
            # Create sync client for synchronous operations
            self.sync_client = MongoClient(
                settings.database_url,
                **connection_options
            )
            
            # Get database
            self.database = self.client[settings.mongodb_database]
            self.sync_database = self.sync_client[settings.mongodb_database]
            
            # Ensure sync database is properly initialized
            if self.sync_database is None:
                raise RuntimeError("Failed to initialize sync database")
            
            logger.info(f"Testing connection to database: {settings.mongodb_database}")
            
            # Test connection
            await self.client.admin.command('ping')
            logger.info(f"Successfully connected to MongoDB Atlas: {settings.mongodb_database}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            return False
    
    async def disconnect(self):
        """Close MongoDB connections"""
        try:
            if self.client:
                self.client.close()
            if self.sync_client:
                self.sync_client.close()
            logger.info("MongoDB connections closed")
        except Exception as e:
            logger.error(f"Error closing MongoDB connections: {e}")
    
    def get_collection(self, collection_name: str):
        """Get a MongoDB collection (async)"""
        if self.database is None:
            raise RuntimeError("Database not connected")
        return self.database[collection_name]
    
    def get_sync_collection(self, collection_name: str):
        """Get a MongoDB collection (sync)"""
        if self.sync_database is None:
            # Initialize sync connection directly
            from pymongo import MongoClient
            # MongoDB connection options - conditional SSL based on URL
            is_local_mongodb = any(host in settings.database_url for host in ["localhost", "127.0.0.1", "mongodb"])
            
            connection_options = {
                "ssl": not is_local_mongodb,  # Only use SSL for remote MongoDB
                "retryWrites": True,
                "maxPoolSize": 10,
                "minPoolSize": 1,
                "maxIdleTimeMS": 30000,
                "connectTimeoutMS": 60000,
                "serverSelectionTimeoutMS": 60000,
                "socketTimeoutMS": 60000,
            }
            
            # Only add TLS options for remote MongoDB
            if not is_local_mongodb:
                connection_options["tlsInsecure"] = True
            self.sync_client = MongoClient(
                settings.database_url,
                **connection_options
            )
            self.sync_database = self.sync_client[settings.mongodb_database]
            
            if self.sync_database is None:
                raise RuntimeError("Database not connected")
        return self.sync_database[collection_name]
    
    async def create_indexes(self):
        """Create only essential indexes to avoid startup hanging"""
        try:
            logger.info("Creating essential MongoDB indexes...")
            
            # Helper function to create index with error handling and timeout
            async def safe_create_index(collection, index_spec, **kwargs):
                try:
                    # Add timeout to prevent hanging
                    import asyncio
                    await asyncio.wait_for(
                        collection.create_index(index_spec, **kwargs),
                        timeout=10.0  # 10 second timeout per index
                    )
                    logger.debug(f"Created index: {index_spec}")
                except asyncio.TimeoutError:
                    logger.warning(f"Timeout creating index {index_spec}")
                except Exception as e:
                    logger.warning(f"Failed to create index {index_spec}: {e}")
            
            # Only create ESSENTIAL indexes (matching cleanup script)
            
            # Agents collection - 3 essential indexes
            agents_collection = self.get_collection(settings.mongodb_collection_agents)
            await safe_create_index(agents_collection, "agent_id", unique=True)
            await safe_create_index(agents_collection, "status")
            await safe_create_index(agents_collection, [("status", 1), ("last_seen", -1)])
            
            # Models collection - 3 essential indexes  
            models_collection = self.get_collection(settings.mongodb_collection_models)
            await safe_create_index(models_collection, "model_id", unique=True)
            await safe_create_index(models_collection, "status")
            await safe_create_index(models_collection, [("status", 1), ("last_seen", -1)])
            
            # Discovery sessions - 2 essential indexes
            sessions_collection = self.get_collection(settings.mongodb_collection_discovery_sessions)
            await safe_create_index(sessions_collection, "session_id", unique=True)
            await safe_create_index(sessions_collection, [("started_at", -1)])
            
            # System config - prefer new schema key
            config_collection = self.get_collection(settings.mongodb_collection_system_config)
            # Use config_type as the canonical unique key; do NOT create legacy config_key index
            await safe_create_index(config_collection, "config_type", unique=True)
            
            logger.info("Essential MongoDB indexes created successfully")
            
        except Exception as e:
            logger.error(f"Error creating MongoDB indexes: {e}")
            logger.error(f"Index creation error type: {type(e)}")
            import traceback
            logger.error(f"Index creation traceback: {traceback.format_exc()}")
    
    async def create_additional_indexes(self):
        """Create additional indexes after startup (non-blocking)"""
        try:
            logger.info("Creating additional MongoDB indexes in background...")
            
            # Helper function to create index with error handling and timeout
            async def safe_create_index(collection, index_spec, **kwargs):
                try:
                    import asyncio
                    await asyncio.wait_for(
                        collection.create_index(index_spec, **kwargs),
                        timeout=30.0  # Longer timeout for background creation
                    )
                    logger.debug(f"Created additional index: {index_spec}")
                except asyncio.TimeoutError:
                    logger.warning(f"Timeout creating additional index {index_spec}")
                except Exception as e:
                    logger.warning(f"Failed to create additional index {index_spec}: {e}")
            
            # Agents collection - additional indexes
            agents_collection = self.get_collection(settings.mongodb_collection_agents)
            await safe_create_index(agents_collection, "type")
            await safe_create_index(agents_collection, "status")
            await safe_create_index(agents_collection, "framework")
            await safe_create_index(agents_collection, "last_seen")
            
            # Models collection - additional indexes
            models_collection = self.get_collection(settings.mongodb_collection_models)
            await safe_create_index(models_collection, "type")
            await safe_create_index(models_collection, "provider")
            await safe_create_index(models_collection, "status")
            await safe_create_index(models_collection, "last_seen")
            
            # Discovery sessions - additional indexes
            sessions_collection = self.get_collection(settings.mongodb_collection_discovery_sessions)
            await safe_create_index(sessions_collection, "status")
            await safe_create_index(sessions_collection, [("status", 1), ("started_at", -1)])
            
            logger.info("Additional MongoDB indexes created successfully")
            
        except Exception as e:
            logger.error(f"Error creating additional MongoDB indexes: {e}")
    
    async def health_check(self) -> bool:
        """Check MongoDB connection health"""
        try:
            if not self.client:
                return False
            await self.client.admin.command('ping')
            return True
        except Exception as e:
            logger.error(f"MongoDB health check failed: {e}")
            return False

# Global MongoDB manager instance
mongodb_manager = MongoDBManager()

# Dependency function for FastAPI
async def get_database():
    """FastAPI dependency to get database instance"""
    if mongodb_manager.database is None:
        await mongodb_manager.connect()
    return mongodb_manager.database

# Dependency function for getting specific collections
async def get_agents_collection():
    """Get agents collection"""
    if mongodb_manager.database is None:
        await mongodb_manager.connect()
    return mongodb_manager.get_collection(settings.mongodb_collection_agents)

async def get_models_collection():
    """Get models collection"""
    if mongodb_manager.database is None:
        await mongodb_manager.connect()
    return mongodb_manager.get_collection(settings.mongodb_collection_models)

async def get_discovery_sessions_collection():
    """Get discovery sessions collection"""
    if mongodb_manager.database is None:
        await mongodb_manager.connect()
    return mongodb_manager.get_collection(settings.mongodb_collection_discovery_sessions)

async def get_detection_patterns_collection():
    """Get detection patterns collection"""
    if mongodb_manager.database is None:
        await mongodb_manager.connect()
    return mongodb_manager.get_collection(settings.mongodb_collection_detection_patterns)

async def get_system_config_collection():
    """Get system config collection"""
    if mongodb_manager.database is None:
        await mongodb_manager.connect()
    return mongodb_manager.get_collection(settings.mongodb_collection_system_config)

async def get_audit_log_collection():
    """Get audit log collection"""
    if mongodb_manager.database is None:
        await mongodb_manager.connect()
    return mongodb_manager.get_collection(settings.mongodb_collection_audit_log)

async def get_workers_collection():
    """Get workers collection"""
    if mongodb_manager.database is None:
        await mongodb_manager.connect()
    return mongodb_manager.get_collection(settings.mongodb_collection_workers)

async def get_monitoring_collection():
    """Get monitoring data collection"""
    if mongodb_manager.database is None:
        await mongodb_manager.connect()
    return mongodb_manager.get_collection(settings.mongodb_collection_monitoring)

# Sync versions for non-async operations
def get_sync_agents_collection():
    """Get agents collection (sync)"""
    return mongodb_manager.get_sync_collection(settings.mongodb_collection_agents)

def get_sync_models_collection():
    """Get models collection (sync)"""
    return mongodb_manager.get_sync_collection(settings.mongodb_collection_models)

def get_sync_discovery_sessions_collection():
    """Get discovery sessions collection (sync)"""
    return mongodb_manager.get_sync_collection(settings.mongodb_collection_discovery_sessions)

def get_sync_detection_patterns_collection():
    """Get detection patterns collection (sync)"""
    return mongodb_manager.get_sync_collection(settings.mongodb_collection_detection_patterns)

def get_sync_system_config_collection():
    """Get system config collection (sync)"""
    return mongodb_manager.get_sync_collection(settings.mongodb_collection_system_config)

def get_sync_audit_log_collection():
    """Get audit log collection (sync)"""
    return mongodb_manager.get_sync_collection(settings.mongodb_collection_audit_log)
