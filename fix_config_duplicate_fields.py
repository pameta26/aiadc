#!/usr/bin/env python3
"""
Fix MongoDB configuration by removing duplicate ai_specific_endpoints field
"""

import os
import sys
from pymongo import MongoClient
from datetime import datetime

# MongoDB connection details
MONGO_URI = "mongodb+srv://mannatsaini:mannatsaini@cluster0.8qjqj.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
MONGO_DB_NAME = "aadc_db"

def fix_config_duplicate_fields():
    """Remove duplicate ai_specific_endpoints field from MongoDB configuration"""
    client = None
    try:
        print("Connecting to MongoDB...")
        client = MongoClient(MONGO_URI)
        db = client[MONGO_DB_NAME]
        collection = db['system_config']
        
        # Get current config
        print("Fetching current configuration...")
        config = collection.find_one({'config_type': 'scanner_config'})
        
        if not config or 'config_data' not in config:
            print("No configuration found in MongoDB")
            return False
            
        config_data = config['config_data']
        health_check = config_data.get('health_check', {})
        
        print("Current health_check fields:")
        for key in health_check.keys():
            print(f"  - {key}: {type(health_check[key])}")
            
        # Check if ai_specific_endpoints exists and needs to be removed
        if 'ai_specific_endpoints' in health_check:
            print(f"\nFound ai_specific_endpoints field - removing it...")
            print(f"ai_specific_endpoints content: {health_check['ai_specific_endpoints']}")
            
            # Remove the duplicate field
            del health_check['ai_specific_endpoints']
            
            # Update the configuration in MongoDB
            print("Updating configuration in MongoDB...")
            result = collection.update_one(
                {'config_type': 'scanner_config'},
                {
                    '$set': {
                        'config_data': config_data,
                        'updated_at': datetime.utcnow(),
                        'version': '1.0.0'
                    }
                }
            )
            
            if result.modified_count > 0:
                print("✅ Successfully removed ai_specific_endpoints field")
                print("✅ Configuration updated in MongoDB")
                return True
            else:
                print("❌ Failed to update configuration")
                return False
        else:
            print("✅ No ai_specific_endpoints field found - configuration is clean")
            return True
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        if client:
            client.close()

if __name__ == "__main__":
    print("🔧 Fixing MongoDB configuration duplicate fields...")
    success = fix_config_duplicate_fields()
    if success:
        print("\n🎉 Configuration fix completed successfully!")
        print("You can now add AI providers without validation errors.")
    else:
        print("\n❌ Configuration fix failed!")
        sys.exit(1)
