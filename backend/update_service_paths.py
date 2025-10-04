#!/usr/bin/env python3

import pymongo
from bson import ObjectId
from datetime import datetime, timezone

# Connect to MongoDB
client = pymongo.MongoClient('mongodb://admin:password@localhost:27017/')
db = client['ai_agent_discovery']

# Get the system config
system_config_collection = db['system_config']
config = system_config_collection.find_one({'config_type': 'scanner_config'})

if config:
    config_data = config.get('config_data', {})
    service_paths = config_data.get('service_paths', {})
    
    # Add current project directory to service paths
    current_paths = service_paths.get('service_paths', [])
    current_paths.append('/Users/mannatsaini/Desktop/Code/aadc/backend')
    current_paths.append('/Users/mannatsaini/Desktop/Code/aadc')
    
    # Update service paths
    result = system_config_collection.update_one(
        {'config_type': 'scanner_config'},
        {'$set': {'config_data.service_paths.service_paths': current_paths, 'updated_at': datetime.now(timezone.utc)}},
        upsert=True
    )
    print(f'Updated service paths: {result.modified_count} documents modified')
    print(f'New service paths: {current_paths[:5]}...')
else:
    print('No system config found')
