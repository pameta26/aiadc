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
    print('=== CHECKING AI STACK CONFIG ===')
    
    # Check if ai_stack exists
    ai_stack = config_data.get('ai_stack')
    if ai_stack:
        print('AI stack config found!')
        print(f'Infrastructure components: {len(ai_stack.get("infrastructure_components", []))}')
        print(f'AI ML frameworks: {len(ai_stack.get("ai_ml_frameworks", []))}')
    else:
        print('AI stack config NOT found!')
        print('Available keys:', list(config_data.keys()))
        
        # Let's add the AI stack config
        print('\nAdding AI stack config...')
        ai_stack_config = {
            'ai_ml_frameworks': [
                'tensorflow', 'pytorch', 'torch', 'keras', 'scikit-learn', 'sklearn',
                'huggingface', 'transformers', 'openai', 'anthropic', 'cohere', 'langchain',
                'streamlit', 'gradio', 'mlflow', 'wandb', 'onnx', 'safetensors',
                'jupyter', 'ipython', 'notebook', 'chroma', 'pinecone', 'weaviate'
            ],
            'infrastructure_components': [
                'mongodb', 'mongo', 'redis', 'postgresql', 'mysql', 'sqlite', 'elasticsearch',
                'kibana', 'logstash', 'beats', 'influxdb', 'prometheus', 'grafana',
                'celery', 'rabbitmq', 'kafka', 'pulsar', 'nats', 'zeromq', 'activemq',
                'nginx', 'apache', 'tomcat', 'jetty', 'undertow', 'gunicorn', 'uwsgi',
                'docker', 'kubernetes', 'k8s', 'helm', 'terraform', 'ansible', 'vagrant',
                'nodejs', 'npm', 'yarn', 'webpack', 'babel', 'eslint', 'prettier',
                'git', 'github', 'gitlab', 'bitbucket', 'jenkins', 'gitlab-ci'
            ]
        }
        
        # Update the config
        result = system_config_collection.update_one(
            {'config_type': 'scanner_config'},
            {'$set': {'config_data.ai_stack': ai_stack_config, 'updated_at': datetime.now(timezone.utc)}},
            upsert=True
        )
        print(f'Updated config: {result.modified_count} documents modified')
else:
    print('No system config found')
