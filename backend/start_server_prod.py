#!/usr/bin/env python3
"""
Production startup script for AADC Backend Server
This script can be used with PM2 to start the backend server in production
"""

import subprocess
import sys
import os

def main():
    """Start the uvicorn server for production"""
    try:
        # Change to the backend directory
        backend_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(backend_dir)
        
        # Start uvicorn server (no reload in production)
        cmd = [
            sys.executable, '-m', 'uvicorn',
            'app.main:app',
            '--host', '0.0.0.0',
            '--port', '8005',
            '--workers', '4'
        ]
        
        print(f"Starting AADC Backend Server (Production)...")
        print(f"Command: {' '.join(cmd)}")
        print(f"Working directory: {backend_dir}")
        
        # Run the server
        subprocess.run(cmd, check=True)
        
    except KeyboardInterrupt:
        print("\nShutting down AADC Backend Server...")
        sys.exit(0)
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
