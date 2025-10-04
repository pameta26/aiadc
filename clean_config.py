#!/usr/bin/env python3
"""
Clean up configuration using the backend API
"""

import requests
import json

def clean_config():
    """Clean up configuration by removing duplicate fields"""
    try:
        # First, get the current configuration
        print("Fetching current configuration...")
        response = requests.get("http://localhost:8005/api/v1/config/", timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Failed to fetch configuration: {response.status_code}")
            return False
            
        config_data = response.json()
        health_check = config_data['config']['health_check']
        
        print("Current health_check fields:")
        for key in health_check.keys():
            print(f"  - {key}: {type(health_check[key])}")
            
        # Check if ai_specific_endpoints exists
        if 'ai_specific_endpoints' in health_check:
            print(f"\nFound ai_specific_endpoints field - removing it...")
            
            # Create a clean health_check configuration without ai_specific_endpoints
            clean_health_check = {
                'target_hosts': health_check.get('target_hosts', ['localhost', '127.0.0.1']),
                'timeout': health_check.get('timeout', 3),
                'max_concurrent': health_check.get('max_concurrent', 20),
                'standard_endpoints': health_check.get('standard_endpoints', []),
                'ai_health_endpoints': health_check.get('ai_health_endpoints', {})
            }
            
            # Update the configuration
            print("Updating configuration...")
            update_response = requests.put(
                "http://localhost:8005/api/v1/config/",
                json={
                    "updates": {
                        "health_check": clean_health_check
                    }
                },
                timeout=30
            )
            
            if update_response.status_code == 200:
                print("✅ Successfully cleaned up configuration")
                return True
            else:
                print(f"❌ Failed to update configuration: {update_response.status_code}")
                print(f"Response: {update_response.text}")
                return False
        else:
            print("✅ No ai_specific_endpoints field found - configuration is clean")
            return True
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Cleaning up configuration duplicate fields...")
    success = clean_config()
    if success:
        print("\n🎉 Configuration cleanup completed successfully!")
        print("You can now add AI providers without validation errors.")
    else:
        print("\n❌ Configuration cleanup failed!")
