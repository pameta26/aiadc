#!/usr/bin/env python3
"""
Enhance AI detection by updating scanner configurations and adding more comprehensive patterns
"""

import json
import os
import sys

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def enhance_scanner_config():
    """Enhance the scanner configuration with better AI detection patterns"""
    
    config_file = "config/scanner_config.json"
    
    # Read existing config
    with open(config_file, 'r') as f:
        config = json.load(f)
    
    # Enhanced AI frameworks for process scanner
    enhanced_ai_frameworks = {
        "tensorflow": {
            "patterns": [
                "tensorflow", "tf-", "tensorboard", "tflite", "tfx", "tensorflow-serving",
                "tf-serving", "tensorflow-gpu", "tf-gpu", "tensorflow-lite"
            ],
            "type": "ml_framework",
            "framework": "tensorflow"
        },
        "pytorch": {
            "patterns": [
                "pytorch", "torch", "torchserve", "torchscript", "torchvision", "torchaudio",
                "pytorch-lightning", "lightning", "torch-distributed", "torchx"
            ],
            "type": "ml_framework", 
            "framework": "pytorch"
        },
        "huggingface": {
            "patterns": [
                "transformers", "huggingface", "hf-", "tokenizers", "datasets", "accelerate",
                "diffusers", "safetensors", "hub", "inference", "text-generation-inference"
            ],
            "type": "nlp_framework",
            "framework": "huggingface"
        },
        "langchain": {
            "patterns": [
                "langchain", "lc-", "langgraph", "langsmith", "langserve", "langchain-community",
                "langchain-core", "langchain-experimental", "langchain-ai"
            ],
            "type": "agent_framework",
            "framework": "langchain"
        },
        "openai": {
            "patterns": [
                "openai", "gpt-", "dall-e", "whisper", "claude", "anthropic", "openai-python",
                "openai-cli", "openai-api", "gpt4", "gpt3", "chatgpt"
            ],
            "type": "api_client",
            "framework": "openai"
        },
        "jupyter": {
            "patterns": [
                "jupyter", "ipython", "notebook", "jupyterlab", "jupyterhub", "jupyter-server",
                "nbconvert", "ipykernel", "jupyter-client"
            ],
            "type": "development_environment",
            "framework": "jupyter"
        },
        "vscode": {
            "patterns": [
                "code", "vscode", "visual-studio-code", "code-server", "vscode-server",
                "python-extension", "jupyter-extension", "ai-extension"
            ],
            "type": "development_environment",
            "framework": "vscode"
        },
        "python_ai": {
            "patterns": [
                "python", "pip", "conda", "anaconda", "miniconda", "poetry", "pipenv",
                "virtualenv", "venv", "pyenv", "python3", "python2"
            ],
            "type": "development_environment",
            "framework": "python"
        },
        "docker_ai": {
            "patterns": [
                "docker", "docker-compose", "dockerfile", "container", "kubernetes", "k8s",
                "helm", "kubectl", "minikube", "kind", "k3s"
            ],
            "type": "containerization",
            "framework": "docker"
        },
        "mlflow": {
            "patterns": [
                "mlflow", "mlflow-server", "mlflow-tracking", "mlflow-models", "mlflow-projects"
            ],
            "type": "ml_platform",
            "framework": "mlflow"
        },
        "kubeflow": {
            "patterns": [
                "kubeflow", "kf-", "kubeflow-pipelines", "kfp", "katib", "kubeflow-fairing"
            ],
            "type": "ml_platform",
            "framework": "kubeflow"
        },
        "ray": {
            "patterns": [
                "ray", "ray-serve", "ray-tune", "ray-train", "ray-dashboard", "ray-cluster"
            ],
            "type": "ml_platform",
            "framework": "ray"
        },
        "dask": {
            "patterns": [
                "dask", "dask-worker", "dask-scheduler", "dask-cuda", "dask-ml"
            ],
            "type": "ml_platform",
            "framework": "dask"
        },
        "spark": {
            "patterns": [
                "spark", "pyspark", "spark-submit", "spark-shell", "spark-sql", "livy"
            ],
            "type": "ml_platform",
            "framework": "spark"
        },
        "fastapi_ai": {
            "patterns": [
                "fastapi", "uvicorn", "gunicorn", "starlette", "pydantic", "fastapi-ai"
            ],
            "type": "web_framework",
            "framework": "fastapi"
        },
        "flask_ai": {
            "patterns": [
                "flask", "werkzeug", "flask-ai", "flask-ml", "gunicorn"
            ],
            "type": "web_framework",
            "framework": "flask"
        },
        "django_ai": {
            "patterns": [
                "django", "django-admin", "django-ai", "django-ml", "manage.py"
            ],
            "type": "web_framework",
            "framework": "django"
        },
        "streamlit": {
            "patterns": [
                "streamlit", "streamlit-app", "streamlit-server", "streamlit-ai"
            ],
            "type": "web_framework",
            "framework": "streamlit"
        },
        "gradio": {
            "patterns": [
                "gradio", "gradio-app", "gradio-server", "gradio-interface"
            ],
            "type": "web_framework",
            "framework": "gradio"
        },
        "celery_ai": {
            "patterns": [
                "celery", "celery-worker", "celery-beat", "celery-flower", "celery-ai"
            ],
            "type": "task_queue",
            "framework": "celery"
        },
        "redis_ai": {
            "patterns": [
                "redis", "redis-server", "redis-cli", "redis-ai", "redis-ml"
            ],
            "type": "cache_database",
            "framework": "redis"
        },
        "postgresql_ai": {
            "patterns": [
                "postgres", "postgresql", "psql", "pg_", "postgres-ai", "postgres-ml"
            ],
            "type": "database",
            "framework": "postgresql"
        },
        "mongodb_ai": {
            "patterns": [
                "mongodb", "mongo", "mongod", "mongos", "mongo-ai", "mongo-ml"
            ],
            "type": "database",
            "framework": "mongodb"
        },
        "elasticsearch_ai": {
            "patterns": [
                "elasticsearch", "es-", "kibana", "logstash", "elastic-ai", "elastic-ml"
            ],
            "type": "search_engine",
            "framework": "elasticsearch"
        },
        "prometheus": {
            "patterns": [
                "prometheus", "prometheus-server", "prometheus-ai", "prometheus-ml"
            ],
            "type": "monitoring",
            "framework": "prometheus"
        },
        "grafana": {
            "patterns": [
                "grafana", "grafana-server", "grafana-ai", "grafana-ml"
            ],
            "type": "monitoring",
            "framework": "grafana"
        }
    }
    
    # Update the process scanner configuration
    if "process" in config:
        config["process"]["ai_frameworks"] = enhanced_ai_frameworks
        config["process"]["include_system_processes"] = True  # Include system processes
        config["process"]["min_memory_mb"] = 5  # Lower memory threshold
    
    # Enhanced port patterns for common AI services
    enhanced_port_patterns = {
        "jupyter": [8888, 8889, 8890],
        "tensorboard": [6006, 6007],
        "mlflow": [5000, 5001],
        "gradio": [7860, 7861],
        "streamlit": [8501, 8502],
        "fastapi": [8000, 8001, 8005],
        "flask": [5000, 5001],
        "django": [8000, 8001],
        "redis": [6379, 6380],
        "postgresql": [5432, 5433],
        "mongodb": [27017, 27018],
        "elasticsearch": [9200, 9201],
        "prometheus": [9090, 9091],
        "grafana": [3000, 3001],
        "kibana": [5601, 5602],
        "ray": [8265, 8266],
        "kubeflow": [8080, 8081],
        "spark": [4040, 4041, 8080, 8081],
        "dask": [8787, 8788],
        "celery": [5555, 5556],
        "flower": [5555, 5556]
    }
    
    # Update port scanner configuration
    if "port" in config:
        config["port"]["ai_ports"] = enhanced_port_patterns
        config["port"]["scan_timeout"] = 2  # Faster port scanning
        config["port"]["max_ports_per_scan"] = 1000  # Scan more ports
    
    # Enhanced environment variables for AI detection
    enhanced_env_patterns = {
        "openai": ["OPENAI_API_KEY", "OPENAI_API_BASE", "OPENAI_ORGANIZATION"],
        "anthropic": ["ANTHROPIC_API_KEY", "ANTHROPIC_API_BASE"],
        "huggingface": ["HUGGINGFACE_API_TOKEN", "HF_TOKEN", "HUGGINGFACE_HUB_TOKEN"],
        "google": ["GOOGLE_API_KEY", "GOOGLE_APPLICATION_CREDENTIALS"],
        "azure": ["AZURE_OPENAI_API_KEY", "AZURE_OPENAI_ENDPOINT"],
        "aws": ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_DEFAULT_REGION"],
        "tensorflow": ["TF_CONFIG", "TENSORFLOW_LOGGING_LEVEL"],
        "pytorch": ["TORCH_HOME", "PYTORCH_CUDA_ALLOC_CONF"],
        "jupyter": ["JUPYTER_CONFIG_DIR", "JUPYTER_DATA_DIR"],
        "mlflow": ["MLFLOW_TRACKING_URI", "MLFLOW_EXPERIMENT_NAME"],
        "ray": ["RAY_ADDRESS", "RAY_OBJECT_STORE_ALLOW_SLOW_STORAGE"],
        "dask": ["DASK_SCHEDULER_ADDRESS", "DASK_DISTRIBUTED"],
        "spark": ["SPARK_HOME", "SPARK_MASTER", "SPARK_DRIVER_MEMORY"],
        "kubeflow": ["KUBEFLOW_PIPELINES_ENDPOINT", "KUBEFLOW_NAMESPACE"],
        "docker": ["DOCKER_HOST", "DOCKER_TLS_VERIFY"],
        "kubernetes": ["KUBECONFIG", "KUBERNETES_SERVICE_HOST"],
        "redis": ["REDIS_URL", "REDIS_HOST", "REDIS_PORT"],
        "postgresql": ["DATABASE_URL", "POSTGRES_URL", "POSTGRES_HOST"],
        "mongodb": ["MONGODB_URL", "MONGO_URL", "MONGODB_URI"],
        "elasticsearch": ["ELASTICSEARCH_URL", "ES_URL", "ELASTICSEARCH_HOST"],
        "prometheus": ["PROMETHEUS_URL", "PROMETHEUS_HOST"],
        "grafana": ["GRAFANA_URL", "GRAFANA_HOST"],
        "celery": ["CELERY_BROKER_URL", "CELERY_RESULT_BACKEND"],
        "fastapi": ["FASTAPI_ENV", "FASTAPI_DEBUG"],
        "streamlit": ["STREAMLIT_SERVER_PORT", "STREAMLIT_SERVER_ADDRESS"],
        "gradio": ["GRADIO_SERVER_PORT", "GRADIO_SERVER_NAME"]
    }
    
    # Update environment scanner configuration
    if "environment" in config:
        config["environment"]["ai_env_vars"] = enhanced_env_patterns
        config["environment"]["scan_system_env"] = True
        config["environment"]["scan_dotfiles"] = True
        config["environment"]["dotfile_paths"] = [
            ".env", ".env.local", ".env.production", ".env.development",
            ".bashrc", ".zshrc", ".profile", ".bash_profile"
        ]
    
    # Enhanced HTTP log patterns
    enhanced_http_patterns = {
        "openai": [
            "/v1/chat/completions", "/v1/completions", "/v1/embeddings", "/v1/images/generations",
            "/v1/audio/transcriptions", "/v1/audio/translations", "/v1/fine-tunes", "/v1/models",
            "/v1/assistants", "/v1/threads", "/v1/runs", "/v1/files"
        ],
        "anthropic": [
            "/v1/messages", "/v1/complete", "/v1/claude", "/v1/stream"
        ],
        "huggingface": [
            "/models/", "/inference/", "/feature-extraction/", "/summarization/",
            "/question-answering/", "/text-generation/", "/fill-mask/", "/zero-shot-classification/",
            "/sentiment-analysis/", "/token-classification/", "/automatic-speech-recognition/"
        ],
        "azure_openai": [
            "/openai/deployments/", "/chat/completions", "/completions", "/embeddings",
            "/images/generations", "/audio/transcriptions"
        ],
        "google_ai": [
            "/v1beta/models/", "/v1/models/", "/generateContent", "/embedContent",
            "/generateText", "/embedText", "/classifyText"
        ],
        "aws_bedrock": [
            "/model/", "/invoke", "/invoke-model", "/bedrock/", "/foundation-models/"
        ],
        "cohere": [
            "/v1/generate", "/v1/embed", "/v1/classify", "/v1/summarize", "/v1/detect-language"
        ],
        "replicate": [
            "/v1/predictions", "/v1/models", "/v1/deployments"
        ],
        "together": [
            "/v1/chat/completions", "/v1/completions", "/v1/embeddings"
        ],
        "mistral": [
            "/v1/chat/completions", "/v1/completions", "/v1/embeddings"
        ],
        "groq": [
            "/v1/chat/completions", "/v1/completions", "/v1/embeddings"
        ]
    }
    
    # Update HTTP log scanner configuration
    if "http_log" in config:
        config["http_log"]["ai_patterns"] = enhanced_http_patterns
        config["http_log"]["additional_log_paths"] = [
            "/var/log/nginx/error.log",
            "/var/log/apache2/error.log", 
            "/var/log/httpd/error_log",
            "/var/log/access.log",
            "/var/log/error.log",
            "/var/log/syslog",
            "/var/log/messages",
            "/var/log/daemon.log"
        ]
    
    # Write updated config
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✓ Enhanced scanner configuration written to {config_file}")
    print(f"✓ Added {len(enhanced_ai_frameworks)} AI frameworks")
    print(f"✓ Added {len(enhanced_port_patterns)} port patterns")
    print(f"✓ Added {len(enhanced_env_patterns)} environment variable patterns")
    print(f"✓ Added {len(enhanced_http_patterns)} HTTP log patterns")

if __name__ == "__main__":
    enhance_scanner_config()
