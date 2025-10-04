#!/usr/bin/env python3
"""
Clean slate configuration - create a completely new configuration without ai_specific_endpoints
"""

import requests
import json

def clean_slate_config():
    """Create a completely new configuration without ai_specific_endpoints"""
    try:
        # Create a completely new health_check configuration from scratch
        clean_health_check = {
            'target_hosts': ['localhost', '127.0.0.1'],
            'timeout': 3,
            'max_concurrent': 20,
            'standard_endpoints': [
                '/health', '/status', '/ping', '/ready', '/live', '/alive',
                '/api/health', '/api/v1/health', '/api/status', '/api/v1/status',
                '/metrics', '/api/metrics', '/api/v1/metrics',
                '/docs', '/api/docs', '/swagger', '/openapi.json',
                '/api/openapi.json', '/api/v1/docs', '/'
            ],
            'ai_health_endpoints': {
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
            }
        }
        
        print("Clean health_check configuration (no ai_specific_endpoints):")
        print(f"  - target_hosts: {clean_health_check['target_hosts']}")
        print(f"  - timeout: {clean_health_check['timeout']}")
        print(f"  - max_concurrent: {clean_health_check['max_concurrent']}")
        print(f"  - standard_endpoints: {len(clean_health_check['standard_endpoints'])} endpoints")
        print(f"  - ai_health_endpoints: {len(clean_health_check['ai_health_endpoints'])} providers")
        print(f"  - ai_specific_endpoints: NOT PRESENT (this is what we want)")
        
        # Update the configuration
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
        
        print(f"Update response status: {update_response.status_code}")
        print(f"Update response: {update_response.text}")
        
        if update_response.status_code == 200:
            print("✅ Configuration update succeeded")
            
            # Verify the update
            print("\nVerifying update...")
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
                    print("The _deep_update method is not removing the field properly")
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
    print("🔧 Clean slate configuration - creating new config without ai_specific_endpoints...")
    success = clean_slate_config()
    if success:
        print("\n🎉 Clean slate configuration completed successfully!")
        print("You can now add AI providers without validation errors.")
    else:
        print("\n❌ Clean slate configuration failed!")
        print("The issue is in the _deep_update method not removing fields properly.")
