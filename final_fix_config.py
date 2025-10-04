#!/usr/bin/env python3
"""
Final fix for configuration by explicitly removing ai_specific_endpoints
"""

import requests
import json

def final_fix_config():
    """Final fix by explicitly removing ai_specific_endpoints"""
    try:
        # Get current configuration
        print("1. Fetching current configuration...")
        response = requests.get("http://localhost:8005/api/v1/config/", timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Failed to fetch configuration: {response.status_code}")
            return False
            
        config_data = response.json()
        health_check = config_data['config']['health_check']
        
        print("Current health_check fields:")
        for key in health_check.keys():
            print(f"  - {key}: {type(health_check[key])}")
            
        # Create a clean health_check that explicitly excludes ai_specific_endpoints
        clean_health_check = {
            'target_hosts': health_check.get('target_hosts', ['localhost', '127.0.0.1']),
            'timeout': health_check.get('timeout', 3),
            'max_concurrent': health_check.get('max_concurrent', 20),
            'standard_endpoints': health_check.get('standard_endpoints', [
                '/health', '/status', '/ping', '/ready', '/live', '/alive',
                '/api/health', '/api/v1/health', '/api/status', '/api/v1/status',
                '/metrics', '/api/metrics', '/api/v1/metrics',
                '/docs', '/api/docs', '/swagger', '/openapi.json',
                '/api/openapi.json', '/api/v1/docs', '/'
            ]),
            'ai_health_endpoints': health_check.get('ai_health_endpoints', {})
        }
        
        # Explicitly set ai_specific_endpoints to None to remove it
        clean_health_check['ai_specific_endpoints'] = None
        
        print("\n2. Clean health_check configuration:")
        print(f"  - target_hosts: {clean_health_check['target_hosts']}")
        print(f"  - timeout: {clean_health_check['timeout']}")
        print(f"  - max_concurrent: {clean_health_check['max_concurrent']}")
        print(f"  - standard_endpoints: {len(clean_health_check['standard_endpoints'])} endpoints")
        print(f"  - ai_health_endpoints: {len(clean_health_check['ai_health_endpoints'])} providers")
        print(f"  - ai_specific_endpoints: {clean_health_check['ai_specific_endpoints']} (set to None to remove)")
        
        # Update the configuration
        print("\n3. Updating configuration...")
        update_response = requests.put(
            "http://localhost:8005/api/v1/config/",
            json={
                "updates": {
                    "health_check": clean_health_check
                }
            },
            timeout=30
        )
        
        print(f"Update response status: {update_response.status_code}")
        print(f"Update response: {update_response.text}")
        
        if update_response.status_code == 200:
            print("✅ Configuration update succeeded")
            
            # Verify the update
            print("\n4. Verifying update...")
            verify_response = requests.get("http://localhost:8005/api/v1/config/", timeout=10)
            if verify_response.status_code == 200:
                verify_data = verify_response.json()
                verify_health_check = verify_data['config']['health_check']
                
                print("Updated health_check fields:")
                for key in verify_health_check.keys():
                    print(f"  - {key}: {type(verify_health_check[key])}")
                
                if 'ai_specific_endpoints' not in verify_health_check:
                    print("✅ ai_specific_endpoints field successfully removed")
                    print("✅ Configuration is now clean and ready for AI provider additions")
                    return True
                else:
                    print("❌ ai_specific_endpoints field still exists")
                    print("The MongoDB update mechanism is not removing None fields")
                    return False
            else:
                print(f"❌ Failed to verify update: {verify_response.status_code}")
                return False
        else:
            print(f"❌ Configuration update failed: {update_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Final fix for configuration by explicitly removing ai_specific_endpoints...")
    success = final_fix_config()
    if success:
        print("\n🎉 Configuration final fix completed successfully!")
        print("You can now add AI providers without validation errors.")
    else:
        print("\n❌ Configuration final fix failed!")
        print("The issue is in the MongoDB update mechanism not handling None values properly.")
