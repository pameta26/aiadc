#!/usr/bin/env python3
"""
Script to directly insert test model data into MongoDB to verify the models API works
"""

import sys
import os
sys.path.append('/Users/mannatsaini/Desktop/Code/aadc/backend')

from datetime import datetime, timezone
import uuid
from app.core.mongodb import mongodb_manager
from app.core.config import settings

def insert_test_models():
    """Insert test model data directly into MongoDB"""
    try:
        # Get the models collection
        models_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_models)
        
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
                    "ai_indicators": ["model", "inference", "nlp"],
                    "directory_path": "/Users/mannatsaini/Desktop/Code/elimentaryservices/huggingface"
                },
                "discovered_at": datetime.now(timezone.utc),
                "last_seen": datetime.now(timezone.utc),
                "discovery_method": "path_scanner",
                "tags": ["nlp", "transformers", "huggingface"],
                "discovery_session": "test-session-1",
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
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
                    "ai_indicators": ["model", "training", "deep_learning"],
                    "directory_path": "/Users/mannatsaini/Desktop/Code/elimentaryservices/pytorch"
                },
                "discovered_at": datetime.now(timezone.utc),
                "last_seen": datetime.now(timezone.utc),
                "discovery_method": "path_scanner",
                "tags": ["deep_learning", "pytorch", "neural_network"],
                "discovery_session": "test-session-1",
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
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
                    "ai_indicators": ["llm", "nlp", "language_model"],
                    "directory_path": "/Users/mannatsaini/Desktop/Code/elimentaryservices/bert"
                },
                "discovered_at": datetime.now(timezone.utc),
                "last_seen": datetime.now(timezone.utc),
                "discovery_method": "path_scanner",
                "tags": ["llm", "bert", "nlp", "language_model"],
                "discovery_session": "test-session-1",
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
        ]
        
        print("Inserting test models into MongoDB...")
        
        # Insert models
        for model in test_models:
            result = models_collection.update_one(
                {"model_id": model["model_id"]},
                {"$set": model},
                upsert=True
            )
            print(f"  - {model['name']}: {'Inserted' if result.upserted_id else 'Updated'}")
        
        print(f"\nSuccessfully inserted/updated {len(test_models)} test models!")
        
        # Verify by counting models
        count = models_collection.count_documents({})
        print(f"Total models in collection: {count}")
        
        return True
        
    except Exception as e:
        print(f"Error inserting test models: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = insert_test_models()
    if success:
        print("\nTest models inserted successfully!")
        print("You can now check the models API at: http://localhost:8005/api/v1/models/")
    else:
        print("\nFailed to insert test models.")
