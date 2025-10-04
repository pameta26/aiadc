#!/usr/bin/env python3
"""
Fix MongoDB configuration by completely replacing the health_check section
"""

import requests
import json

def fix_mongodb_config():
    """Fix MongoDB configuration by replacing the entire health_check section"""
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
            
        # Create a completely clean health_check configuration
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
            'ai_health_endpoints': health_check.get('ai_health_endpoints', {
                'tensorflow_serving': ['/v1/models', '/v1/models/{model_name}', '/v1/models/{model_name}/metadata'],
                'mlflow': ['/api/2.0/mlflow/experiments/list', '/api/2.0/mlflow/registered-models/list', '/health'],
                'triton': ['/v2/health/ready', '/v2/health/live', '/v2/models'],
                'gradio': ['/health', '/api/health', '/'],
                'streamlit': ['/healthz', '/_stcore/health', '/'],
                'fastapi': ['/health', '/docs', '/openapi.json'],
                'flask': ['/health', '/status', '/'],
                'jupyter': ['/api', '/api/status', '/'],
                'tensorboard': ['/health', '/data/logdir', '/'],
                'celery_flower': ['/health', '/api/health', '/'],
                'ray_dashboard': ['/-/healthz', '/api/serve/deployments', '/'],
                'dask_dashboard': ['/health', '/api/status', '/'],
                'prometheus': ['/-/healthy', '/api/v1/query', '/'],
                'grafana': ['/api/health', '/api/status', '/'],
                'elasticsearch': ['/_cluster/health', '/_nodes/stats', '/'],
                'kibana': ['/api/status', '/api/health', '/'],
                'redis': ['/ping', '/info', '/'],
                'rabbitmq': ['/api/overview', '/api/healthchecks/node', '/'],
                'kafka': ['/health', '/metrics', '/'],
                'mongodb': ['/', '/admin', '/'],
                'postgresql': ['/', '/health', '/'],
                'mysql': ['/', '/health', '/'],
                'neo4j': ['/', '/db/data/', '/']
            })
        }
        
        print(f"\nClean health_check fields:")
        for key in clean_health_check.keys():
            print(f"  - {key}: {type(clean_health_check[key])}")
            
        # Update the configuration with the clean health_check
        print("\nUpdating configuration with clean health_check...")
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
            print("✅ Successfully updated configuration with clean health_check")
            
            # Verify the update
            print("\nVerifying the update...")
            verify_response = requests.get("http://localhost:8005/api/v1/config/", timeout=10)
            if verify_response.status_code == 200:
                verify_data = verify_response.json()
                verify_health_check = verify_data['config']['health_check']
                print("Updated health_check fields:")
                for key in verify_health_check.keys():
                    print(f"  - {key}: {type(verify_health_check[key])}")
                
                if 'ai_specific_endpoints' not in verify_health_check:
                    print("✅ ai_specific_endpoints field successfully removed")
                    return True
                else:
                    print("❌ ai_specific_endpoints field still exists")
                    return False
            else:
                print(f"❌ Failed to verify update: {verify_response.status_code}")
                return False
        else:
            print(f"❌ Failed to update configuration: {update_response.status_code}")
            print(f"Response: {update_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Fixing MongoDB configuration with clean health_check...")
    success = fix_mongodb_config()
    if success:
        print("\n🎉 MongoDB configuration fix completed successfully!")
        print("You can now add AI providers without validation errors.")
    else:
        print("\n❌ MongoDB configuration fix failed!")
