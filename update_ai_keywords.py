#!/usr/bin/env python3
"""
Update AI Keywords in MongoDB system_config collection
This script updates the scanner configurations with comprehensive AI-related keywords,
including standard environment variables used by LLM providers and AI frameworks.
"""

import sys
import os
sys.path.append('/Users/mannatsaini/Desktop/Code/aadc/backend')

from app.core.mongodb import mongodb_manager
from app.core.config import settings
from datetime import datetime, timezone

def update_ai_keywords():
    """Update AI keywords in MongoDB system_config collection"""
    
    # Comprehensive AI keywords and patterns
    ai_config = {
        "http_log": {
            "ai_patterns": {
                # OpenAI patterns
                "openai": [
                    r'/v1/chat/completions',
                    r'/v1/completions', 
                    r'/v1/embeddings',
                    r'/v1/images/generations',
                    r'/v1/audio/transcriptions',
                    r'/v1/audio/translations',
                    r'/v1/fine-tunes',
                    r'/v1/models',
                    r'/v1/assistants',
                    r'/v1/threads',
                    r'/v1/runs',
                    r'/v1/files',
                    r'/v1/batches'
                ],
                # Anthropic patterns
                "anthropic": [
                    r'/v1/messages',
                    r'/v1/complete',
                    r'/v1/claude',
                    r'/v1/stream',
                    r'/v1/tools'
                ],
                # Google AI/Gemini patterns
                "google_ai": [
                    r'/v1beta/models/',
                    r'/v1/models/',
                    r'/generateContent',
                    r'/embedContent',
                    r'/streamGenerateContent',
                    r'/countTokens',
                    r'/v1beta/files/',
                    r'/v1beta/tunedModels/'
                ],
                # Hugging Face patterns
                "huggingface": [
                    r'/models/',
                    r'/inference/',
                    r'/feature-extraction/',
                    r'/summarization/',
                    r'/question-answering/',
                    r'/text-generation/',
                    r'/fill-mask/',
                    r'/zero-shot-classification/',
                    r'/sentiment-analysis/',
                    r'/text-classification/',
                    r'/token-classification/',
                    r'/translation/',
                    r'/conversational/',
                    r'/image-classification/',
                    r'/object-detection/',
                    r'/image-segmentation/',
                    r'/automatic-speech-recognition/',
                    r'/audio-classification/',
                    r'/text-to-speech/',
                    r'/text-to-audio/'
                ],
                # Azure OpenAI patterns
                "azure_openai": [
                    r'/openai/deployments/',
                    r'/chat/completions',
                    r'/completions',
                    r'/embeddings',
                    r'/images/generations',
                    r'/audio/transcriptions',
                    r'/audio/translations'
                ],
                # AWS Bedrock patterns
                "aws_bedrock": [
                    r'/model/',
                    r'/invoke',
                    r'/invokeModel',
                    r'/invokeModelWithResponseStream',
                    r'/getFoundationModel',
                    r'/listFoundationModels'
                ],
                # Cohere patterns
                "cohere": [
                    r'/v1/generate',
                    r'/v1/embed',
                    r'/v1/classify',
                    r'/v1/summarize',
                    r'/v1/detect-language',
                    r'/v1/tokenize',
                    r'/v1/detokenize'
                ],
                # Replicate patterns
                "replicate": [
                    r'/v1/predictions',
                    r'/models/',
                    r'/deployments/',
                    r'/v1/models/',
                    r'/v1/collections/'
                ],
                # LangChain patterns
                "langchain": [
                    r'/langchain/',
                    r'/langgraph/',
                    r'/langsmith/',
                    r'/chains/',
                    r'/agents/',
                    r'/tools/',
                    r'/memory/',
                    r'/prompts/'
                ],
                # N8N patterns
                "n8n": [
                    r'/n8n/',
                    r'/webhook/',
                    r'/workflow/',
                    r'/execution/',
                    r'/credentials/'
                ],
                # Zapier patterns
                "zapier": [
                    r'/zapier/',
                    r'/webhooks/',
                    r'/triggers/',
                    r'/actions/',
                    r'/searches/'
                ],
                # Custom AI patterns
                "custom": [
                    r'/predict',
                    r'/inference',
                    r'/model/',
                    r'/ai/',
                    r'/llm/',
                    r'/chat/',
                    r'/generate/',
                    r'/embed/',
                    r'/classify/',
                    r'/summarize/',
                    r'/translate/',
                    r'/analyze/',
                    r'/detect/',
                    r'/extract/',
                    r'/transform/',
                    r'/process/',
                    r'/ml/',
                    r'/nlp/',
                    r'/cv/',
                    r'/speech/',
                    r'/vision/',
                    r'/recommend/',
                    r'/search/',
                    r'/query/',
                    r'/vector/',
                    r'/embedding/',
                    r'/similarity/',
                    r'/cluster/',
                    r'/anomaly/',
                    r'/forecast/',
                    r'/optimize/'
                ]
            }
        },
        "environment": {
            "ai_env_patterns": {
                # OpenAI environment variables
                "openai": {
                    "patterns": [
                        "OPENAI_API_KEY",
                        "OPENAI_API_BASE", 
                        "OPENAI_ORGANIZATION",
                        "OPENAI_PROJECT",
                        "OPENAI_MODEL",
                        "OPENAI_DEFAULT_MODEL",
                        "OPENAI_API_VERSION",
                        "OPENAI_DEPLOYMENT_NAME",
                        "OPENAI_ENGINE",
                        "OPENAI_ENDPOINT",
                        "OPENAI_RESOURCE_GROUP",
                        "OPENAI_SUBSCRIPTION_ID"
                    ],
                    "type": "api_client",
                    "framework": "openai"
                },
                # Anthropic environment variables
                "anthropic": {
                    "patterns": [
                        "ANTHROPIC_API_KEY",
                        "ANTHROPIC_API_URL",
                        "ANTHROPIC_MODEL",
                        "ANTHROPIC_DEFAULT_MODEL",
                        "ANTHROPIC_VERSION"
                    ],
                    "type": "api_client",
                    "framework": "anthropic"
                },
                # Google AI environment variables
                "google_ai": {
                    "patterns": [
                        "GOOGLE_API_KEY",
                        "GOOGLE_APPLICATION_CREDENTIALS",
                        "GOOGLE_CLOUD_PROJECT",
                        "GOOGLE_AI_STUDIO_API_KEY",
                        "GEMINI_API_KEY",
                        "GOOGLE_AI_MODEL",
                        "GOOGLE_AI_DEFAULT_MODEL"
                    ],
                    "type": "api_client",
                    "framework": "google_ai"
                },
                # Hugging Face environment variables
                "huggingface": {
                    "patterns": [
                        "HUGGINGFACE_API_KEY",
                        "HUGGINGFACE_TOKEN",
                        "HF_TOKEN",
                        "HUGGINGFACE_HUB_TOKEN",
                        "HUGGINGFACE_MODEL",
                        "HUGGINGFACE_DEFAULT_MODEL",
                        "HUGGINGFACE_CACHE_DIR",
                        "HF_HOME",
                        "HF_DATASETS_CACHE",
                        "HF_METRICS_CACHE",
                        "HF_MODULES_CACHE"
                    ],
                    "type": "nlp_framework",
                    "framework": "huggingface"
                },
                # Azure OpenAI environment variables
                "azure_openai": {
                    "patterns": [
                        "AZURE_OPENAI_API_KEY",
                        "AZURE_OPENAI_ENDPOINT",
                        "AZURE_OPENAI_API_VERSION",
                        "AZURE_OPENAI_DEPLOYMENT_NAME",
                        "AZURE_OPENAI_MODEL",
                        "AZURE_OPENAI_RESOURCE_GROUP",
                        "AZURE_OPENAI_SUBSCRIPTION_ID",
                        "AZURE_OPENAI_TENANT_ID",
                        "AZURE_OPENAI_CLIENT_ID",
                        "AZURE_OPENAI_CLIENT_SECRET"
                    ],
                    "type": "api_client",
                    "framework": "azure_openai"
                },
                # AWS Bedrock environment variables
                "aws_bedrock": {
                    "patterns": [
                        "AWS_ACCESS_KEY_ID",
                        "AWS_SECRET_ACCESS_KEY",
                        "AWS_SESSION_TOKEN",
                        "AWS_REGION",
                        "AWS_DEFAULT_REGION",
                        "BEDROCK_MODEL_ID",
                        "BEDROCK_DEFAULT_MODEL",
                        "BEDROCK_ENDPOINT_URL"
                    ],
                    "type": "api_client",
                    "framework": "aws_bedrock"
                },
                # Cohere environment variables
                "cohere": {
                    "patterns": [
                        "COHERE_API_KEY",
                        "COHERE_API_URL",
                        "COHERE_MODEL",
                        "COHERE_DEFAULT_MODEL"
                    ],
                    "type": "api_client",
                    "framework": "cohere"
                },
                # LangChain environment variables
                "langchain": {
                    "patterns": [
                        "LANGCHAIN_API_KEY",
                        "LANGCHAIN_API_URL",
                        "LANGCHAIN_TRACING_V2",
                        "LANGCHAIN_ENDPOINT",
                        "LANGCHAIN_PROJECT",
                        "LANGCHAIN_DEBUG",
                        "LANGCHAIN_VERBOSE",
                        "LANGCHAIN_CALLBACKS",
                        "LANGCHAIN_METADATA"
                    ],
                    "type": "agent_framework",
                    "framework": "langchain"
                },
                # Langfuse environment variables
                "langfuse": {
                    "patterns": [
                        "LANGFUSE_PUBLIC_KEY",
                        "LANGFUSE_SECRET_KEY",
                        "LANGFUSE_HOST",
                        "LANGFUSE_URL",
                        "LANGFUSE_PROJECT_ID"
                    ],
                    "type": "agent_framework",
                    "framework": "langfuse"
                },
                # N8N environment variables
                "n8n": {
                    "patterns": [
                        "N8N_API_KEY",
                        "N8N_WEBHOOK_URL",
                        "N8N_BASE_URL",
                        "N8N_USER_MANAGEMENT_JWT_SECRET",
                        "N8N_ENCRYPTION_KEY",
                        "N8N_DEFAULT_LOCALE",
                        "N8N_DIAGNOSTICS_ENABLED"
                    ],
                    "type": "workflow_automation",
                    "framework": "n8n"
                },
                # Zapier environment variables
                "zapier": {
                    "patterns": [
                        "ZAPIER_API_KEY",
                        "ZAPIER_WEBHOOK_URL",
                        "ZAPIER_BASE_URL",
                        "ZAPIER_CLIENT_ID",
                        "ZAPIER_CLIENT_SECRET"
                    ],
                    "type": "workflow_automation",
                    "framework": "zapier"
                },
                # General AI environment variables
                "general_ai": {
                    "patterns": [
                        "AI_API_KEY",
                        "AI_MODEL",
                        "AI_DEFAULT_MODEL",
                        "AI_ENDPOINT",
                        "AI_BASE_URL",
                        "AI_ORGANIZATION",
                        "AI_PROJECT",
                        "ML_MODEL",
                        "ML_API_KEY",
                        "ML_ENDPOINT",
                        "NLP_API_KEY",
                        "NLP_MODEL",
                        "CV_API_KEY",
                        "CV_MODEL",
                        "SPEECH_API_KEY",
                        "SPEECH_MODEL",
                        "EMBEDDING_API_KEY",
                        "EMBEDDING_MODEL",
                        "VECTOR_DB_URL",
                        "VECTOR_DB_API_KEY",
                        "PINEONE_API_KEY",
                        "WEAVIATE_URL",
                        "WEAVIATE_API_KEY",
                        "CHROMA_URL",
                        "QDRANT_URL",
                        "QDRANT_API_KEY",
                        "MILVUS_URL",
                        "MILVUS_TOKEN"
                    ],
                    "type": "general_ai",
                    "framework": "general_ai"
                }
            }
        },
        "process": {
            "ai_frameworks": {
                # Machine Learning Frameworks
                "tensorflow": {
                    "patterns": ["tensorflow", "tf-", "tensorboard", "tflite", "tfjs", "tensorflow-serving"],
                    "type": "ml_framework",
                    "framework": "tensorflow"
                },
                "pytorch": {
                    "patterns": ["pytorch", "torch", "torchserve", "torchscript", "torchvision", "torchaudio"],
                    "type": "ml_framework", 
                    "framework": "pytorch"
                },
                "scikit-learn": {
                    "patterns": ["sklearn", "scikit-learn", "sklearn-"],
                    "type": "ml_framework",
                    "framework": "scikit-learn"
                },
                "xgboost": {
                    "patterns": ["xgboost", "xgb-"],
                    "type": "ml_framework",
                    "framework": "xgboost"
                },
                "lightgbm": {
                    "patterns": ["lightgbm", "lgb-"],
                    "type": "ml_framework",
                    "framework": "lightgbm"
                },
                "catboost": {
                    "patterns": ["catboost", "catboost-"],
                    "type": "ml_framework",
                    "framework": "catboost"
                },
                # NLP Frameworks
                "huggingface": {
                    "patterns": ["transformers", "huggingface", "hf-", "tokenizers", "datasets", "accelerate", "diffusers"],
                    "type": "nlp_framework",
                    "framework": "huggingface"
                },
                "spacy": {
                    "patterns": ["spacy", "spacy-"],
                    "type": "nlp_framework",
                    "framework": "spacy"
                },
                "nltk": {
                    "patterns": ["nltk", "nltk-"],
                    "type": "nlp_framework",
                    "framework": "nltk"
                },
                "gensim": {
                    "patterns": ["gensim", "gensim-"],
                    "type": "nlp_framework",
                    "framework": "gensim"
                },
                # AI Agent Frameworks
                "langchain": {
                    "patterns": ["langchain", "lc-", "langgraph", "langsmith", "langchain-"],
                    "type": "agent_framework",
                    "framework": "langchain"
                },
                "langfuse": {
                    "patterns": ["langfuse", "langfuse-"],
                    "type": "agent_framework",
                    "framework": "langfuse"
                },
                "crewai": {
                    "patterns": ["crewai", "crew-ai"],
                    "type": "agent_framework",
                    "framework": "crewai"
                },
                "autogen": {
                    "patterns": ["autogen", "pyautogen"],
                    "type": "agent_framework",
                    "framework": "autogen"
                },
                "semantic-kernel": {
                    "patterns": ["semantic-kernel", "semantic_kernel"],
                    "type": "agent_framework",
                    "framework": "semantic-kernel"
                },
                # API Clients
                "openai": {
                    "patterns": ["openai", "gpt-", "dall-e", "whisper", "tiktoken"],
                    "type": "api_client",
                    "framework": "openai"
                },
                "anthropic": {
                    "patterns": ["anthropic", "claude", "bedrock"],
                    "type": "api_client",
                    "framework": "anthropic"
                },
                "google-ai": {
                    "patterns": ["google-ai", "gemini", "palm", "vertex-ai"],
                    "type": "api_client",
                    "framework": "google-ai"
                },
                "cohere": {
                    "patterns": ["cohere", "cohere-"],
                    "type": "api_client",
                    "framework": "cohere"
                },
                # UI Frameworks
                "gradio": {
                    "patterns": ["gradio", "gradio-app"],
                    "type": "ui_framework",
                    "framework": "gradio"
                },
                "streamlit": {
                    "patterns": ["streamlit", "streamlit-app"],
                    "type": "ui_framework",
                    "framework": "streamlit"
                },
                "dash": {
                    "patterns": ["dash", "plotly-dash"],
                    "type": "ui_framework",
                    "framework": "dash"
                },
                "jupyter": {
                    "patterns": ["jupyter", "jupyterlab", "jupyter-notebook", "ipython"],
                    "type": "development",
                    "framework": "jupyter"
                },
                # Workflow Automation
                "n8n": {
                    "patterns": ["n8n", "n8n-"],
                    "type": "workflow_automation",
                    "framework": "n8n"
                },
                "zapier": {
                    "patterns": ["zapier", "zapier-"],
                    "type": "workflow_automation",
                    "framework": "zapier"
                },
                "airflow": {
                    "patterns": ["airflow", "apache-airflow"],
                    "type": "workflow_engine",
                    "framework": "airflow"
                },
                "prefect": {
                    "patterns": ["prefect", "prefect-"],
                    "type": "workflow_engine",
                    "framework": "prefect"
                },
                # Vector Databases
                "pinecone": {
                    "patterns": ["pinecone", "pinecone-"],
                    "type": "vector_db",
                    "framework": "pinecone"
                },
                "weaviate": {
                    "patterns": ["weaviate", "weaviate-"],
                    "type": "vector_db",
                    "framework": "weaviate"
                },
                "chroma": {
                    "patterns": ["chroma", "chromadb"],
                    "type": "vector_db",
                    "framework": "chroma"
                },
                "qdrant": {
                    "patterns": ["qdrant", "qdrant-"],
                    "type": "vector_db",
                    "framework": "qdrant"
                },
                "milvus": {
                    "patterns": ["milvus", "milvus-"],
                    "type": "vector_db",
                    "framework": "milvus"
                },
                # Web Frameworks
                "fastapi": {
                    "patterns": ["fastapi", "uvicorn", "gunicorn"],
                    "type": "web_framework",
                    "framework": "fastapi"
                },
                "flask": {
                    "patterns": ["flask", "werkzeug"],
                    "type": "web_framework",
                    "framework": "flask"
                },
                "django": {
                    "patterns": ["django", "django-"],
                    "type": "web_framework",
                    "framework": "django"
                },
                # Model Serving
                "mlflow": {
                    "patterns": ["mlflow", "mlflow-"],
                    "type": "ml_platform",
                    "framework": "mlflow"
                },
                "kubeflow": {
                    "patterns": ["kubeflow", "kubeflow-"],
                    "type": "ml_platform",
                    "framework": "kubeflow"
                },
                "bentoml": {
                    "patterns": ["bentoml", "bento-"],
                    "type": "model_serving",
                    "framework": "bentoml"
                },
                "torchserve": {
                    "patterns": ["torchserve", "torch-serve"],
                    "type": "model_serving",
                    "framework": "torchserve"
                },
                "triton": {
                    "patterns": ["triton", "triton-inference"],
                    "type": "model_serving",
                    "framework": "triton"
                }
            }
        }
    }
    
    try:
        # Connect to MongoDB
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_system_config)
        
        # Get current configuration
        current_config = collection.find_one({"config_type": "scanner_config"})
        
        if current_config and current_config.get("config_data"):
            # Update existing configuration
            config_data = current_config["config_data"]
            
            # Update AI patterns
            if "http_log" in config_data:
                config_data["http_log"]["ai_patterns"] = ai_config["http_log"]["ai_patterns"]
            
            if "environment" in config_data:
                config_data["environment"]["ai_env_patterns"] = ai_config["environment"]["ai_env_patterns"]
            
            if "process" in config_data:
                config_data["process"]["ai_frameworks"] = ai_config["process"]["ai_frameworks"]
            
            # Update the document
            result = collection.replace_one(
                {"config_type": "scanner_config"},
                {
                    **current_config,
                    "config_data": config_data,
                    "updated_at": datetime.now(timezone.utc)
                }
            )
            
            print(f"✅ Updated existing configuration. Modified: {result.modified_count}")
            
        else:
            # Create new configuration
            config_document = {
                "config_type": "scanner_config",
                "config_data": ai_config,
                "version": "1.0.0",
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
            
            result = collection.insert_one(config_document)
            print(f"✅ Created new configuration. Inserted ID: {result.inserted_id}")
        
        print("\n🎯 AI Keywords Updated Successfully!")
        print("📊 Updated patterns include:")
        print("   • HTTP API patterns for OpenAI, Anthropic, Google AI, Hugging Face, etc.")
        print("   • Environment variables for all major LLM providers")
        print("   • Process patterns for ML frameworks, agent frameworks, and AI tools")
        print("   • Support for LangChain, Langfuse, N8N, Zapier, and other AI platforms")
        
    except Exception as e:
        print(f"❌ Error updating AI keywords: {e}")
        return False
    
    return True

if __name__ == "__main__":
    update_ai_keywords()
