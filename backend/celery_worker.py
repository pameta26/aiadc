#!/usr/bin/env python3
"""
Celery Worker for AI Agent Discovery & Catalog
Run this script to start a Celery worker process
"""

import os
import sys
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent
sys.path.insert(0, str(app_dir))

from app.core.celery_app import celery_app
from app.core.config import settings
from app.core.mongodb import mongodb_manager
import asyncio
import structlog

logger = structlog.get_logger(__name__)

async def initialize_connections():
    """Initialize MongoDB connection for Celery worker"""
    try:
        logger.info("Initializing MongoDB connection for Celery worker...")
        await mongodb_manager.connect()
        logger.info("MongoDB connection initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize MongoDB connection: {e}")

if __name__ == '__main__':
    # Initialize MongoDB connection before starting worker
    asyncio.run(initialize_connections())
    
    # Start the Celery worker
    celery_app.worker_main([
        'worker',
        '--loglevel=info',
        f'--pool={settings.celery_worker_pool}',
        f'--concurrency={settings.celery_worker_concurrency}',
        '--queues=default,discovery,scanners,maintenance',
        '--hostname=worker@%h'
    ])
