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
    
    # Add AI stack config to service_paths section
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
        ],
        'agent_types': [
            'ai_agent', 'ai_service', 'ai_tool', 'ai_component', 'ai_framework',
            'ml_service', 'ml_platform', 'model_serving', 'ai_model_service', 
            'ai_framework_service', 'ai_config_service', 'nlp_framework', 'ml_framework',
            'ai_ui_framework', 'ai_development_environment', 'ai_workflow_engine',
            'ai_api_client', 'ai_compressed_file', 'ai_archive'
        ],
        'model_types': [
            'model', 'ai_model', 'llm_model', 'embedding_model', 'ml_model',
            'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx', 'safetensors',
            'language_model', 'text_model', 'generative_model', 'transformer_model',
            'neural_network', 'deep_learning_model', 'inference_model'
        ],
        'ai_model_indicators': [
            'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx',
            'safetensors', 'model', 'inference', 'embedding', 'llm', 'gpt',
            'bert', 'roberta', 'distilbert', 't5', 'whisper', 'stable-diffusion',
            'dall-e', 'claude', 'gemini', 'llama', 'falcon', 'mistral'
        ]
    }
    
    # Update the service_paths config to include ai_stack
    result = system_config_collection.update_one(
        {'config_type': 'scanner_config'},
        {'$set': {'config_data.service_paths.ai_stack': ai_stack_config, 'updated_at': datetime.now(timezone.utc)}},
        upsert=True
    )
    print(f'Updated service_paths config with AI stack: {result.modified_count} documents modified')
    print(f'AI stack config added to service_paths section')
else:
    print('No system config found')
