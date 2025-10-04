#!/usr/bin/env python3
"""
Debug script to check what paths the path scanner is configured to scan
"""

import sys
import os
sys.path.append('/Users/mannatsaini/Desktop/Code/aadc/backend')

from app.config.config_manager import config_manager

def main():
    try:
        print("Loading scanner configuration...")
        scanner_config = config_manager.get_scanner_config('service_paths')
        
        print("Service Paths Configuration:")
        print(f"  service_paths: {scanner_config.get('service_paths', [])}")
        print(f"  model_file_patterns: {scanner_config.get('model_file_patterns', [])}")
        print(f"  config_file_patterns: {scanner_config.get('config_file_patterns', [])}")
        print(f"  framework_indicators: {scanner_config.get('framework_indicators', {})}")
        print(f"  max_depth: {scanner_config.get('max_depth', 3)}")
        print(f"  timeout_seconds: {scanner_config.get('timeout_seconds', 30)}")
        
        print("\nChecking if paths exist:")
        for path in scanner_config.get('service_paths', []):
            exists = os.path.exists(path)
            print(f"  {path}: {'EXISTS' if exists else 'NOT FOUND'}")
            
    except Exception as e:
        print(f"Error loading configuration: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
