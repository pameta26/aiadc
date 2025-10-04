"""
Path Scanner Task for AI Agent Discovery
Individual task for scanning a single path pattern
"""

import os
import asyncio
import json
import fnmatch
import glob
import zipfile
import tarfile
import gzip
import bz2
from pathlib import Path
from typing import List, Dict, Any, Optional, Set
from datetime import datetime, timezone
import re
import mimetypes
import concurrent.futures
from concurrent.futures import ThreadPoolExecutor

import structlog
from .base_scanner import BaseScanner
from ..config.config_manager import config_manager

logger = structlog.get_logger(__name__)

class PathScannerTask(BaseScanner):
    """
    Individual task for scanning a single path pattern
    """
    
    def __init__(self, config: Dict[str, Any], path_pattern: str, task_type: str = "service_path"):
        super().__init__(config)
        self.path_pattern = path_pattern
        self.task_type = task_type  # "service_path", "python_env", "application_dir"
        # Track which concrete paths were scanned in the last run
        self.last_paths_scanned: List[str] = []
        
        # Load scanner-specific configuration
        scanner_config = config_manager.get_scanner_config('service_paths') or {}
        self.model_file_patterns = scanner_config.get('model_file_patterns', [])
        self.config_file_patterns = scanner_config.get('config_file_patterns', [])
        self.framework_indicators = scanner_config.get('framework_indicators', {})
        self.max_depth = scanner_config.get('max_depth', 3)
        self.follow_symlinks = scanner_config.get('follow_symlinks', False)
        self.scan_hidden_dirs = scanner_config.get('scan_hidden_dirs', False)
        self.max_file_size_mb = scanner_config.get('max_file_size_mb', 100)
        self.exclude_patterns = scanner_config.get('exclude_patterns', [])
        self.enable_content_analysis = scanner_config.get('enable_content_analysis', True)
        self.timeout_seconds = scanner_config.get('timeout_seconds', 30)  # Increased timeout for individual tasks
        
    def get_scanner_type(self) -> str:
        """Return scanner type with path pattern"""
        return f"path_scanner_{self.task_type}_{os.path.basename(self.path_pattern)}"
    
    async def scan(self) -> List[Dict[str, Any]]:
        """Scan the specific path pattern"""
        try:
            logger.info(f"Starting {self.task_type} scan for path: {self.path_pattern}")
            
            if self.task_type == "python_env":
                return await self._scan_python_environment()
            else:
                return await self._scan_service_path()
                
        except Exception as e:
            logger.error(f"Path scanner task failed for {self.path_pattern}: {e}")
            return []
    
    async def _scan_service_path(self) -> List[Dict[str, Any]]:
        """Scan a service path for AI agents and models"""
        discovered_items = []
        
        try:
            # Expand wildcards in paths
            expanded_paths = self._expand_path_patterns(self.path_pattern)
            self.last_paths_scanned = expanded_paths or []
            logger.info(f"Expanded {self.path_pattern} to {len(expanded_paths)} paths")
            
            for expanded_path in expanded_paths:
                if os.path.exists(expanded_path):
                    logger.info(f"Scanning service path: {expanded_path}")
                    items = await self._scan_path_async(expanded_path)
                    discovered_items.extend(items)
                    logger.info(f"Found {len(items)} items in {expanded_path}")
                else:
                    logger.warning(f"Path does not exist: {expanded_path}")
            
            # Deduplicate discovered items
            discovered_items = self._deduplicate_items(discovered_items)
            
            logger.info(f"Service path scan completed for {self.path_pattern}, found {len(discovered_items)} items")
            return discovered_items
            
        except Exception as e:
            logger.error(f"Error scanning service path {self.path_pattern}: {e}")
            return []
    
    async def _scan_python_environment(self) -> List[Dict[str, Any]]:
        """Scan a Python environment for installed AI/ML packages"""
        discovered_packages = []
        
        try:
            logger.info(f"Scanning Python environment: {self.path_pattern}")
            
            # Expand wildcards in paths
            expanded_paths = self._expand_path_patterns(self.path_pattern)
            self.last_paths_scanned = expanded_paths or []
            logger.info(f"Expanded {self.path_pattern} to {len(expanded_paths)} paths")
            
            for expanded_path in expanded_paths:
                if os.path.exists(expanded_path):
                    packages = await self._scan_python_env_directory(expanded_path)
                    discovered_packages.extend(packages)
                    logger.info(f"Found {len(packages)} packages in {expanded_path}")
                else:
                    logger.warning(f"Python environment path does not exist: {expanded_path}")
            
            # Deduplicate discovered packages
            discovered_packages = self._deduplicate_items(discovered_packages)
            
            logger.info(f"Python environment scan completed for {self.path_pattern}, found {len(discovered_packages)} packages")
            return discovered_packages
            
        except Exception as e:
            logger.error(f"Error scanning Python environment {self.path_pattern}: {e}")
            return []
    
    def _expand_path_patterns(self, path_pattern: str) -> List[str]:
        """Expand wildcard patterns in paths"""
        try:
            if '*' in path_pattern or '?' in path_pattern or '[' in path_pattern:
                expanded = glob.glob(path_pattern, recursive=True)
                return expanded if expanded else [path_pattern]
            else:
                return [path_pattern]
        except Exception as e:
            logger.warning(f"Error expanding path pattern {path_pattern}: {e}")
            return [path_pattern]
    
    async def _scan_path_async(self, path: str) -> List[Dict[str, Any]]:
        """Asynchronously scan a single path"""
        try:
            loop = asyncio.get_event_loop()
            with ThreadPoolExecutor(max_workers=4) as executor:
                items = await loop.run_in_executor(
                    executor, 
                    self._scan_path_sync, 
                    path
                )
                return items
        except Exception as e:
            logger.error(f"Error in async path scan for {path}: {e}")
            return []
    
    def _scan_path_sync(self, path: str) -> List[Dict[str, Any]]:
        """Synchronously scan a single path (runs in thread pool)"""
        discovered_items = []
        
        try:
            if os.path.isfile(path):
                # Single file
                item = self._analyze_file(path)
                if item:
                    discovered_items.append(item)
            elif os.path.isdir(path):
                # Directory - scan recursively
                for root, dirs, files in os.walk(path, followlinks=self.follow_symlinks):
                    # Skip hidden directories if not enabled
                    if not self.scan_hidden_dirs:
                        dirs[:] = [d for d in dirs if not d.startswith('.')]
                    
                    # Skip excluded patterns
                    dirs[:] = [d for d in dirs if not any(fnmatch.fnmatch(d, pattern) for pattern in self.exclude_patterns)]
                    
                    # Check depth limit
                    depth = root.count(os.sep) - path.count(os.sep)
                    if depth > self.max_depth:
                        dirs.clear()
                        continue
                    
                    # Analyze files
                    for file in files:
                        file_path = os.path.join(root, file)
                        item = self._analyze_file(file_path)
                        if item:
                            discovered_items.append(item)
            
            return discovered_items
            
        except Exception as e:
            logger.error(f"Error scanning path {path}: {e}")
            return []
    
    async def _scan_python_env_directory(self, env_path: str) -> List[Dict[str, Any]]:
        """Scan a Python environment directory for AI/ML packages"""
        discovered_packages = []
        
        try:
            # Check if this is already a site-packages directory
            if 'site-packages' in env_path or 'dist-packages' in env_path:
                packages = await self._scan_site_packages(env_path)
                discovered_packages.extend(packages)
            else:
                # Look for site-packages directories
                site_packages_dirs = []
                for root, dirs, files in os.walk(env_path):
                    if 'site-packages' in dirs:
                        site_packages_dirs.append(os.path.join(root, 'site-packages'))
                    if 'dist-packages' in dirs:
                        site_packages_dirs.append(os.path.join(root, 'dist-packages'))
                
                for site_packages_dir in site_packages_dirs:
                    packages = await self._scan_site_packages(site_packages_dir)
                    discovered_packages.extend(packages)
            
            return discovered_packages
            
        except Exception as e:
            logger.error(f"Error scanning Python environment {env_path}: {e}")
            return []
    
    async def _scan_site_packages(self, site_packages_dir: str) -> List[Dict[str, Any]]:
        """Scan site-packages directory for AI/ML packages"""
        discovered_packages = []
        
        try:
            logger.info(f"Scanning site-packages: {site_packages_dir}")
            
            for item in os.listdir(site_packages_dir):
                item_path = os.path.join(site_packages_dir, item)
                
                if os.path.isdir(item_path) and not item.startswith('.'):
                    # Check if this looks like an AI/ML package
                    package_info = self._analyze_python_package(item_path, item)
                    if package_info:
                        discovered_packages.append(package_info)
            
            return discovered_packages
            
        except Exception as e:
            logger.error(f"Error scanning site-packages {site_packages_dir}: {e}")
            return []
    
    def _analyze_python_package(self, package_path: str, package_name: str) -> Optional[Dict[str, Any]]:
        """Analyze a Python package to determine if it's AI/ML related"""
        try:
            # Check package name for AI/ML keywords (specific AI/ML frameworks only)
            ai_keywords = [
                'torch', 'pytorch', 'tensorflow', 'keras', 'sklearn', 'scikit', 'pandas', 'numpy',
                'transformers', 'huggingface', 'openai', 'anthropic', 'cohere',
                'langchain', 'llama', 'gpt', 'bert', 'roberta', 't5', 'gpt2',
                'tensorboard', 'wandb', 'mlflow', 'dvc', 'optuna',
                'lightgbm', 'xgboost', 'catboost', 'fastai', 'jax', 'flax', 'einops', 
                'datasets', 'tokenizers', 'accelerate', 'peft', 'bitsandbytes', 'deepspeed',
                'vllm', 'triton', 'flash', 'mosaic'
            ]
            
            package_lower = package_name.lower()
            is_ai_package = any(keyword in package_lower for keyword in ai_keywords)
            
            if not is_ai_package:
                return None
            
            # Try to get package metadata
            metadata = self._get_package_metadata(package_path, package_name)
            
            # Determine framework
            framework = self._detect_framework_from_package(package_name, metadata)
            
            return {
                'name': package_name,
                'type': 'python_package',
                'framework': framework,
                'description': metadata.get('description', f'AI/ML Python package: {package_name}'),
                'path': package_path,
                'metadata': {
                    'package_path': package_path,
                    'package_name': package_name,
                    'version': metadata.get('version', 'unknown'),
                    'author': metadata.get('author', 'unknown'),
                    'license': metadata.get('license', 'unknown'),
                    'homepage': metadata.get('homepage', ''),
                    'keywords': metadata.get('keywords', []),
                    'classifiers': metadata.get('classifiers', []),
                    'dependencies': metadata.get('dependencies', [])
                },
                'discovered_at': datetime.now(timezone.utc),
                'discovery_method': 'python_environment_scan',
                'tags': ['python', 'package', 'ai', 'ml', framework] if framework != 'unknown' else ['python', 'package', 'ai', 'ml']
            }
            
        except Exception as e:
            logger.error(f"Error analyzing Python package {package_name}: {e}")
            return None
    
    def _get_package_metadata(self, package_path: str, package_name: str) -> Dict[str, Any]:
        """Get metadata for a Python package"""
        metadata = {}
        
        try:
            # Try to find PKG-INFO or METADATA file
            for filename in ['PKG-INFO', 'METADATA', f'{package_name}.dist-info/METADATA']:
                metadata_path = os.path.join(package_path, filename)
                if os.path.exists(metadata_path):
                    with open(metadata_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        metadata = self._parse_metadata(content)
                    break
            
            # Try to find __init__.py for version info
            init_path = os.path.join(package_path, '__init__.py')
            if os.path.exists(init_path):
                with open(init_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    version_match = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', content)
                    if version_match and 'version' not in metadata:
                        metadata['version'] = version_match.group(1)
            
        except Exception as e:
            logger.debug(f"Could not get metadata for {package_name}: {e}")
        
        return metadata
    
    def _parse_metadata(self, content: str) -> Dict[str, Any]:
        """Parse package metadata content"""
        metadata = {}
        
        try:
            for line in content.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    key = key.strip().lower()
                    value = value.strip()
                    
                    if key == 'name':
                        metadata['name'] = value
                    elif key == 'version':
                        metadata['version'] = value
                    elif key == 'summary' or key == 'description':
                        metadata['description'] = value
                    elif key == 'author':
                        metadata['author'] = value
                    elif key == 'license':
                        metadata['license'] = value
                    elif key == 'home-page':
                        metadata['homepage'] = value
                    elif key == 'keywords':
                        metadata['keywords'] = [k.strip() for k in value.split(',') if k.strip()]
                    elif key == 'classifier':
                        if 'classifiers' not in metadata:
                            metadata['classifiers'] = []
                        metadata['classifiers'].append(value)
                    elif key == 'requires-dist':
                        if 'dependencies' not in metadata:
                            metadata['dependencies'] = []
                        metadata['dependencies'].append(value)
        
        except Exception as e:
            logger.debug(f"Error parsing metadata: {e}")
        
        return metadata
    
    def _detect_framework_from_package(self, package_name: str, metadata: Dict[str, Any]) -> str:
        """Detect the AI/ML framework from package name and metadata"""
        package_lower = package_name.lower()
        
        # Framework detection based on package name
        if any(keyword in package_lower for keyword in ['torch', 'pytorch']):
            return 'pytorch'
        elif any(keyword in package_lower for keyword in ['tensorflow', 'tf']):
            return 'tensorflow'
        elif any(keyword in package_lower for keyword in ['keras']):
            return 'keras'
        elif any(keyword in package_lower for keyword in ['sklearn', 'scikit']):
            return 'scikit-learn'
        elif any(keyword in package_lower for keyword in ['transformers', 'huggingface']):
            return 'transformers'
        elif any(keyword in package_lower for keyword in ['openai']):
            return 'openai'
        elif any(keyword in package_lower for keyword in ['anthropic']):
            return 'anthropic'
        elif any(keyword in package_lower for keyword in ['langchain']):
            return 'langchain'
        elif any(keyword in package_lower for keyword in ['fastai']):
            return 'fastai'
        elif any(keyword in package_lower for keyword in ['jax', 'flax']):
            return 'jax'
        elif any(keyword in package_lower for keyword in ['ray']):
            return 'ray'
        elif any(keyword in package_lower for keyword in ['mlflow']):
            return 'mlflow'
        elif any(keyword in package_lower for keyword in ['wandb']):
            return 'wandb'
        elif any(keyword in package_lower for keyword in ['dvc']):
            return 'dvc'
        elif any(keyword in package_lower for keyword in ['optuna']):
            return 'optuna'
        elif any(keyword in package_lower for keyword in ['datasets']):
            return 'datasets'
        elif any(keyword in package_lower for keyword in ['tokenizers']):
            return 'tokenizers'
        elif any(keyword in package_lower for keyword in ['accelerate']):
            return 'accelerate'
        elif any(keyword in package_lower for keyword in ['peft']):
            return 'peft'
        elif any(keyword in package_lower for keyword in ['trl']):
            return 'trl'
        elif any(keyword in package_lower for keyword in ['bitsandbytes']):
            return 'bitsandbytes'
        elif any(keyword in package_lower for keyword in ['deepspeed']):
            return 'deepspeed'
        elif any(keyword in package_lower for keyword in ['vllm']):
            return 'vllm'
        elif any(keyword in package_lower for keyword in ['triton']):
            return 'triton'
        elif any(keyword in package_lower for keyword in ['flash']):
            return 'flash'
        elif any(keyword in package_lower for keyword in ['mosaic']):
            return 'mosaic'
        elif any(keyword in package_lower for keyword in ['databricks']):
            return 'databricks'
        elif any(keyword in package_lower for keyword in ['snowflake']):
            return 'snowflake'
        else:
            return 'unknown'
    
    def _analyze_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Analyze a file to determine if it's AI/ML related - CONTENT-BASED ONLY"""
        try:
            filename = os.path.basename(file_path)
            file_ext = os.path.splitext(filename)[1].lower()
            
            # Special handling for requirements.txt files (before content analysis)
            if filename.lower().endswith('requirements.txt'):
                return self._analyze_requirements_file(file_path)
            
            # CONTENT-BASED ANALYSIS ONLY: Check for AI/ML content in file
            if self.enable_content_analysis and self._should_analyze_content(file_path):
                content_item = self._analyze_file_content(file_path)
                if content_item:
                    return content_item
            
            # NO FALLBACK TO FILE TYPE PATTERNS
            # Only categorize files as AI/ML if they contain actual AI/ML content
            return None
            
        except Exception as e:
            logger.debug(f"Error analyzing file {file_path}: {e}")
            return None
    
    def _is_model_file(self, filename: str) -> bool:
        """Check if filename matches model file patterns"""
        filename_lower = filename.lower()
        
        # Exclude requirements.txt from model files (it should be analyzed for dependencies)
        if filename_lower == 'requirements.txt':
            return False
            
        return any(fnmatch.fnmatch(filename_lower, pattern.lower()) for pattern in self.model_file_patterns)
    
    def _is_config_file(self, filename: str) -> bool:
        """Check if filename matches config file patterns"""
        filename_lower = filename.lower()
        return any(fnmatch.fnmatch(filename_lower, pattern.lower()) for pattern in self.config_file_patterns)
    
    def _is_service_file(self, filename: str) -> bool:
        """Check if filename matches service file patterns"""
        service_patterns = ['*.py', '*.js', '*.ts', '*.java', '*.go', '*.rs', '*.cpp', '*.c', '*.h']
        filename_lower = filename.lower()
        return any(fnmatch.fnmatch(filename_lower, pattern.lower()) for pattern in service_patterns)
    
    def _has_ai_content(self, file_path: str) -> bool:
        """Check if a file contains AI/ML related content"""
        try:
            # Skip very large files
            if os.path.getsize(file_path) > self.max_file_size_mb * 1024 * 1024:
                return False
            
            # Read file content
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Use the same AI/ML keywords as _analyze_file_content
            ai_keywords = [
                # Core ML frameworks (specific AI/ML libraries)
                'torch', 'pytorch', 'tensorflow', 'keras', 'sklearn', 'scikit-learn',
                'pandas', 'numpy', 'scipy', 'matplotlib', 'seaborn',
                
                # Deep Learning & Neural Networks (specific AI concepts)
                'neural network', 'deep learning', 'cnn', 'rnn', 'lstm', 'gru',
                'attention mechanism', 'embedding layer', 'activation function', 'gradient descent', 'backpropagation',
                'dropout layer', 'batch normalization', 'convolution layer', 'pooling layer',
                
                # AI/ML Libraries & Tools (specific AI frameworks)
                'transformers', 'huggingface', 'datasets', 'tokenizers', 'accelerate',
                'peft', 'bitsandbytes', 'deepspeed', 'vllm', 'triton',
                'flash attention', 'mosaic', 'einops', 'optuna', 'fastai', 'jax', 'flax',
                'lightgbm', 'xgboost', 'catboost',
                
                # AI Services & APIs (specific AI services)
                'openai', 'anthropic', 'cohere', 'langchain', 'llama', 'gpt', 'bert',
                'roberta', 't5', 'gpt2', 'gpt3', 'gpt4', 'claude', 'gemini', 'falcon',
                'mistral', 'whisper', 'dall-e', 'stable-diffusion', 'midjourney',
                
                # ML Platforms & MLOps (specific AI tools)
                'mlflow', 'wandb', 'tensorboard', 'dvc', 'kubeflow',
                'prefect', 'dagster', 'feast', 'bentoml', 'seldon', 'kserve',
                
                # Computer Vision (specific AI frameworks)
                'opencv', 'pillow', 'imageio', 'albumentations', 'torchvision',
                'torchaudio', 'timm', 'detectron2', 'mmcv', 'mmdet', 'mmseg',
                'mmcls', 'mmpose', 'yolo', 'resnet', 'vgg', 'inception',
                
                # NLP & Text Processing (specific AI libraries)
                'nltk', 'spacy', 'gensim', 'textblob', 'word2vec', 'glove',
                'fasttext', 'sentence-transformers', 'sentencepiece',
                
                # Model Formats (specific AI model file types)
                'onnx', 'tflite', 'coreml', 'tensorrt', 'openvino', 'safetensors',
                'pickle', 'joblib', 'h5', 'pkl', 'ckpt',
                
                # Development & Notebooks (specific AI tools)
                'jupyter', 'ipython', 'notebook', 'colab', 'kaggle',
                'streamlit', 'gradio'
            ]
            
            content_lower = content.lower()
            
            # Use word boundary matching for model names to avoid substrings
            word_boundary_keywords = [
                'bert', 'roberta', 't5', 'gpt', 'gpt2', 'gpt3', 'gpt4', 'claude', 'gemini', 'falcon',
                'mistral', 'whisper', 'yolo', 'resnet', 'vgg', 'inception', 'rnn', 'cnn', 'lstm', 'gru'
            ]
            
            # Find keywords with word boundaries for model names
            found_keywords = []
            for keyword in ai_keywords:
                if keyword in word_boundary_keywords:
                    # Use word boundary regex for model names
                    pattern = r'\b' + re.escape(keyword) + r'\b'
                    if re.search(pattern, content_lower):
                        found_keywords.append(keyword)
                else:
                    # Regular substring matching for other keywords
                    if keyword in content_lower:
                        found_keywords.append(keyword)
            
            # STRICT FILTERING: Same logic as _analyze_file_content
            strong_ai_keywords = [
                'torch', 'pytorch', 'tensorflow', 'keras', 'sklearn', 'scikit-learn',
                'transformers', 'huggingface', 'openai', 'anthropic', 'cohere', 'langchain',
                'llama', 'gpt', 'bert', 'roberta', 't5', 'claude', 'gemini', 'falcon',
                'mistral', 'whisper', 'dall-e', 'stable-diffusion', 'midjourney',
                'mlflow', 'wandb', 'tensorboard', 'jupyter', 'ipython', 'notebook',
                'streamlit', 'gradio', 'onnx', 'tflite', 'coreml', 'safetensors',
                'opencv', 'torchvision', 'torchaudio', 'timm', 'detectron2', 'yolo',
                'nltk', 'spacy', 'gensim', 'sentence-transformers', 'sentencepiece'
            ]
            
            # Check if file is documentation (exclude unless strong AI content)
            is_doc_file = file_path.lower().endswith(('.md', '.txt', '.rst', '.doc', '.docx'))
            
            # Count strong AI keywords
            strong_keywords_found = [kw for kw in found_keywords if kw in strong_ai_keywords]
            
            # Context validation: require framework context for certain keywords
            context_keywords = {
                'datasets': ['transformers', 'huggingface', 'torch', 'tensorflow', 'pytorch'],
                'bert': ['transformers', 'huggingface', 'torch', 'tensorflow', 'pytorch'],
                't5': ['transformers', 'huggingface', 'torch', 'tensorflow', 'pytorch'],
                'yolo': ['torchvision', 'ultralytics', 'torch', 'pytorch', 'opencv'],
                'accelerate': ['transformers', 'huggingface', 'torch', 'tensorflow', 'pytorch'],
                'h5': ['tensorflow', 'keras', 'torch', 'pytorch', 'huggingface']
            }
            
            # Check if context keywords have proper framework context
            has_proper_context = True
            for keyword in found_keywords:
                if keyword in context_keywords:
                    required_contexts = context_keywords[keyword]
                    has_context = any(ctx in found_keywords for ctx in required_contexts)
                    if not has_context:
                        has_proper_context = False
                        break
            
            # For documentation files, require at least 2 strong AI keywords AND proper context
            if is_doc_file and (len(strong_keywords_found) < 2 or not has_proper_context):
                return False
            
            # For non-doc files, require at least 1 AI keyword AND proper context
            return len(found_keywords) > 0 and has_proper_context
            
        except Exception as e:
            logger.debug(f"Error checking AI content in {file_path}: {e}")
            return False
    
    def _should_analyze_content(self, file_path: str) -> bool:
        """Check if file should be analyzed for content"""
        try:
            # Check file size
            file_size = os.path.getsize(file_path)
            max_size = self.max_file_size_mb * 1024 * 1024
            if file_size > max_size:
                return False
            
            # Check file extension
            file_ext = os.path.splitext(file_path)[1].lower()
            analyzable_extensions = ['.py', '.js', '.ts', '.json', '.yaml', '.yml', '.txt', '.md', '.rst']
            return file_ext in analyzable_extensions
            
        except Exception:
            return False
    
    def _analyze_file_content(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Analyze file content for AI/ML indicators"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Strip comments before analysis
            content = self._strip_comments(content, file_path)
            
            # AI/ML keywords for content analysis - STRICT AI/ML frameworks only
            ai_keywords = [
                # Core ML frameworks (specific AI/ML libraries)
                'torch', 'pytorch', 'tensorflow', 'keras', 'sklearn', 'scikit-learn',
                'pandas', 'numpy', 'scipy', 'matplotlib', 'seaborn',
                
                # Deep Learning & Neural Networks (specific AI concepts)
                'neural network', 'deep learning', 'cnn', 'rnn', 'lstm', 'gru',
                'attention mechanism', 'embedding layer', 'activation function', 'gradient descent', 'backpropagation',
                'dropout layer', 'batch normalization', 'convolution layer', 'pooling layer',
                
                # AI/ML Libraries & Tools (specific AI frameworks)
                'transformers', 'huggingface', 'datasets', 'tokenizers', 'accelerate',
                'peft', 'bitsandbytes', 'deepspeed', 'vllm', 'triton',
                'flash attention', 'mosaic', 'einops', 'optuna', 'fastai', 'jax', 'flax',
                'lightgbm', 'xgboost', 'catboost',
                
                # AI Services & APIs (specific AI services)
                'openai', 'anthropic', 'cohere', 'langchain', 'llama', 'gpt', 'bert',
                'roberta', 't5', 'gpt2', 'gpt3', 'gpt4', 'claude', 'gemini', 'falcon',
                'mistral', 'whisper', 'dall-e', 'stable-diffusion', 'midjourney',
                
                # ML Platforms & MLOps (specific AI tools)
                'mlflow', 'wandb', 'tensorboard', 'dvc', 'kubeflow',
                'prefect', 'dagster', 'feast', 'bentoml', 'seldon', 'kserve',
                
                # Computer Vision (specific AI frameworks)
                'opencv', 'pillow', 'imageio', 'albumentations', 'torchvision',
                'torchaudio', 'timm', 'detectron2', 'mmcv', 'mmdet', 'mmseg',
                'mmcls', 'mmpose', 'yolo', 'resnet', 'vgg', 'inception',
                
                # NLP & Text Processing (specific AI libraries)
                'nltk', 'spacy', 'gensim', 'textblob', 'word2vec', 'glove',
                'fasttext', 'sentence-transformers', 'sentencepiece',
                
                # Model Formats (specific AI model file types)
                'onnx', 'tflite', 'coreml', 'tensorrt', 'openvino', 'safetensors',
                'pickle', 'joblib', 'h5', 'pkl', 'ckpt',
                
                # Development & Notebooks (specific AI tools)
                'jupyter', 'ipython', 'notebook', 'colab', 'kaggle',
                'streamlit', 'gradio'
            ]
            
            content_lower = content.lower()
            
            # Use word boundary matching for model names to avoid substrings
            word_boundary_keywords = [
                'bert', 'roberta', 't5', 'gpt', 'gpt2', 'gpt3', 'gpt4', 'claude', 'gemini', 'falcon',
                'mistral', 'whisper', 'yolo', 'resnet', 'vgg', 'inception', 'rnn', 'cnn', 'lstm', 'gru'
            ]
            
            # Find keywords with word boundaries for model names
            found_keywords = []
            for keyword in ai_keywords:
                if keyword in word_boundary_keywords:
                    # Use word boundary regex for model names
                    pattern = r'\b' + re.escape(keyword) + r'\b'
                    if re.search(pattern, content_lower):
                        found_keywords.append(keyword)
                else:
                    # Regular substring matching for other keywords
                    if keyword in content_lower:
                        found_keywords.append(keyword)
            
            # STRICT FILTERING: Require at least 2 strong AI keywords for documentation files
            # Strong AI keywords (high confidence)
            strong_ai_keywords = [
                'torch', 'pytorch', 'tensorflow', 'keras', 'sklearn', 'scikit-learn',
                'transformers', 'huggingface', 'openai', 'anthropic', 'cohere', 'langchain',
                'llama', 'gpt', 'bert', 'roberta', 't5', 'claude', 'gemini', 'falcon',
                'mistral', 'whisper', 'dall-e', 'stable-diffusion', 'midjourney',
                'mlflow', 'wandb', 'tensorboard', 'jupyter', 'ipython', 'notebook',
                'streamlit', 'gradio', 'onnx', 'tflite', 'coreml', 'safetensors',
                'opencv', 'torchvision', 'torchaudio', 'timm', 'detectron2', 'yolo',
                'nltk', 'spacy', 'gensim', 'sentence-transformers', 'sentencepiece'
            ]
            
            # Check if file is documentation (exclude unless strong AI content)
            is_doc_file = file_path.lower().endswith(('.md', '.txt', '.rst', '.doc', '.docx'))
            
            # Exclude known system documentation paths entirely
            system_doc_paths = [
                '/opt/homebrew/share/doc',
                '/opt/homebrew/cellar',
                '/opt/homebrew/opt',
                '/usr/share/doc',
                '/usr/local/share/doc'
            ]
            is_system_doc = any(system_path in file_path.lower() for system_path in system_doc_paths)
            
            # Count strong AI keywords
            strong_keywords_found = [kw for kw in found_keywords if kw in strong_ai_keywords]
            
            # Context validation: require framework context for certain keywords
            context_keywords = {
                'datasets': ['transformers', 'huggingface', 'torch', 'tensorflow', 'pytorch'],
                'bert': ['transformers', 'huggingface', 'torch', 'tensorflow', 'pytorch'],
                't5': ['transformers', 'huggingface', 'torch', 'tensorflow', 'pytorch'],
                'yolo': ['torchvision', 'ultralytics', 'torch', 'pytorch', 'opencv'],
                'accelerate': ['transformers', 'huggingface', 'torch', 'tensorflow', 'pytorch'],
                'h5': ['tensorflow', 'keras', 'torch', 'pytorch', 'huggingface']
            }
            
            # Check if context keywords have proper framework context
            has_proper_context = True
            for keyword in found_keywords:
                if keyword in context_keywords:
                    required_contexts = context_keywords[keyword]
                    has_context = any(ctx in found_keywords for ctx in required_contexts)
                    if not has_context:
                        has_proper_context = False
                        break
            
            # For system documentation, require at least 3 strong AI keywords AND proper context
            if is_system_doc and (len(strong_keywords_found) < 3 or not has_proper_context):
                return None
            
            # For regular documentation files, require at least 2 strong AI keywords AND proper context
            if is_doc_file and not is_system_doc and (len(strong_keywords_found) < 2 or not has_proper_context):
                return None
            
            # For non-doc files, require at least 1 AI keyword AND proper context
            if not found_keywords or not has_proper_context:
                return None
            
            if found_keywords:
                # Detect framework from content keywords, not just filename
                framework = self._detect_framework_from_content(found_keywords)
                return {
                    'name': f"AI Content in {os.path.basename(file_path)}",
                    'type': 'ai_compressed_file' if file_path.endswith(('.tar.gz', '.zip', '.tar.bz2')) else 'ai_file',
                    'framework': framework,
                    'description': f"File containing AI/ML keywords: {', '.join(found_keywords[:5])}",
                    'path': file_path,
                    'matched_keywords': found_keywords,
                    'categorization_reason': f"Content analysis found AI keywords: {', '.join(found_keywords[:5])}",
                    'metadata': {
                        'keywords_found': found_keywords,
                        'file_size': os.path.getsize(file_path),
                        'file_extension': os.path.splitext(file_path)[1]
                    },
                    'discovered_at': datetime.now(timezone.utc),
                    'discovery_method': 'path_scanner',
                    'tags': ['ai', 'ml', 'file', framework] if framework != 'unknown' else ['ai', 'ml', 'file']
                }
            
            return None
            
        except Exception as e:
            logger.debug(f"Error analyzing file content {file_path}: {e}")
            return None
    
    def _detect_framework_from_content(self, found_keywords: List[str]) -> str:
        """Detect framework from content keywords"""
        # Priority order for framework detection
        if any(keyword in found_keywords for keyword in ['torch', 'pytorch']):
            return 'pytorch'
        elif any(keyword in found_keywords for keyword in ['tensorflow', 'tf']):
            return 'tensorflow'
        elif any(keyword in found_keywords for keyword in ['keras']):
            return 'keras'
        elif any(keyword in found_keywords for keyword in ['sklearn', 'scikit']):
            return 'scikit-learn'
        elif any(keyword in found_keywords for keyword in ['transformers', 'huggingface']):
            return 'transformers'
        elif any(keyword in found_keywords for keyword in ['openai']):
            return 'openai'
        elif any(keyword in found_keywords for keyword in ['anthropic']):
            return 'anthropic'
        elif any(keyword in found_keywords for keyword in ['langchain']):
            return 'langchain'
        elif any(keyword in found_keywords for keyword in ['fastai']):
            return 'fastai'
        elif any(keyword in found_keywords for keyword in ['jax', 'flax']):
            return 'jax'
        elif any(keyword in found_keywords for keyword in ['ray']):
            return 'ray'
        elif any(keyword in found_keywords for keyword in ['mlflow']):
            return 'mlflow'
        elif any(keyword in found_keywords for keyword in ['wandb']):
            return 'wandb'
        elif any(keyword in found_keywords for keyword in ['dvc']):
            return 'dvc'
        elif any(keyword in found_keywords for keyword in ['optuna']):
            return 'optuna'
        elif any(keyword in found_keywords for keyword in ['datasets']):
            return 'datasets'
        elif any(keyword in found_keywords for keyword in ['tokenizers']):
            return 'tokenizers'
        elif any(keyword in found_keywords for keyword in ['accelerate']):
            return 'accelerate'
        elif any(keyword in found_keywords for keyword in ['peft']):
            return 'peft'
        elif any(keyword in found_keywords for keyword in ['trl']):
            return 'trl'
        elif any(keyword in found_keywords for keyword in ['bitsandbytes']):
            return 'bitsandbytes'
        elif any(keyword in found_keywords for keyword in ['deepspeed']):
            return 'deepspeed'
        elif any(keyword in found_keywords for keyword in ['vllm']):
            return 'vllm'
        elif any(keyword in found_keywords for keyword in ['triton']):
            return 'triton'
        elif any(keyword in found_keywords for keyword in ['flash']):
            return 'flash'
        elif any(keyword in found_keywords for keyword in ['mosaic']):
            return 'mosaic'
        elif any(keyword in found_keywords for keyword in ['databricks']):
            return 'databricks'
        elif any(keyword in found_keywords for keyword in ['snowflake']):
            return 'snowflake'
        else:
            return 'unknown'
    
    def _detect_framework_from_filename(self, file_path: str) -> str:
        """Detect framework from filename"""
        filename = os.path.basename(file_path).lower()
        
        if any(keyword in filename for keyword in ['torch', 'pytorch']):
            return 'pytorch'
        elif any(keyword in filename for keyword in ['tensorflow', 'tf']):
            return 'tensorflow'
        elif any(keyword in filename for keyword in ['keras']):
            return 'keras'
        elif any(keyword in filename for keyword in ['sklearn', 'scikit']):
            return 'scikit-learn'
        elif any(keyword in filename for keyword in ['transformers', 'huggingface']):
            return 'transformers'
        elif any(keyword in filename for keyword in ['openai']):
            return 'openai'
        elif any(keyword in filename for keyword in ['anthropic']):
            return 'anthropic'
        elif any(keyword in filename for keyword in ['langchain']):
            return 'langchain'
        elif any(keyword in filename for keyword in ['fastai']):
            return 'fastai'
        elif any(keyword in filename for keyword in ['jax', 'flax']):
            return 'jax'
        elif any(keyword in filename for keyword in ['ray']):
            return 'ray'
        elif any(keyword in filename for keyword in ['mlflow']):
            return 'mlflow'
        elif any(keyword in filename for keyword in ['wandb']):
            return 'wandb'
        elif any(keyword in filename for keyword in ['dvc']):
            return 'dvc'
        elif any(keyword in filename for keyword in ['optuna']):
            return 'optuna'
        elif any(keyword in filename for keyword in ['datasets']):
            return 'datasets'
        elif any(keyword in filename for keyword in ['tokenizers']):
            return 'tokenizers'
        elif any(keyword in filename for keyword in ['accelerate']):
            return 'accelerate'
        elif any(keyword in filename for keyword in ['peft']):
            return 'peft'
        elif any(keyword in filename for keyword in ['trl']):
            return 'trl'
        elif any(keyword in filename for keyword in ['bitsandbytes']):
            return 'bitsandbytes'
        elif any(keyword in filename for keyword in ['deepspeed']):
            return 'deepspeed'
        elif any(keyword in filename for keyword in ['vllm']):
            return 'vllm'
        elif any(keyword in filename for keyword in ['triton']):
            return 'triton'
        elif any(keyword in filename for keyword in ['flash']):
            return 'flash'
        elif any(keyword in filename for keyword in ['mosaic']):
            return 'mosaic'
        elif any(keyword in filename for keyword in ['databricks']):
            return 'databricks'
        elif any(keyword in filename for keyword in ['snowflake']):
            return 'snowflake'
        else:
            return 'unknown'
    
    def _create_model_item(self, file_path: str, filename: str) -> Dict[str, Any]:
        """Create a model item from a model file"""
        framework = self._detect_framework_from_filename(file_path)
        return {
            'name': f"Model: {filename}",
            'type': 'model_file',
            'framework': framework,
            'description': f"AI/ML model file: {filename}",
            'path': file_path,
            'matched_keywords': [f"filename_pattern:{filename}"],
            'categorization_reason': f"File matches model pattern: {filename}",
            'metadata': {
                'filename': filename,
                'file_size': os.path.getsize(file_path),
                'file_extension': os.path.splitext(filename)[1]
            },
            'discovered_at': datetime.now(timezone.utc),
            'discovery_method': 'path_scanner',
            'tags': ['model', 'file', framework] if framework != 'unknown' else ['model', 'file']
        }
    
    def _create_config_item(self, file_path: str, filename: str) -> Dict[str, Any]:
        """Create a config item from a config file"""
        framework = self._detect_framework_from_filename(file_path)
        return {
            'name': f"Config: {filename}",
            'type': 'config_file',
            'framework': framework,
            'description': f"AI/ML configuration file: {filename}",
            'path': file_path,
            'metadata': {
                'filename': filename,
                'file_size': os.path.getsize(file_path),
                'file_extension': os.path.splitext(filename)[1]
            },
            'discovered_at': datetime.now(timezone.utc),
            'discovery_method': 'path_scanner',
            'tags': ['config', 'file', framework] if framework != 'unknown' else ['config', 'file']
        }
    
    def _create_service_item(self, file_path: str, filename: str) -> Dict[str, Any]:
        """Create a service item from a service file"""
        framework = self._detect_framework_from_filename(file_path)
        return {
            'name': f"Service: {filename}",
            'type': 'service_file',
            'framework': framework,
            'description': f"AI/ML service file: {filename}",
            'path': file_path,
            'matched_keywords': [f"filename_pattern:{filename}", f"ai_content:true"],
            'categorization_reason': f"File matches service pattern and contains AI content: {filename}",
            'metadata': {
                'filename': filename,
                'file_size': os.path.getsize(file_path),
                'file_extension': os.path.splitext(filename)[1]
            },
            'discovered_at': datetime.now(timezone.utc),
            'discovery_method': 'path_scanner',
            'tags': ['service', 'file', framework] if framework != 'unknown' else ['service', 'file']
        }
    
    def _analyze_requirements_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Analyze a requirements.txt file for AI/ML packages"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Parse requirements and find AI/ML packages
            ai_packages = self._parse_requirements_for_ai_packages(content)
            
            if not ai_packages:
                return None
            
            # Determine the primary framework based on found packages
            primary_framework = self._detect_primary_framework_from_packages(ai_packages)
            
            return {
                'name': f"AI Dependencies in {os.path.basename(file_path)}",
                'type': 'ai_dependencies',
                'framework': primary_framework,
                'description': f"Requirements file containing {len(ai_packages)} AI/ML packages: {', '.join(ai_packages[:5])}{'...' if len(ai_packages) > 5 else ''}",
                'path': file_path,
                'metadata': {
                    'filename': os.path.basename(file_path),
                    'file_size': os.path.getsize(file_path),
                    'ai_packages': ai_packages,
                    'total_ai_packages': len(ai_packages),
                    'primary_framework': primary_framework
                },
                'discovered_at': datetime.now(timezone.utc),
                'discovery_method': 'requirements_analysis',
                'tags': ['requirements', 'dependencies', 'ai', 'ml', primary_framework] if primary_framework != 'unknown' else ['requirements', 'dependencies', 'ai', 'ml']
            }
            
        except Exception as e:
            logger.debug(f"Error analyzing requirements file {file_path}: {e}")
            return None
    
    def _parse_requirements_for_ai_packages(self, content: str) -> List[str]:
        """Parse requirements.txt content to find AI/ML packages"""
        ai_packages = []
        
        # AI/ML package keywords (specific AI/ML frameworks only)
        ai_keywords = [
            'torch', 'pytorch', 'tensorflow', 'keras', 'sklearn', 'scikit-learn', 'pandas', 'numpy',
            'transformers', 'huggingface', 'openai', 'anthropic', 'cohere', 'langchain', 'llama',
            'gpt', 'bert', 'roberta', 't5', 'gpt2', 'tensorboard', 'wandb', 'mlflow', 'dvc', 'optuna',
            'lightgbm', 'xgboost', 'catboost', 'fastai', 'jax', 'flax', 'einops', 'datasets', 
            'tokenizers', 'accelerate', 'peft', 'bitsandbytes', 'deepspeed', 'vllm', 'triton', 
            'flash', 'mosaic', 'chroma', 'pinecone', 'weaviate', 'streamlit', 'gradio', 
            'jupyter', 'ipython', 'notebook', 'plotly', 'seaborn', 'matplotlib', 'scipy', 
            'statsmodels', 'opencv', 'pillow', 'imageio', 'albumentations', 'torchvision',
            'torchaudio', 'timm', 'detectron2', 'mmcv', 'mmdet', 'mmseg', 'mmcls', 'mmpose'
        ]
        
        for line in content.split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Extract package name (before version specifiers)
            package_name = line.split('==')[0].split('>=')[0].split('<=')[0].split('>')[0].split('<')[0].split('~')[0].split('!')[0].strip()
            
            # Check if package contains AI keywords
            package_lower = package_name.lower()
            if any(keyword in package_lower for keyword in ai_keywords):
                ai_packages.append(package_name)
        
        return ai_packages
    
    def _detect_primary_framework_from_packages(self, packages: List[str]) -> str:
        """Detect the primary AI/ML framework from a list of packages"""
        package_lower = [pkg.lower() for pkg in packages]
        
        # Priority order for framework detection
        if any('torch' in pkg or 'pytorch' in pkg for pkg in package_lower):
            return 'pytorch'
        elif any('tensorflow' in pkg or 'tf' in pkg for pkg in package_lower):
            return 'tensorflow'
        elif any('keras' in pkg for pkg in package_lower):
            return 'keras'
        elif any('sklearn' in pkg or 'scikit' in pkg for pkg in package_lower):
            return 'scikit-learn'
        elif any('transformers' in pkg or 'huggingface' in pkg for pkg in package_lower):
            return 'transformers'
        elif any('openai' in pkg for pkg in package_lower):
            return 'openai'
        elif any('anthropic' in pkg for pkg in package_lower):
            return 'anthropic'
        elif any('langchain' in pkg for pkg in package_lower):
            return 'langchain'
        elif any('fastai' in pkg for pkg in package_lower):
            return 'fastai'
        elif any('jax' in pkg or 'flax' in pkg for pkg in package_lower):
            return 'jax'
        elif any('ray' in pkg for pkg in package_lower):
            return 'ray'
        elif any('mlflow' in pkg for pkg in package_lower):
            return 'mlflow'
        elif any('wandb' in pkg for pkg in package_lower):
            return 'wandb'
        elif any('streamlit' in pkg for pkg in package_lower):
            return 'streamlit'
        elif any('gradio' in pkg for pkg in package_lower):
            return 'gradio'
        else:
            return 'unknown'
    
    def _deduplicate_items(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate items based on unique identifiers"""
        seen = set()
        unique_items = []
        
        for item in items:
            # Create unique identifier based on type and path
            if item.get('type') == 'python_package':
                # For Python packages, use package_path from metadata
                unique_id = item.get('metadata', {}).get('package_path', '')
                if not unique_id:
                    unique_id = item.get('name', '')
            else:
                # For other items, use path or name
                unique_id = item.get('path', '') or item.get('name', '')
            
            if unique_id and unique_id not in seen:
                seen.add(unique_id)
                unique_items.append(item)
        
        return unique_items

    def get_last_paths_scanned(self) -> List[str]:
        """Return the concrete paths scanned in the last invocation."""
        try:
            return list(self.last_paths_scanned)
        except Exception:
            return []

    def _strip_comments(self, content: str, file_path: str) -> str:
        """Remove comments from source content based on file extension.
        Supports Python, JS/TS, JSON (lenient), YAML.
        Falls back to returning original content on error.
        """
        try:
            ext = os.path.splitext(file_path)[1].lower()
            stripped = content

            # Block comments for JS/TS/C-style: /* ... */
            if ext in ['.js', '.ts', '.tsx', '.jsx', '.java', '.c', '.cpp', '.h', '.rs']:
                stripped = re.sub(r"/\*.*?\*/", " ", stripped, flags=re.DOTALL)
                # Line comments //...
                stripped = re.sub(r"(^|\s)//.*$", " ", stripped, flags=re.MULTILINE)

            # Python/YAML line comments: # ... (avoid shebang)
            if ext in ['.py', '.pyw', '.yaml', '.yml']:
                lines = []
                for line in stripped.splitlines():
                    if line.lstrip().startswith('#'):
                        lines.append('')
                    else:
                        # remove inline python comments that are not in strings (simple heuristic)
                        parts = re.split(r"(?<!['\"])#", line, maxsplit=1)
                        lines.append(parts[0])
                stripped = "\n".join(lines)

            # JSON: strip // and /* */ if present (some files use it)
            if ext in ['.json']:
                stripped = re.sub(r"/\*.*?\*/", " ", stripped, flags=re.DOTALL)
                stripped = re.sub(r"(^|\s)//.*$", " ", stripped, flags=re.MULTILINE)

            return stripped
        except Exception:
            return content
