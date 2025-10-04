#!/usr/bin/env python3
"""
Script to re-categorize existing agents that should be models
"""

import requests
import json
from typing import List, Dict, Any

# Updated categorization logic
agent_types = [
    'agent', 'http_api', 'process', 'ml_service', 'web_framework', 
    'monitoring', 'cache', 'api_client', 'nlp_framework', 'ml_framework',
    'ui_framework', 'development_environment', 'ml_platform', 'task_queue',
    'model_serving', 'distributed_framework', 'workflow_engine', 'coordination',
    'search_engine', 'database', 'message_queue', 'cloud_provider',
    'ai_service', 'fastapi_service', 'ai_agent', 'ai_tool', 'ai_component',
    'service', 'api', 'framework', 'tool', 'component', 'application'
]

# Model types (actual AI models, frameworks, and model services)
model_types = [
    'model', 'ai_model', 'llm_model', 'embedding_model', 'ml_model',
    'ai_model_service', 'model_service', 'huggingface', 'transformers',
    'tensorflow', 'pytorch', 'onnx', 'safetensors'
]

# AI framework and model service indicators
model_indicators = [
    'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx',
    'safetensors', 'model', 'inference', 'embedding', 'llm', 'gpt',
    'bert', 'roberta', 'distilbert', 't5', 'whisper', 'stable-diffusion',
    'dall-e', 'claude', 'gemini', 'llama', 'falcon', 'mistral'
]

def should_be_model(result: Dict[str, Any]) -> bool:
    """Check if a result should be categorized as a model"""
    result_type = result.get('type', 'unknown').lower()
    result_name = result.get('name', '').lower()
    result_framework = result.get('framework', '').lower()
    
    # Check if it's explicitly a model type or contains model indicators
    is_model = (
        result_type in model_types or
        any(indicator in result_type for indicator in model_indicators) or
        any(indicator in result_name for indicator in model_indicators) or
        any(indicator in result_framework for indicator in model_indicators)
    )
    
    # Check metadata for model indicators
    if not is_model:
        metadata = result.get('metadata', {})
        detected_frameworks = metadata.get('detected_frameworks', [])
        ai_indicators = metadata.get('ai_indicators', [])
        
        # Check if any detected frameworks or indicators suggest it's a model
        all_frameworks = detected_frameworks + ai_indicators
        is_model = any(
            any(indicator in str(fw).lower() for indicator in model_indicators)
            for fw in all_frameworks
        )
    
    return is_model

def main():
    base_url = "http://localhost:8005/api/v1"
    
    # Get all agents
    print("Fetching all agents...")
    response = requests.get(f"{base_url}/agents/?limit=1000")
    if response.status_code != 200:
        print(f"Failed to fetch agents: {response.status_code}")
        return
    
    agents = response.json()
    print(f"Found {len(agents)} agents")
    
    # Find agents that should be models
    agents_to_convert = []
    for agent in agents:
        if should_be_model(agent):
            agents_to_convert.append(agent)
    
    print(f"Found {len(agents_to_convert)} agents that should be models:")
    for agent in agents_to_convert:
        print(f"  - {agent['name']} (type: {agent['type']}, framework: {agent['framework']})")
        if 'metadata' in agent and 'detected_frameworks' in agent['metadata']:
            print(f"    Detected frameworks: {agent['metadata']['detected_frameworks']}")
    
    if not agents_to_convert:
        print("No agents need to be converted to models.")
        return
    
    # Convert agents to models
    print("\nConverting agents to models...")
    for agent in agents_to_convert:
        # Create model data
        model_data = {
            "model_id": agent.get("agent_id"),  # Use agent_id as model_id
            "name": agent.get("name", "Unknown Model"),
            "type": agent.get("type", "unknown"),
            "provider": agent.get("provider", "unknown"),
            "status": agent.get("status", "active"),
            "description": agent.get("description", ""),
            "endpoint": agent.get("endpoint", ""),
            "metadata": agent.get("metadata", {}),
            "discovered_at": agent.get("discovered_at"),
            "last_seen": agent.get("last_seen"),
            "discovery_method": agent.get("discovery_method", "path_scanner"),
            "tags": agent.get("tags", []),
            "discovery_session": agent.get("discovery_session", ""),
            "created_at": agent.get("created_at"),
            "updated_at": agent.get("updated_at")
        }
        
        # Post to models endpoint
        response = requests.post(f"{base_url}/models/", json=model_data)
        if response.status_code in [200, 201]:
            print(f"  ✓ Converted: {agent['name']}")
        else:
            print(f"  ✗ Failed to convert {agent['name']}: {response.status_code} - {response.text}")
    
    # Check models after conversion
    print("\nChecking models after conversion...")
    response = requests.get(f"{base_url}/models/?limit=100")
    if response.status_code == 200:
        models = response.json()
        print(f"Found {len(models)} models:")
        for model in models:
            print(f"  - {model['name']} (type: {model['type']}, framework: {model.get('framework', 'unknown')})")
    else:
        print(f"Failed to fetch models: {response.status_code}")

if __name__ == "__main__":
    main()
