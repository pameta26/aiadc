#!/usr/bin/env python3
"""
Celery Flower Monitoring for AI Agent Discovery & Catalog
Run this script to start Flower for monitoring Celery tasks and workers
"""

import os
import sys
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent
sys.path.insert(0, str(app_dir))

from app.core.celery_app import celery_app

if __name__ == '__main__':
    # Start Flower using the Celery app directly
    import subprocess
    import sys
    
    # Use the correct flower command with proper arguments
    cmd = [
        sys.executable, '-m', 'flower',
        '--app=app.core.celery_app:celery_app',
        '--broker=redis://:redis_password@redis:6379/0',
        '--port=5555',
        '--basic_auth=admin:flower_password',
        '--address=0.0.0.0'
    ]
    
    try:
        print(f"Starting Flower with command: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error starting Flower: {e}")
        sys.exit(1)
