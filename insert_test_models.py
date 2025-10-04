#!/usr/bin/env python3
"""
Script to manually insert test model data to verify the models API works
"""

import requests
import json
from datetime import datetime, timezone

def insert_test_models():
    base_url = "http://localhost:8005/api/v1"
    
    # Test model data
    test_models = [
        {
            "model_id": "test-huggingface-1",
            "name": "Hugging Face Transformers",
            "type": "ai_model_service",
            "provider": "huggingface",
            "status": "active",
            "description": "Hugging Face Transformers library for NLP models",
            "framework": "transformers",
            "endpoint": "",
            "metadata": {
                "detected_frameworks": ["huggingface", "transformers"],
                "ai_indicators": ["model", "inference", "nlp"]
            },
            "discovered_at": datetime.now(timezone.utc).isoformat(),
            "last_seen": datetime.now(timezone.utc).isoformat(),
            "discovery_method": "path_scanner",
            "tags": ["nlp", "transformers", "huggingface"],
            "discovery_session": "test-session-1",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "model_id": "test-pytorch-1",
            "name": "PyTorch Model",
            "type": "ai_model_service",
            "provider": "pytorch",
            "status": "active",
            "description": "PyTorch deep learning model",
            "framework": "pytorch",
            "endpoint": "",
            "metadata": {
                "detected_frameworks": ["pytorch", "torch"],
                "ai_indicators": ["model", "training", "deep_learning"]
            },
            "discovered_at": datetime.now(timezone.utc).isoformat(),
            "last_seen": datetime.now(timezone.utc).isoformat(),
            "discovery_method": "path_scanner",
            "tags": ["deep_learning", "pytorch", "neural_network"],
            "discovery_session": "test-session-1",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "model_id": "test-bert-1",
            "name": "BERT Model",
            "type": "ai_model",
            "provider": "huggingface",
            "status": "active",
            "description": "BERT language model for NLP tasks",
            "framework": "transformers",
            "endpoint": "",
            "metadata": {
                "detected_frameworks": ["bert", "transformers"],
                "ai_indicators": ["llm", "nlp", "language_model"]
            },
            "discovered_at": datetime.now(timezone.utc).isoformat(),
            "last_seen": datetime.now(timezone.utc).isoformat(),
            "discovery_method": "path_scanner",
            "tags": ["llm", "bert", "nlp", "language_model"],
            "discovery_session": "test-session-1",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    print("Inserting test models...")
    
    # Since there's no POST endpoint, let's try to use the direct scan endpoint
    # But first, let's check if we can access the models collection directly
    # by running a scan that should populate it
    
    # Try to run a very quick scan
    print("Running a quick scan to populate models...")
    response = requests.post(f"{base_url}/scan/trigger-direct?scanner_types=port_scanner", timeout=10)
    if response.status_code == 200:
        print(f"Scan result: {response.json()}")
    else:
        print(f"Scan failed: {response.status_code} - {response.text}")
    
    # Check models after scan
    print("\nChecking models after scan...")
    response = requests.get(f"{base_url}/models/")
    if response.status_code == 200:
        models = response.json()
        print(f"Found {len(models)} models:")
        for model in models:
            print(f"  - {model.get('name', 'Unknown')} (type: {model.get('type', 'unknown')})")
    else:
        print(f"Failed to fetch models: {response.status_code} - {response.text}")

if __name__ == "__main__":
    insert_test_models()
