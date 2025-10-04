"""
Scanner Configuration Definitions
Centralized configuration for all scanner parameters
"""

from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field

class HTTPLogConfig(BaseModel):
    """HTTP Log Scanner Configuration"""
    log_paths: List[str] = Field(default=[
        "/var/log/nginx/access.log",
        "/var/log/apache2/access.log",
        "/var/log/httpd/access_log",
        "/var/log/access.log"
    ])
    max_lines_to_scan: int = Field(default=1000)
    ai_patterns: Dict[str, List[str]] = Field(default={
        'openai': [
            r'/v1/chat/completions',
            r'/v1/completions',
            r'/v1/embeddings',
            r'/v1/images/generations',
            r'/v1/audio/transcriptions',
            r'/v1/audio/translations',
            r'/v1/fine-tunes',
            r'/v1/models'
        ],
        'anthropic': [
            r'/v1/messages',
            r'/v1/complete',
            r'/v1/claude'
        ],
        'huggingface': [
            r'/models/',
            r'/inference/',
            r'/feature-extraction/',
            r'/summarization/',
            r'/question-answering/',
            r'/text-generation/',
            r'/fill-mask/',
            r'/zero-shot-classification/',
            r'/sentiment-analysis/'
        ],
        'azure_openai': [
            r'/openai/deployments/',
            r'/chat/completions',
            r'/completions',
            r'/embeddings'
        ],
        'google_ai': [
            r'/v1beta/models/',
            r'/v1/models/',
            r'/generateContent',
            r'/embedContent'
        ],
        'aws_bedrock': [
            r'/model/',
            r'/invoke',
            r'/invokeModel'
        ],
        'cohere': [
            r'/v1/generate',
            r'/v1/embed',
            r'/v1/classify'
        ],
        'replicate': [
            r'/v1/predictions',
            r'/models/',
            r'/deployments/'
        ],
        'custom': [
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
            r'/analyze/'
        ]
    })
    supported_log_formats: List[str] = Field(default=[
        'nginx_combined',
        'apache_combined',
        'apache_common',
        'json_log'
    ])

class ProcessScannerConfig(BaseModel):
    """Process Scanner Configuration"""
    include_system_processes: bool = Field(default=False)
    min_memory_mb: int = Field(default=10)
    ai_frameworks: Dict[str, Dict[str, Any]] = Field(default={
        'tensorflow': {
            'patterns': ['tensorflow', 'tf-', 'tensorboard', 'tflite'],
            'type': 'ml_framework',
            'framework': 'tensorflow'
        },
        'pytorch': {
            'patterns': ['pytorch', 'torch', 'torchserve', 'torchscript'],
            'type': 'ml_framework',
            'framework': 'pytorch'
        },
        'huggingface': {
            'patterns': ['transformers', 'huggingface', 'hf-', 'tokenizers'],
            'type': 'nlp_framework',
            'framework': 'huggingface'
        },
        'langchain': {
            'patterns': ['langchain', 'lc-', 'langgraph'],
            'type': 'agent_framework',
            'framework': 'langchain'
        },
        'openai': {
            'patterns': ['openai', 'gpt-', 'dall-e'],
            'type': 'api_client',
            'framework': 'openai'
        },
        'anthropic': {
            'patterns': ['anthropic', 'claude', 'bedrock'],
            'type': 'api_client',
            'framework': 'anthropic'
        },
        'gradio': {
            'patterns': ['gradio', 'gradio-app'],
            'type': 'ui_framework',
            'framework': 'gradio'
        },
        'streamlit': {
            'patterns': ['streamlit', 'streamlit-app'],
            'type': 'ui_framework',
            'framework': 'streamlit'
        },
        'fastapi': {
            'patterns': ['fastapi', 'uvicorn', 'gunicorn'],
            'type': 'web_framework',
            'framework': 'fastapi'
        },
        'flask': {
            'patterns': ['flask', 'werkzeug'],
            'type': 'web_framework',
            'framework': 'flask'
        },
        'jupyter': {
            'patterns': ['jupyter', 'ipython', 'notebook'],
            'type': 'development_environment',
            'framework': 'jupyter'
        },
        'mlflow': {
            'patterns': ['mlflow', 'mlflow-tracking'],
            'type': 'ml_platform',
            'framework': 'mlflow'
        },
        'celery': {
            'patterns': ['celery', 'celeryd', 'celerybeat'],
            'type': 'task_queue',
            'framework': 'celery'
        },
        'triton': {
            'patterns': ['triton', 'tritonserver'],
            'type': 'model_serving',
            'framework': 'triton'
        },
        'ray': {
            'patterns': ['ray', 'ray-serve'],
            'type': 'distributed_framework',
            'framework': 'ray'
        },
        'dask': {
            'patterns': ['dask', 'dask-worker'],
            'type': 'distributed_framework',
            'framework': 'dask'
        },
        'airflow': {
            'patterns': ['airflow', 'airflow-worker'],
            'type': 'workflow_engine',
            'framework': 'airflow'
        },
        'prefect': {
            'patterns': ['prefect', 'prefect-agent'],
            'type': 'workflow_engine',
            'framework': 'prefect'
        }
    })

class PortScannerConfig(BaseModel):
    """Port Scanner Configuration"""
    target_hosts: List[str] = Field(default=['localhost', '127.0.0.1'])
    ip_ranges: List[str] = Field(default=[], description="IP ranges to scan (e.g., '192.168.1.0/24', '10.0.0.1-10.0.0.100')")
    timeout: int = Field(default=2)
    max_concurrent: int = Field(default=50)
    ai_ports: Dict[str, Dict[str, str]] = Field(default={
        # Model Serving Frameworks
        "8501": {'service': 'tensorflow_serving', 'type': 'model_serving'},
        "8500": {'service': 'tensorflow_serving_grpc', 'type': 'model_serving'},
        "8081": {'service': 'triton_http', 'type': 'model_serving'},
        "8082": {'service': 'triton_grpc', 'type': 'model_serving'},
        "8083": {'service': 'triton_metrics', 'type': 'model_serving'},
        "8000": {'service': 'triton_management', 'type': 'model_serving'},
        "8001": {'service': 'triton_http_alt', 'type': 'model_serving'},
        "8002": {'service': 'triton_grpc_alt', 'type': 'model_serving'},
        
        # ML Platforms
        "8080": {'service': 'mlflow', 'type': 'ml_platform'},
        "5000": {'service': 'mlflow_alt', 'type': 'ml_platform'},
        "8084": {'service': 'mlflow_alt2', 'type': 'ml_platform'},
        
        # AI/ML Web Frameworks
        "7860": {'service': 'gradio', 'type': 'ui_framework'},
        7861: {'service': 'gradio_alt', 'type': 'ui_framework'},
        8000: {'service': 'fastapi', 'type': 'web_framework'},
        8001: {'service': 'fastapi_alt', 'type': 'web_framework'},
        5000: {'service': 'flask', 'type': 'web_framework'},
        5001: {'service': 'flask_alt', 'type': 'web_framework'},
        3000: {'service': 'nodejs', 'type': 'web_framework'},
        3001: {'service': 'nodejs_alt', 'type': 'web_framework'},
        8502: {'service': 'streamlit', 'type': 'ui_framework'},
        8503: {'service': 'streamlit_alt', 'type': 'ui_framework'},
        
        # Development Environments
        8888: {'service': 'jupyter', 'type': 'development'},
        8889: {'service': 'jupyter_lab', 'type': 'development'},
        8890: {'service': 'jupyter_lab_alt', 'type': 'development'},
        8891: {'service': 'jupyter_lab_alt2', 'type': 'development'},
        8887: {'service': 'jupyter_alt', 'type': 'development'},
        
        # Monitoring and Visualization
        9000: {'service': 'tensorboard', 'type': 'monitoring'},
        6006: {'service': 'tensorboard_alt', 'type': 'monitoring'},
        6007: {'service': 'tensorboard_alt2', 'type': 'monitoring'},
        5555: {'service': 'celery_flower', 'type': 'monitoring'},
        5556: {'service': 'celery_flower_alt', 'type': 'monitoring'},
        8085: {'service': 'ray_dashboard', 'type': 'monitoring'},
        8787: {'service': 'dask_dashboard', 'type': 'monitoring'},
        8788: {'service': 'dask_dashboard_alt', 'type': 'monitoring'},
        
        # Message Queues and Caching
        15672: {'service': 'rabbitmq', 'type': 'message_queue'},
        15673: {'service': 'rabbitmq_alt', 'type': 'message_queue'},
        6379: {'service': 'redis', 'type': 'cache'},
        6380: {'service': 'redis_alt', 'type': 'cache'},
        9092: {'service': 'kafka', 'type': 'message_queue'},
        9093: {'service': 'kafka_alt', 'type': 'message_queue'},
        
        # Search and Analytics
        9200: {'service': 'elasticsearch', 'type': 'search'},
        9201: {'service': 'elasticsearch_alt', 'type': 'search'},
        5601: {'service': 'kibana', 'type': 'monitoring'},
        5602: {'service': 'kibana_alt', 'type': 'monitoring'},
        
        # Metrics and Monitoring
        9090: {'service': 'prometheus', 'type': 'monitoring'},
        9091: {'service': 'prometheus_alt', 'type': 'monitoring'},
        3001: {'service': 'grafana', 'type': 'monitoring'},
        3002: {'service': 'grafana_alt', 'type': 'monitoring'},
        
        # Databases
        8086: {'service': 'influxdb', 'type': 'database'},
        8087: {'service': 'influxdb_alt', 'type': 'database'},
        5432: {'service': 'postgresql', 'type': 'database'},
        5433: {'service': 'postgresql_alt', 'type': 'database'},
        3306: {'service': 'mysql', 'type': 'database'},
        3307: {'service': 'mysql_alt', 'type': 'database'},
        27017: {'service': 'mongodb', 'type': 'database'},
        27018: {'service': 'mongodb_alt', 'type': 'database'},
        7687: {'service': 'neo4j', 'type': 'database'},
        7688: {'service': 'neo4j_alt', 'type': 'database'},
        
        # Coordination and Orchestration
        2181: {'service': 'zookeeper', 'type': 'coordination'},
        2182: {'service': 'zookeeper_alt', 'type': 'coordination'},
        8080: {'service': 'airflow_webserver', 'type': 'workflow_engine'},
        8081: {'service': 'airflow_webserver_alt', 'type': 'workflow_engine'},
        4200: {'service': 'prefect_ui', 'type': 'workflow_engine'},
        4201: {'service': 'prefect_ui_alt', 'type': 'workflow_engine'},
        
        # AI/ML Specific Services
        8001: {'service': 'huggingface_hub', 'type': 'ml_service'},
        8002: {'service': 'transformers_serving', 'type': 'ml_service'},
        8003: {'service': 'onnx_runtime', 'type': 'ml_service'},
        8004: {'service': 'torchserve', 'type': 'ml_service'},
        8005: {'service': 'bentoml', 'type': 'ml_service'},
        8006: {'service': 'cortex', 'type': 'ml_service'},
        8007: {'service': 'sagemaker_endpoint', 'type': 'ml_service'},
        8008: {'service': 'vertex_ai_endpoint', 'type': 'ml_service'},
        
        # Standard Web Ports
        80: {'service': 'http', 'type': 'web'},
        443: {'service': 'https', 'type': 'web'},
        8080: {'service': 'http_alt', 'type': 'web'},
        8443: {'service': 'https_alt', 'type': 'web'},
        
        # gRPC Ports
        50051: {'service': 'grpc', 'type': 'rpc'},
        50052: {'service': 'grpc_alt', 'type': 'rpc'},
        50053: {'service': 'grpc_alt2', 'type': 'rpc'}
    })
    service_endpoints: List[str] = Field(default=[
        # Standard health check endpoints
        '/health',
        '/status',
        '/ping',
        '/ready',
        '/live',
        '/alive',
        '/api/health',
        '/api/v1/health',
        '/api/status',
        '/api/v1/status',
        
        # Model serving specific endpoints
        '/api/v1/models',
        '/models',
        '/v1/models',
        '/model/status',
        '/api/model/status',
        '/api/v1/model/status',
        
        # MLflow specific endpoints
        '/api/2.0/mlflow/experiments/list',
        '/api/2.0/mlflow/registered-models/list',
        '/api/2.0/mlflow/model-versions/list',
        
        # TensorFlow Serving specific endpoints
        '/v1/models',
        '/v1/models/{model_name}',
        '/v1/models/{model_name}/metadata',
        '/v1/models/{model_name}/stats',
        
        # Triton Inference Server endpoints
        '/v2/health/ready',
        '/v2/health/live',
        '/v2/models',
        '/v2/models/{model_name}',
        '/v2/models/{model_name}/ready',
        '/v2/models/{model_name}/stats',
        
        # KServe/Seldon Core endpoints
        '/v1/models',
        '/v1/models/{model_name}',
        '/v1/models/{model_name}/status',
        '/v1/models/{model_name}/metadata',
        
        # Ray Serve endpoints
        '/-/healthz',
        '/-/routes',
        '/api/serve/deployments',
        '/api/serve/applications',
        
        # Monitoring and metrics endpoints
        '/metrics',
        '/api/metrics',
        '/api/v1/metrics',
        '/prometheus/metrics',
        '/stats',
        '/api/stats',
        
        # Documentation endpoints
        '/docs',
        '/swagger',
        '/api/docs',
        '/api/v1/docs',
        '/openapi.json',
        '/api/openapi.json',
        
        # Root endpoints
        '/',
        '/api',
        '/api/v1',
        '/api/v2'
    ])

class EnvironmentScannerConfig(BaseModel):
    """Environment Scanner Configuration"""
    scan_system_env: bool = Field(default=True)
    scan_user_env: bool = Field(default=True)
    scan_docker_env: bool = Field(default=True)
    env_file_paths: List[str] = Field(default=[
        '.env',
        '.env.local',
        '.env.production',
        '.env.development',
        '.env.staging'
    ])
    ai_env_patterns: Dict[str, Dict[str, Any]] = Field(default={
        'openai': {
            'patterns': [
                'OPENAI_API_KEY',
                'OPENAI_API_BASE',
                'OPENAI_ORG_ID',
                'OPENAI_PROJECT_ID',
                'OPENAI_MODEL',
                'OPENAI_EMBEDDING_MODEL'
            ],
            'type': 'api_client',
            'framework': 'openai'
        },
        'anthropic': {
            'patterns': [
                'ANTHROPIC_API_KEY',
                'ANTHROPIC_API_BASE',
                'ANTHROPIC_MODEL'
            ],
            'type': 'api_client',
            'framework': 'anthropic'
        },
        'huggingface': {
            'patterns': [
                'HUGGINGFACE_API_TOKEN',
                'HF_API_TOKEN',
                'HUGGINGFACE_HUB_TOKEN',
                'HF_TOKEN',
                'HUGGINGFACE_MODEL_ID'
            ],
            'type': 'nlp_framework',
            'framework': 'huggingface'
        },
        'azure_openai': {
            'patterns': [
                'AZURE_OPENAI_API_KEY',
                'AZURE_OPENAI_ENDPOINT',
                'AZURE_OPENAI_API_VERSION',
                'AZURE_OPENAI_DEPLOYMENT_NAME'
            ],
            'type': 'api_client',
            'framework': 'azure_openai'
        },
        'google_ai': {
            'patterns': [
                'GOOGLE_API_KEY',
                'GOOGLE_APPLICATION_CREDENTIALS',
                'GOOGLE_CLOUD_PROJECT',
                'GOOGLE_AI_MODEL'
            ],
            'type': 'api_client',
            'framework': 'google_ai'
        },
        'aws': {
            'patterns': [
                'AWS_ACCESS_KEY_ID',
                'AWS_SECRET_ACCESS_KEY',
                'AWS_DEFAULT_REGION',
                'AWS_SESSION_TOKEN',
                'AWS_BEDROCK_REGION'
            ],
            'type': 'cloud_provider',
            'framework': 'aws'
        },
        'tensorflow': {
            'patterns': [
                'TENSORFLOW_MODEL_PATH',
                'TF_MODEL_PATH',
                'TENSORFLOW_SERVING_HOST',
                'TENSORFLOW_SERVING_PORT',
                'TENSORFLOW_LOG_LEVEL'
            ],
            'type': 'ml_framework',
            'framework': 'tensorflow'
        },
        'pytorch': {
            'patterns': [
                'PYTORCH_MODEL_PATH',
                'TORCH_MODEL_PATH',
                'TORCH_HOME',
                'TORCH_CUDA_ALLOC_CONF'
            ],
            'type': 'ml_framework',
            'framework': 'pytorch'
        },
        'mlflow': {
            'patterns': [
                'MLFLOW_TRACKING_URI',
                'MLFLOW_EXPERIMENT_NAME',
                'MLFLOW_RUN_ID',
                'MLFLOW_MODEL_PATH',
                'MLFLOW_ARTIFACT_ROOT'
            ],
            'type': 'ml_platform',
            'framework': 'mlflow'
        },
        'celery': {
            'patterns': [
                'CELERY_BROKER_URL',
                'CELERY_RESULT_BACKEND',
                'CELERY_TASK_SERIALIZER',
                'CELERY_ACCEPT_CONTENT'
            ],
            'type': 'task_queue',
            'framework': 'celery'
        },
        'redis': {
            'patterns': [
                'REDIS_URL',
                'REDIS_HOST',
                'REDIS_PORT',
                'REDIS_PASSWORD',
                'REDIS_DB'
            ],
            'type': 'cache',
            'framework': 'redis'
        },
        'elasticsearch': {
            'patterns': [
                'ELASTICSEARCH_URL',
                'ELASTICSEARCH_HOST',
                'ELASTICSEARCH_PORT',
                'ELASTICSEARCH_USERNAME',
                'ELASTICSEARCH_PASSWORD'
            ],
            'type': 'search_engine',
            'framework': 'elasticsearch'
        },
        'cohere': {
            'patterns': [
                'COHERE_API_KEY',
                'COHERE_MODEL'
            ],
            'type': 'api_client',
            'framework': 'cohere'
        },
        'replicate': {
            'patterns': [
                'REPLICATE_API_TOKEN',
                'REPLICATE_MODEL'
            ],
            'type': 'api_client',
            'framework': 'replicate'
        },
        'together': {
            'patterns': [
                'TOGETHER_API_KEY',
                'TOGETHER_MODEL'
            ],
            'type': 'api_client',
            'framework': 'together'
        },
        'aleph_alpha': {
            'patterns': [
                'ALEPH_ALPHA_API_KEY',
                'ALEPH_ALPHA_MODEL'
            ],
            'type': 'api_client',
            'framework': 'aleph_alpha'
        }
    })

class FileSystemScannerConfig(BaseModel):
    """File System Scanner Configuration"""
    scan_paths: List[str] = Field(default=[
        '/opt',
        '/usr/local',
        '/home',
        '/var',
        '/tmp'
    ])
    exclude_paths: List[str] = Field(default=[
        '/proc',
        '/sys',
        '/dev',
        '/run',
        '/snap'
    ])
    model_file_extensions: List[str] = Field(default=[
        '.pkl', '.pickle',
        '.h5', '.hdf5',
        '.onnx',
        '.pt', '.pth', '.pytorch',
        '.bin', '.safetensors',
        '.tflite',
        '.pb', '.pbtxt',
        '.model',
        '.joblib',
        '.npy', '.npz'
    ])
    config_file_patterns: List[str] = Field(default=[
        'config.json',
        'model.yaml',
        'model.yml',
        'requirements.txt',
        'environment.yml',
        'conda.yml',
        'Dockerfile',
        'docker-compose.yml',
        '*.ipynb'
    ])
    max_file_size_mb: int = Field(default=100)
    
    class Config:
        # Avoid "model_" protected namespace warning for model_file_extensions
        protected_namespaces = ()

class HealthCheckScannerConfig(BaseModel):
    """Health Check Scanner Configuration"""
    target_hosts: List[str] = Field(default=['localhost', '127.0.0.1'])
    timeout: int = Field(default=3)
    max_concurrent: int = Field(default=20)
    
    # Standard health check endpoints
    standard_endpoints: List[str] = Field(default=[
        '/health', '/status', '/ping', '/ready', '/live', '/alive',
        '/api/health', '/api/v1/health', '/api/status', '/api/v1/status',
        '/metrics', '/api/metrics', '/api/v1/metrics',
        '/docs', '/api/docs', '/swagger', '/openapi.json',
        '/api/openapi.json', '/api/v1/docs'
    ])
    
    # AI/ML specific health check endpoints (legacy - can be removed)
    ai_specific_endpoints: Optional[Dict[str, List[str]]] = Field(default=None)
    
    # AI/ML specific health check endpoints
    ai_health_endpoints: Dict[str, List[str]] = Field(default={
        'tensorflow_serving': [
            '/v1/models',
            '/v1/models/{model_name}',
            '/v1/models/{model_name}/metadata'
        ],
        'mlflow': [
            '/api/2.0/mlflow/experiments/list',
            '/api/2.0/mlflow/registered-models/list',
            '/health'
        ],
        'triton': [
            '/v2/health/ready',
            '/v2/health/live',
            '/v2/models'
        ],
        'gradio': [
            '/health',
            '/api/health',
            '/'
        ],
        'streamlit': [
            '/healthz',
            '/_stcore/health',
            '/'
        ],
        'fastapi': [
            '/health',
            '/docs',
            '/openapi.json'
        ],
        'flask': [
            '/health',
            '/status',
            '/'
        ],
        'jupyter': [
            '/api',
            '/api/status',
            '/'
        ],
        'tensorboard': [
            '/health',
            '/data/logdir',
            '/'
        ],
        'celery_flower': [
            '/health',
            '/api/health',
            '/'
        ],
        'ray_dashboard': [
            '/-/healthz',
            '/api/serve/deployments',
            '/'
        ],
        'dask_dashboard': [
            '/health',
            '/api/status',
            '/'
        ],
        'prometheus': [
            '/-/healthy',
            '/api/v1/query',
            '/'
        ],
        'grafana': [
            '/api/health',
            '/api/status',
            '/'
        ],
        'elasticsearch': [
            '/_cluster/health',
            '/_nodes/stats',
            '/'
        ],
        'kibana': [
            '/api/status',
            '/api/health',
            '/'
        ],
        'redis': [
            '/ping',
            '/info',
            '/'
        ],
        'rabbitmq': [
            '/api/overview',
            '/api/healthchecks/node',
            '/'
        ],
        'kafka': [
            '/health',
            '/metrics',
            '/'
        ],
        'mongodb': [
            '/',
            '/admin',
            '/'
        ],
        'postgresql': [
            '/',
            '/health',
            '/'
        ],
        'mysql': [
            '/',
            '/health',
            '/'
        ],
        'neo4j': [
            '/',
            '/db/data/',
            '/'
        ]
    })
    
    # Standard health check patterns
    standard_endpoints: List[str] = Field(default=[
        '/health',
        '/status',
        '/ping',
        '/ready',
        '/live',
        '/alive',
        '/api/health',
        '/api/v1/health',
        '/api/status',
        '/api/v1/status',
        '/metrics',
        '/api/metrics',
        '/api/v1/metrics',
        '/docs',
        '/swagger',
        '/api/docs',
        '/api/v1/docs',
        '/openapi.json',
        '/api/openapi.json',
        '/'
    ])

class NetworkScannerConfig(BaseModel):
    """Network Scanner Configuration"""
    scan_ports: List[int] = Field(default=[
        # Standard web ports
        22, 80, 443, 8080, 8443,
        
        # AI/ML Web Frameworks
        8000, 8001, 8002, 8003, 8004, 8005, 8006, 8007, 8008,
        5000, 5001, 5002, 5003,
        3000, 3001, 3002, 3003,
        7860, 7861, 7862,
        8500, 8501, 8502, 8503,
        
        # Model Serving Frameworks
        8081, 8082, 8083, 8084, 8085, 8086, 8087, 8088, 8089,
        
        # Development Environments
        8887, 8888, 8889, 8890, 8891, 8892,
        
        # Monitoring and Visualization
        6006, 6007, 6008,
        9000, 9001, 9002,
        5555, 5556, 5557,
        8085, 8787, 8788, 8789,
        
        # Message Queues and Caching
        15672, 15673, 15674,
        6379, 6380, 6381,
        9092, 9093, 9094,
        
        # Search and Analytics
        9200, 9201, 9202,
        5601, 5602, 5603,
        
        # Metrics and Monitoring
        9090, 9091, 9092,
        3001, 3002, 3003,
        
        # Databases
        8086, 8087, 8088,
        5432, 5433, 5434,
        3306, 3307, 3308,
        27017, 27018, 27019,
        7687, 7688, 7689,
        
        # Coordination and Orchestration
        2181, 2182, 2183,
        4200, 4201, 4202,
        
        # gRPC Ports
        50051, 50052, 50053, 50054, 50055
    ])
    scan_timeout: int = Field(default=5)
    max_concurrent_scans: int = Field(default=100)
    network_ranges: List[str] = Field(default=[
        '127.0.0.1/32',
        '192.168.0.0/16',
        '10.0.0.0/8',
        '172.16.0.0/12'
    ])

class ServicePathsConfig(BaseModel):
    """Service Paths Configuration for Custom AI Service Discovery"""
    
    # Custom service paths for AI agents and models
    service_paths: List[str] = Field(default=[
        "/opt/ai-services",
        "/usr/local/ai",
        "/var/lib/ai-models", 
        "/home/user/ai-projects",
        "/app/ai-services",
        "/data/models"
    ])
    
    # File patterns to look for AI models and configurations
    model_file_patterns: List[str] = Field(default=[
        "*.pkl", "*.joblib", "*.h5", "*.pb", "*.onnx", "*.pt", "*.pth",
        "*.bin", "*.safetensors", "*.json", "*.yaml", "*.yml",
        "config.json", "model.json", "tokenizer.json", "pytorch_model.bin",
        "tf_model.h5", "model.onnx", "model.pkl", "requirements.txt",
        "Dockerfile", "docker-compose.yml"
    ])
    
    # Configuration file patterns
    config_file_patterns: List[str] = Field(default=[
        "config.json", "config.yaml", "config.yml", ".env",
        "settings.py", "settings.json", "app.yml", "service.yaml",
        "model_config.json", "inference_config.yaml"
    ])
    
    # AI framework indicators
    framework_indicators: Dict[str, List[str]] = Field(default={
        'tensorflow': [
            'tensorflow', 'tf', 'keras', 'saved_model.pb', 'checkpoint',
            'tf_model.h5', 'model.tf', '.pb', 'tensorboard'
        ],
        'pytorch': [
            'torch', 'pytorch', '.pth', '.pt', 'pytorch_model.bin',
            'model.pth', 'checkpoint.pth', 'state_dict'
        ],
        'huggingface': [
            'transformers', 'tokenizer.json', 'config.json', 'pytorch_model.bin',
            'tf_model.h5', 'model.onnx', 'huggingface', 'hf'
        ],
        'scikit-learn': [
            'sklearn', 'scikit-learn', '.pkl', '.joblib', 'model.pkl',
            'scaler.pkl', 'vectorizer.pkl'
        ],
        'xgboost': [
            'xgboost', 'xgb', '.xgb', 'model.xgb', 'xgboost_model'
        ],
        'lightgbm': [
            'lightgbm', 'lgb', '.lgb', 'model.lgb', 'lightgbm_model'
        ],
        'onnx': [
            'onnx', '.onnx', 'model.onnx', 'onnxruntime'
        ],
        'mlflow': [
            'mlflow', 'MLmodel', 'mlruns', 'mlflow.yml', 'model.pkl',
            'conda.yaml', 'python_env.yaml'
        ],
        'fastapi': [
            'fastapi', 'uvicorn', 'main.py', 'app.py', 'api.py',
            'requirements.txt', 'Dockerfile'
        ],
        'flask': [
            'flask', 'app.py', 'run.py', 'wsgi.py', 'requirements.txt'
        ],
        'django': [
            'django', 'manage.py', 'settings.py', 'wsgi.py', 'asgi.py'
        ],
        'gradio': [
            'gradio', 'gr', 'demo.py', 'app.py', 'interface.py'
        ],
        'streamlit': [
            'streamlit', 'st', 'streamlit_app.py', 'app.py'
        ]
    })
    
    # Service discovery patterns in common locations
    service_discovery_paths: Dict[str, List[str]] = Field(default={
        'docker_containers': [
            '/var/lib/docker/containers',
            '/var/lib/docker/volumes'
        ],
        'systemd_services': [
            '/etc/systemd/system',
            '/lib/systemd/system',
            '/usr/lib/systemd/system'
        ],
        'python_environments': [
            '/opt/conda/envs',
            '/usr/local/anaconda3/envs',
            '/home/*/anaconda3/envs',
            '/home/*/.conda/envs',
            '/usr/local/virtualenvs',
            '/home/*/venv',
            '/home/*/.virtualenv'
        ],
        'application_dirs': [
            '/opt',
            '/usr/local/bin',
            '/usr/local/lib',
            '/var/www',
            '/srv',
            '/home/*/projects',
            '/home/*/workspace'
        ]
    })
    
    # Scanning options
    max_depth: int = Field(default=3, description="Maximum directory depth to scan")
    follow_symlinks: bool = Field(default=False, description="Follow symbolic links during scanning")
    scan_hidden_dirs: bool = Field(default=False, description="Scan hidden directories (starting with .)")
    max_file_size_mb: int = Field(default=100, description="Maximum file size to analyze (MB)")
    exclude_patterns: List[str] = Field(default=[
        "*.log", "*.tmp", "*.cache", "node_modules/*", ".git/*",
        "__pycache__/*", "*.pyc", ".DS_Store", "Thumbs.db"
    ])
    
    # Performance settings
    timeout_seconds: int = Field(default=30, description="Timeout for path scanning")
    max_concurrent_scans: int = Field(default=10, description="Maximum concurrent path scans")
    enable_content_analysis: bool = Field(default=True, description="Analyze file contents for AI patterns")
    
    # AI stack configuration for filtering and categorization
    ai_stack: Optional[Dict[str, List[str]]] = Field(default=None, description="AI stack configuration for filtering infrastructure components")
    
    class Config:
        # Avoid "model_" protected namespace warning
        protected_namespaces = ()

class ScannerConfigs(BaseModel):
    """Complete Scanner Configuration"""
    http_log: HTTPLogConfig = Field(default_factory=HTTPLogConfig)
    process: ProcessScannerConfig = Field(default_factory=ProcessScannerConfig)
    port: PortScannerConfig = Field(default_factory=PortScannerConfig)
    environment: EnvironmentScannerConfig = Field(default_factory=EnvironmentScannerConfig)
    file_system: FileSystemScannerConfig = Field(default_factory=FileSystemScannerConfig)
    network: NetworkScannerConfig = Field(default_factory=NetworkScannerConfig)
    health_check: HealthCheckScannerConfig = Field(default_factory=HealthCheckScannerConfig)
    service_paths: ServicePathsConfig = Field(default_factory=ServicePathsConfig)
    
    # Global scanner settings
    scan_interval: int = Field(default=300)  # 5 minutes
    scanner_timeout: int = Field(default=30)
    max_retries: int = Field(default=3)
    retry_delay: int = Field(default=5)
    
    class Config:
        json_encoders = {
            # Add custom encoders if needed
        }
