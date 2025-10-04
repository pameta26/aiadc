#!/usr/bin/env python3
"""
Celery Beat Scheduler for AI Agent Discovery & Catalog
Run this script to start the Celery beat scheduler for periodic tasks
"""

import os
import sys
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent
sys.path.insert(0, str(app_dir))

from app.core.celery_app import celery_app
from app.core.mongodb import mongodb_manager
import asyncio
import structlog

logger = structlog.get_logger(__name__)

async def initialize_connections():
    """Initialize MongoDB connection for Celery beat"""
    try:
        logger.info("Initializing MongoDB connection for Celery beat...")
        await mongodb_manager.connect()
        logger.info("MongoDB connection initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize MongoDB connection: {e}")

if __name__ == '__main__':
    # Initialize MongoDB connection before starting beat
    asyncio.run(initialize_connections())
    
    # Start the Celery beat scheduler
    celery_app.start([
        'beat',
        '--loglevel=info',
        '--pidfile=/app/celerybeat.pid',
        '--schedule=/app/celerybeat-schedule'
    ])
