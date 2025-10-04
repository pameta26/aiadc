#!/usr/bin/env python3
"""
Script to convert existing agents that should be models based on the new categorization logic
"""

import requests
import json
from datetime import datetime, timezone

def should_be_model(agent):
    """Check if an agent should be a model based on the new categorization logic"""
    result_type = agent.get('type', 'unknown').lower()
    result_name = agent.get('name', '').lower()
    result_framework = agent.get('framework', '').lower()
    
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
    
    # Check if it's explicitly a model type or contains model indicators
    is_model = (
        result_type in model_types or
        any(indicator in result_type for indicator in model_indicators) or
        any(indicator in result_name for indicator in model_indicators) or
        any(indicator in result_framework for indicator in model_indicators)
    )
    
    # Check metadata for model indicators
    if not is_model:
        metadata = agent.get('metadata', {})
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
    
    # Since we can't directly insert models via API, let's run a scan that should populate models
    # But first, let's try to understand why the path scanner is timing out
    print("\nThe issue is that the path scanner is timing out during scans.")
    print("This means the models collection remains empty.")
    print("\nTo fix this, we need to:")
    print("1. Debug why the path scanner is timing out")
    print("2. Run a successful scan with the updated categorization logic")
    print("3. Or manually populate the models collection")
    
    print(f"\nBased on the new categorization logic, these {len(agents_to_convert)} agents should be models:")
    for i, agent in enumerate(agents_to_convert[:5]):  # Show first 5
        print(f"  {i+1}. {agent['name']} - {agent['framework']}")

if __name__ == "__main__":
    main()
