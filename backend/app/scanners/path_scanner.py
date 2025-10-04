"""
Path Scanner for AI Agent Discovery
Recursively scans custom service paths to discover AI agents and models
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

class PathScanner(BaseScanner):
    """
    Scanner that recursively searches custom service paths for AI agents and models
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Load scanner-specific configuration
        scanner_config = config_manager.get_scanner_config('service_paths') or {}
        self.service_paths = scanner_config.get('service_paths', [])
        self.model_file_patterns = scanner_config.get('model_file_patterns', [])
        # Load AI stack configuration from system_config
        ai_stack_config = (scanner_config.get('ai_stack') or {}) if isinstance(scanner_config, dict) else {}
        
        # Get infrastructure components to exclude
        self.exclusions = set(ai_stack_config.get('infrastructure_components', [
            'celery', 'redis', 'mongodb', 'postgresql', 'mysql', 'neo4j',
            'nginx', 'apache', 'nodejs', 'express', 'react', 'vue', 'angular',
            'docker', 'kubernetes', 'k8s', 'helm', 'terraform', 'ansible',
            'rabbitmq', 'kafka', 'elasticsearch', 'kibana', 'logstash',
            'prometheus', 'grafana', 'influxdb', 'zookeeper', 'consul',
            'vault', 'nomad', 'airflow', 'prefect', 'dask', 'ray',
            'celery_flower', 'uvicorn', 'gunicorn'
        ]))
        self.config_file_patterns = scanner_config.get('config_file_patterns', [])
        self.framework_indicators = scanner_config.get('framework_indicators', {})
        self.max_depth = scanner_config.get('max_depth', 3)
        self.follow_symlinks = scanner_config.get('follow_symlinks', False)
        self.scan_hidden_dirs = scanner_config.get('scan_hidden_dirs', False)
        self.max_file_size_mb = scanner_config.get('max_file_size_mb', 100)
        self.exclude_patterns = scanner_config.get('exclude_patterns', [])
        self.enable_content_analysis = scanner_config.get('enable_content_analysis', True)
        self.timeout_seconds = scanner_config.get('timeout_seconds', 10)  # Reduced from 30 to 10 seconds
        
        # Load service discovery paths for Python environments
        self.service_discovery_paths = scanner_config.get('service_discovery_paths', {})
        self.python_environments = self.service_discovery_paths.get('python_environments', [])
        self.application_dirs = self.service_discovery_paths.get('application_dirs', [])
        
        # Also check if service_discovery_paths is nested under service_paths
        if not self.service_discovery_paths and 'service_paths' in scanner_config:
            service_paths_config = scanner_config['service_paths']
            if isinstance(service_paths_config, dict) and 'service_discovery_paths' in service_paths_config:
                nested_discovery_paths = service_paths_config['service_discovery_paths']
                self.python_environments = nested_discovery_paths.get('python_environments', [])
                self.application_dirs = nested_discovery_paths.get('application_dirs', [])
                self.service_discovery_paths = nested_discovery_paths
        
        # Combine all paths to scan
        self.all_scan_paths = self.service_paths + self.python_environments + self.application_dirs
        
    async def scan(self) -> List[Dict[str, Any]]:
        """Scan configured service paths for AI agents and models using parallel processing"""
        discovered_items = []
        
        try:
            # Filter out large system directories and non-existent paths
            valid_paths = []
            for service_path in self.all_scan_paths:
                if not os.path.exists(service_path):
                    logger.warning(f"Service path does not exist: {service_path}")
                    continue
                
                # Skip only extremely large system directories that are likely to timeout
                # Allow scanning of important AI-related directories
                if service_path in ['/usr', '/proc', '/sys', '/dev']:
                    logger.info(f"Skipping large system directory: {service_path}")
                    continue
                
                valid_paths.append(service_path)
            
            if not valid_paths:
                logger.warning("No valid service paths to scan")
                return []
            
            logger.info(f"Scanning {len(valid_paths)} service paths in parallel (max 5 threads)")
            
            # Use ThreadPoolExecutor for parallel path scanning with max 5 threads
            with ThreadPoolExecutor(max_workers=5) as executor:
                # Create tasks for each path
                loop = asyncio.get_event_loop()
                tasks = []
                
                for service_path in valid_paths:
                    task = loop.run_in_executor(
                        executor, 
                        self._scan_path_sync, 
                        service_path
                    )
                    tasks.append((service_path, task))
                
                # Wait for all tasks to complete with timeout
                for service_path, task in tasks:
                    try:
                        path_items = await asyncio.wait_for(task, timeout=self.timeout_seconds)
                        logger.debug(f"Path items type: {type(path_items)}, length: {len(path_items) if isinstance(path_items, (list, dict)) else 'N/A'}")
                        if isinstance(path_items, list):
                            discovered_items.extend(path_items)
                        else:
                            logger.error(f"Expected list but got {type(path_items)} for path {service_path}")
                            if isinstance(path_items, dict):
                                discovered_items.append(path_items)
                        logger.info(f"Completed scanning {service_path}, found {len(path_items) if isinstance(path_items, list) else 1} items")
                    except asyncio.TimeoutError:
                        logger.warning(f"Timeout scanning path {service_path} after {self.timeout_seconds}s, skipping")
                        continue
                    except Exception as e:
                        logger.error(f"Error scanning path {service_path}: {e}")
                        import traceback
                        logger.error(f"Traceback: {traceback.format_exc()}")
                        continue
            
            # Scan Python environments for installed packages
            python_packages = await self._scan_python_environments()
            discovered_items.extend(python_packages)
            
            # Deduplicate discovered items
            discovered_items = self._deduplicate_items(discovered_items)
            
            logger.info(f"Path scanner found {len(discovered_items)} items")
            return discovered_items
            
        except Exception as e:
            logger.error(f"Path scanner failed: {e}")
            return []
    
    async def _scan_python_environments(self) -> List[Dict[str, Any]]:
        """Scan Python environments for installed AI/ML packages"""
        discovered_packages = []
        
        try:
            logger.info(f"Scanning {len(self.python_environments)} Python environment paths")
            for env_path in self.python_environments:
                # Expand wildcards in paths
                expanded_paths = self._expand_path_patterns(env_path)
                logger.info(f"Expanded {env_path} to {len(expanded_paths)} paths")
                
                for expanded_path in expanded_paths:
                    if os.path.exists(expanded_path):
                        logger.info(f"Scanning Python environment: {expanded_path}")
                        packages = await self._scan_python_env_directory(expanded_path)
                        logger.info(f"Found {len(packages)} packages in {expanded_path}")
                        discovered_packages.extend(packages)
                    else:
                        logger.debug(f"Python environment path does not exist: {expanded_path}")
                        
        except Exception as e:
            logger.error(f"Error scanning Python environments: {e}")
            
        logger.info(f"Total Python packages discovered: {len(discovered_packages)}")
        return discovered_packages
    
    def _expand_path_patterns(self, path_pattern: str) -> List[str]:
        """Expand wildcard patterns in paths"""
        import glob
        if '*' in path_pattern:
            return glob.glob(path_pattern)
        return [path_pattern]
    
    async def _scan_python_env_directory(self, env_path: str) -> List[Dict[str, Any]]:
        """Scan a specific Python environment directory for installed packages"""
        packages = []
        
        try:
            # Check if this is already a site-packages directory
            if 'site-packages' in env_path or 'dist-packages' in env_path:
                logger.info(f"Scanning site-packages directory directly: {env_path}")
                packages.extend(await self._scan_site_packages(env_path, env_path))
            else:
                # Look for site-packages directory
                site_packages_paths = [
                    os.path.join(env_path, "lib", "python*", "site-packages"),
                    os.path.join(env_path, "lib", "site-packages"),
                    os.path.join(env_path, "site-packages"),
                    os.path.join(env_path, "lib", "python*", "dist-packages"),
                    os.path.join(env_path, "lib", "dist-packages"),
                    os.path.join(env_path, "dist-packages")
                ]
                
                for site_packages_pattern in site_packages_paths:
                    site_packages_dirs = glob.glob(site_packages_pattern)
                    for site_packages_dir in site_packages_dirs:
                        if os.path.exists(site_packages_dir):
                            logger.info(f"Found site-packages directory: {site_packages_dir}")
                            packages.extend(await self._scan_site_packages(site_packages_dir, env_path))
                        
        except Exception as e:
            logger.error(f"Error scanning Python env directory {env_path}: {e}")
            
        return packages
    
    async def _scan_site_packages(self, site_packages_dir: str, env_path: str) -> List[Dict[str, Any]]:
        """Scan site-packages directory for AI/ML packages"""
        packages = []
        
        try:
            logger.info(f"Scanning site-packages directory: {site_packages_dir}")
            # AI/ML package patterns to look for (enhanced)
            ai_package_patterns = [
                # Core ML frameworks
                'tensorflow*', 'torch*', 'pytorch*', 'transformers*', 'huggingface*',
                'scikit-learn*', 'sklearn*', 'xgboost*', 'lightgbm*', 'catboost*',
                'pytorch-lightning*', 'lightning*', 'torchvision*', 'torchaudio*',
                
                # AI/LLM APIs and clients
                'openai*', 'anthropic*', 'cohere*', 'replicate*', 'together*',
                'groq*', 'mistral*', 'aleph-alpha*', 'nomic*', 'mosaic*',
                'ai21*', 'eleutherai*', 'perplexity*', 'claude*', 'gpt*',
                
                # Agent frameworks
                'langchain*', 'langgraph*', 'langsmith*', 'langserve*',
                'crewai*', 'autogen*', 'mem0*', 'chroma*', 'pinecone*',
                'weaviate*', 'qdrant*', 'milvus*', 'faiss*', 'annoy*',
                
                # Web frameworks for AI
                'streamlit*', 'gradio*', 'fastapi*', 'flask*', 'django*',
                'dash*', 'plotly*', 'bokeh*', 'panel*', 'voila*',
                
                # Data science and visualization
                'pandas*', 'numpy*', 'scipy*', 'matplotlib*', 'seaborn*',
                'plotly*', 'bokeh*', 'altair*', 'pyplot*', 'seaborn*',
                
                # Jupyter and development
                'jupyter*', 'ipython*', 'notebook*', 'jupyterlab*', 'jupyterhub*',
                'ipykernel*', 'jupyter-client*', 'jupyter-server*', 'nbconvert*',
                
                # ML platforms and tools
                'mlflow*', 'wandb*', 'neptune*', 'optuna*', 'hyperopt*',
                
                # Model optimization and deployment
                'onnx*', 'coreml*', 'tensorrt*', 'openvino*', 'safetensors*',
                'accelerate*', 'datasets*', 'tokenizers*', 'diffusers*',
                'stable-diffusion*', 'controlnet*', 'lora*', 'peft*',
                
                # Vector databases and embeddings
                'chroma*', 'pinecone*', 'weaviate*', 'qdrant*', 'milvus*',
                'faiss*', 'annoy*', 'hnswlib*', 'nmslib*', 'scann*',
                
                # Cloud and enterprise AI/ML
                'databricks*', 'snowflake*', 'aws*', 'azure*', 'gcp*',
                'kubeflow*', 'kfp*', 'katib*', 'seldon*',
                'bentoml*', 'cortex*', 'triton*', 'tensorflow-serving*'
            ]
            
            logger.info(f"Looking for {len(ai_package_patterns)} AI/ML package patterns")
            for pattern in ai_package_patterns:
                package_dirs = glob.glob(os.path.join(site_packages_dir, pattern))
                if package_dirs:
                    logger.info(f"Pattern {pattern} matched {len(package_dirs)} directories")
                for package_dir in package_dirs:
                    if os.path.isdir(package_dir):
                        logger.info(f"Analyzing package directory: {package_dir}")
                        package_info = await self._analyze_python_package(package_dir, env_path)
                        if package_info:
                            logger.info(f"Found package: {package_info.get('name')} ({package_info.get('type')})")
                            packages.append(package_info)
                        else:
                            logger.debug(f"No package info for: {package_dir}")
                            
        except Exception as e:
            logger.error(f"Error scanning site-packages {site_packages_dir}: {e}")
            
        logger.info(f"Found {len(packages)} packages in {site_packages_dir}")
        return packages
    
    async def _analyze_python_package(self, package_dir: str, env_path: str) -> Dict[str, Any]:
        """Analyze a Python package directory to extract AI/ML information"""
        try:
            package_name = os.path.basename(package_dir)
            
            # Determine package type and framework
            package_type = "unknown"
            framework = "unknown"
            
            # Check for specific AI/ML frameworks
            if any(fw in package_name.lower() for fw in ['tensorflow', 'tf']):
                package_type = "ml_framework"
                framework = "tensorflow"
            elif any(fw in package_name.lower() for fw in ['torch', 'pytorch']):
                package_type = "ml_framework"
                framework = "pytorch"
            elif any(fw in package_name.lower() for fw in ['transformers', 'huggingface']):
                package_type = "nlp_framework"
                framework = "huggingface"
            elif any(fw in package_name.lower() for fw in ['openai']):
                package_type = "api_client"
                framework = "openai"
            elif any(fw in package_name.lower() for fw in ['anthropic']):
                package_type = "api_client"
                framework = "anthropic"
            elif any(fw in package_name.lower() for fw in ['langchain', 'langgraph']):
                package_type = "agent_framework"
                framework = "langchain"
            elif any(fw in package_name.lower() for fw in ['streamlit']):
                package_type = "ui_framework"
                framework = "streamlit"
            elif any(fw in package_name.lower() for fw in ['gradio']):
                package_type = "ui_framework"
                framework = "gradio"
            elif any(fw in package_name.lower() for fw in ['fastapi']):
                package_type = "web_framework"
                framework = "fastapi"
            elif any(fw in package_name.lower() for fw in ['flask']):
                package_type = "web_framework"
                framework = "flask"
            elif any(fw in package_name.lower() for fw in ['mlflow']):
                package_type = "ml_platform"
                framework = "mlflow"
            elif any(fw in package_name.lower() for fw in ['jupyter', 'ipython']):
                package_type = "development_environment"
                framework = "jupyter"
            else:
                package_type = "python_package"
                framework = "python"
            
            # Get package version if available
            version = "unknown"
            try:
                # Look for version info in package metadata
                version_files = ['__init__.py', 'version.py', 'VERSION', 'PKG-INFO']
                for version_file in version_files:
                    version_path = os.path.join(package_dir, version_file)
                    if os.path.exists(version_path):
                        with open(version_path, 'r') as f:
                            content = f.read()
                            # Simple version extraction
                            import re
                            version_match = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', content)
                            if version_match:
                                version = version_match.group(1)
                                break
            except:
                pass
            
            return {
                'name': package_name,
                'type': package_type,
                'framework': framework,
                'version': version,
                'description': f"Python package: {package_name}",
                'endpoint': '',
                'metadata': {
                    'package_path': package_dir,
                    'environment_path': env_path,
                    'package_type': 'python_package',
                    'installation_method': 'pip/conda',
                    'discovered_at': datetime.now(timezone.utc).isoformat()
                },
                'discovered_at': datetime.now(timezone.utc),
                'last_seen': datetime.now(timezone.utc),
                'discovery_method': 'python_environment_scan',
                'tags': ['python', 'package', framework, package_type],
                'status': 'installed'
            }
            
        except Exception as e:
            logger.error(f"Error analyzing Python package {package_dir}: {e}")
            return None
    
    def _scan_path_sync(self, root_path: str) -> List[Dict[str, Any]]:
        """Synchronously scan a single path (for use with ThreadPoolExecutor)"""
        items = []
        try:
            result = self._scan_path_recursive(root_path, 0)
            # Ensure we always return a list
            if isinstance(result, list):
                items = result
            elif isinstance(result, dict):
                items = [result]
            else:
                logger.error(f"Unexpected return type from _scan_path_recursive: {type(result)}")
                items = []
            logger.debug(f"_scan_path_sync returning {type(items)} with {len(items)} items for {root_path}")
        except Exception as e:
            logger.error(f"Error in sync scan of {root_path}: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
        return items
    
    def _scan_path_recursive(self, root_path: str, current_depth: int = 0) -> List[Dict[str, Any]]:
        """Recursively scan a single path synchronously with zip file support"""
        items = []
        
        if current_depth > self.max_depth:
            return items
        
        try:
            path_obj = Path(root_path)
            
            # Skip if path doesn't exist or is excluded
            if not path_obj.exists() or self._is_excluded(str(path_obj)):
                return items
            
            # Scan current directory for AI-related files
            directory_analysis = self._analyze_directory_sync(path_obj)
            if directory_analysis:
                items.append(directory_analysis)
            
            # Recursively scan subdirectories and files
            if path_obj.is_dir():
                try:
                    for item in path_obj.iterdir():
                        if item.is_dir():
                            # Skip hidden directories unless configured to scan them
                            if item.name.startswith('.') and not self.scan_hidden_dirs:
                                continue
                            
                            # Skip symbolic links unless configured to follow them
                            if item.is_symlink() and not self.follow_symlinks:
                                continue
                            
                            # Recursively scan subdirectory
                            sub_items = self._scan_path_recursive(str(item), current_depth + 1)
                            items.extend(sub_items)
                        
                        elif item.is_file():
                            # Check if it's a compressed file and scan it
                            if self._is_compressed_file(item):
                                compressed_items = self._scan_compressed_file(item)
                                logger.debug(f"Compressed file {item} returned {type(compressed_items)} with {len(compressed_items) if isinstance(compressed_items, list) else 'N/A'} items")
                                if isinstance(compressed_items, list):
                                    items.extend(compressed_items)
                                else:
                                    logger.error(f"Expected list from _scan_compressed_file but got {type(compressed_items)}")
                                    if isinstance(compressed_items, dict):
                                        items.append(compressed_items)
                            
                except PermissionError:
                    logger.warning(f"Permission denied accessing: {path_obj}")
                except Exception as e:
                    logger.error(f"Error scanning directory {path_obj}: {e}")
        
        except Exception as e:
            logger.error(f"Error in _scan_path_recursive for {root_path}: {e}")
        
        return items
    
    def _analyze_directory_sync(self, directory: Path) -> Optional[Dict[str, Any]]:
        """Synchronously analyze a directory for AI services, models, and configurations"""
        try:
            ai_indicators = {
                'model_files': [],
                'config_files': [],
                'framework_files': {},
                'service_files': [],
                'total_files': 0
            }
            
            detected_frameworks = set()
            service_type = 'unknown'
            
            # Scan files in directory
            for file_path in directory.iterdir():
                if file_path.is_file():
                    ai_indicators['total_files'] += 1
                    
                    # Check if file matches AI patterns
                    if self._matches_ai_pattern(file_path.name):
                        if self._is_model_file(file_path.name):
                            ai_indicators['model_files'].append(file_path.name)
                        elif self._is_config_file(file_path.name):
                            ai_indicators['config_files'].append(file_path.name)
                        elif self._is_service_file(file_path.name):
                            ai_indicators['service_files'].append(file_path.name)
                        
                        # Detect framework from filename
                        framework = self._detect_framework_from_filename(file_path.name)
                        if framework:
                            detected_frameworks.add(framework)
                            if framework not in ai_indicators['framework_files']:
                                ai_indicators['framework_files'][framework] = []
                            ai_indicators['framework_files'][framework].append(file_path.name)
            
            # Determine service type based on findings
            if ai_indicators['model_files']:
                service_type = 'ai_model_service'
            elif ai_indicators['framework_files']:
                service_type = 'ai_framework_service'
            elif ai_indicators['config_files']:
                service_type = 'ai_config_service'
            elif ai_indicators['service_files']:
                service_type = 'ai_service'
            
            # Only return analysis if we found AI-related content
            if (ai_indicators['model_files'] or 
                ai_indicators['config_files'] or 
                ai_indicators['framework_files'] or 
                ai_indicators['service_files']):
                
                return {
                    'agent_id': f"path_{hash(str(directory))}",
                    'name': f"AI Service at {directory.name}",
                    'type': service_type,
                    'provider': 'local_filesystem',
                    'status': 'discovered',
                    'description': f"AI service discovered in {directory}",
                    'endpoint': '',
                    'metadata': {
                        'directory_path': str(directory),
                        'detected_frameworks': list(detected_frameworks),
                        'ai_indicators': ai_indicators,
                        'service_type': service_type,
                        'discovered_at': datetime.now(timezone.utc).isoformat(),
                        'scan_depth': 0
                    },
                    'discovered_at': datetime.now(timezone.utc),
                    'last_seen': datetime.now(timezone.utc),
                    'discovery_method': 'path_scanner',
                    'tags': ['filesystem', 'local']
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error analyzing directory {directory}: {e}")
            return None
    
    def _is_compressed_file(self, file_path: Path) -> bool:
        """Check if file is a compressed archive"""
        compressed_extensions = {'.zip', '.tar', '.tar.gz', '.tgz', '.tar.bz2', '.tbz2', '.gz', '.bz2'}
        return file_path.suffix.lower() in compressed_extensions or file_path.name.endswith(('.tar.gz', '.tar.bz2'))
    
    def _scan_compressed_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """Scan contents of compressed files for AI-related content"""
        items = []
        
        try:
            if file_path.suffix.lower() == '.zip':
                items.extend(self._scan_zip_file(file_path))
            elif file_path.suffix.lower() in ['.tar', '.tar.gz', '.tgz', '.tar.bz2', '.tbz2']:
                items.extend(self._scan_tar_file(file_path))
            elif file_path.suffix.lower() in ['.gz', '.bz2']:
                items.extend(self._scan_compressed_text_file(file_path))
        except Exception as e:
            logger.error(f"Error scanning compressed file {file_path}: {e}")
        
        return items
    
    def _scan_zip_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """Scan ZIP file contents for AI-related files"""
        items = []
        
        try:
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                ai_files = []
                for file_info in zip_file.filelist:
                    if self._matches_ai_pattern(file_info.filename):
                        ai_files.append(file_info.filename)
                
                if ai_files:
                    items.append({
                        'agent_id': f"zip_{hash(str(file_path))}",
                        'name': f"AI Content in {file_path.name}",
                        'type': 'ai_archive',
                        'provider': 'local_filesystem',
                        'status': 'discovered',
                        'description': f"AI-related files found in ZIP archive: {file_path}",
                        'endpoint': '',
                        'metadata': {
                            'archive_path': str(file_path),
                            'archive_type': 'zip',
                            'ai_files': ai_files,
                            'total_files': len(ai_files),
                            'discovered_at': datetime.now(timezone.utc).isoformat()
                        },
                        'discovered_at': datetime.now(timezone.utc),
                        'last_seen': datetime.now(timezone.utc),
                        'discovery_method': 'path_scanner',
                        'tags': ['archive', 'compressed', 'local']
                    })
        except Exception as e:
            logger.error(f"Error scanning ZIP file {file_path}: {e}")
        
        return items
    
    def _scan_tar_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """Scan TAR file contents for AI-related files"""
        items = []
        
        try:
            mode = 'r'
            if file_path.suffix.lower() in ['.gz', '.tgz']:
                mode = 'r:gz'
            elif file_path.suffix.lower() in ['.bz2', '.tbz2']:
                mode = 'r:bz2'
            
            with tarfile.open(file_path, mode) as tar_file:
                ai_files = []
                for member in tar_file.getmembers():
                    if member.isfile() and self._matches_ai_pattern(member.name):
                        ai_files.append(member.name)
                
                if ai_files:
                    items.append({
                        'agent_id': f"tar_{hash(str(file_path))}",
                        'name': f"AI Content in {file_path.name}",
                        'type': 'ai_archive',
                        'provider': 'local_filesystem',
                        'status': 'discovered',
                        'description': f"AI-related files found in TAR archive: {file_path}",
                        'endpoint': '',
                        'metadata': {
                            'archive_path': str(file_path),
                            'archive_type': 'tar',
                            'ai_files': ai_files,
                            'total_files': len(ai_files),
                            'discovered_at': datetime.now(timezone.utc).isoformat()
                        },
                        'discovered_at': datetime.now(timezone.utc),
                        'last_seen': datetime.now(timezone.utc),
                        'discovery_method': 'path_scanner',
                        'tags': ['archive', 'compressed', 'local']
                    })
        except Exception as e:
            logger.error(f"Error scanning TAR file {file_path}: {e}")
        
        return items
    
    def _scan_compressed_text_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """Scan compressed text files for AI-related content"""
        items = []
        
        try:
            # Try to read the compressed file and check for AI keywords
            content = ""
            if file_path.suffix.lower() == '.gz':
                with gzip.open(file_path, 'rt', encoding='utf-8', errors='ignore') as f:
                    content = f.read(1024)  # Read first 1KB
            elif file_path.suffix.lower() == '.bz2':
                with bz2.open(file_path, 'rt', encoding='utf-8', errors='ignore') as f:
                    content = f.read(1024)  # Read first 1KB
            
            # Check for AI keywords in content
            ai_keywords = ['tensorflow', 'pytorch', 'huggingface', 'openai', 'anthropic', 'model', 'ai', 'ml']
            if any(keyword.lower() in content.lower() for keyword in ai_keywords):
                items.append({
                    'agent_id': f"compressed_{hash(str(file_path))}",
                    'name': f"AI Content in {file_path.name}",
                    'type': 'ai_compressed_file',
                    'provider': 'local_filesystem',
                    'status': 'discovered',
                    'description': f"AI-related content found in compressed file: {file_path}",
                    'endpoint': '',
                    'metadata': {
                        'file_path': str(file_path),
                        'file_type': 'compressed_text',
                        'ai_keywords_found': [kw for kw in ai_keywords if kw.lower() in content.lower()],
                        'discovered_at': datetime.now(timezone.utc).isoformat()
                    },
                    'discovered_at': datetime.now(timezone.utc),
                    'last_seen': datetime.now(timezone.utc),
                    'discovery_method': 'path_scanner',
                    'tags': ['compressed', 'text', 'local']
                })
        except Exception as e:
            logger.error(f"Error scanning compressed text file {file_path}: {e}")
        
        return items
    
    async def _analyze_directory(self, directory: Path) -> Optional[Dict[str, Any]]:
        """Analyze a directory for AI services, models, and configurations"""
        try:
            ai_indicators = {
                'model_files': [],
                'config_files': [],
                'framework_files': {},
                'service_files': [],
                'total_files': 0
            }
            
            detected_frameworks = set()
            service_type = 'unknown'
            
            # Scan files in directory
            for file_path in directory.iterdir():
                if file_path.is_file():
                    ai_indicators['total_files'] += 1
                    
                    # Check file size
                    try:
                        file_size_mb = file_path.stat().st_size / (1024 * 1024)
                        if file_size_mb > self.max_file_size_mb:
                            continue
                    except:
                        continue
                    
                    file_name = file_path.name.lower()
                    
                    # Check for model files
                    if any(fnmatch.fnmatch(file_name, pattern) for pattern in self.model_file_patterns):
                        ai_indicators['model_files'].append(file_name)
                    
                    # Check for config files
                    if any(fnmatch.fnmatch(file_name, pattern) for pattern in self.config_file_patterns):
                        ai_indicators['config_files'].append(file_name)
                        
                        # Analyze config file content if enabled
                        if self.enable_content_analysis:
                            config_analysis = await self._analyze_config_file(file_path)
                            if config_analysis:
                                detected_frameworks.update(config_analysis.get('frameworks', []))
                                if config_analysis.get('service_type'):
                                    service_type = config_analysis['service_type']
                    
                    # Check for framework indicators (only AI/ML frameworks)
                    for framework, indicators in self.framework_indicators.items():
                        # Skip infrastructure frameworks via exclusions from system_config
                        if framework.lower() in self.exclusions:
                            continue
                            
                        for indicator in indicators:
                            if indicator.lower() in file_name or indicator.lower() in str(file_path):
                                detected_frameworks.add(framework)
                                ai_indicators['framework_files'].setdefault(framework, []).append(file_name)
                    
                    # Check for service files
                    if file_name in ['main.py', 'app.py', 'server.py', 'api.py', 'service.py', 'run.py']:
                        ai_indicators['service_files'].append(file_name)
                        
                        # Analyze Python service file
                        if self.enable_content_analysis and file_path.suffix == '.py':
                            service_analysis = await self._analyze_python_file(file_path)
                            if service_analysis:
                                detected_frameworks.update(service_analysis.get('frameworks', []))
                                if service_analysis.get('service_type'):
                                    service_type = service_analysis['service_type']
            
            # Determine if this directory contains AI-related content
            has_ai_content = (
                len(ai_indicators['model_files']) > 0 or
                len(ai_indicators['config_files']) > 0 or
                len(detected_frameworks) > 0 or
                len(ai_indicators['service_files']) > 0
            )
            
            if not has_ai_content:
                return None
            
            # Create discovery result
            discovery_result = {
                'agent_id': f"path_scanner_{hash(str(directory))}",
                'name': f"AI Service at {directory.name}",
                'type': 'ai_service' if service_type == 'unknown' else service_type,
                'provider': 'local_filesystem',
                'framework': list(detected_frameworks)[0] if detected_frameworks else 'unknown',
                'status': 'discovered',
                'discovery_method': 'path_scanner',
                'path': str(directory),
                'metadata': {
                    'directory_path': str(directory),
                    'detected_frameworks': list(detected_frameworks),
                    'ai_indicators': ai_indicators,
                    'service_type': service_type,
                    'discovered_at': datetime.now(timezone.utc).isoformat(),
                    'scan_depth': len(directory.parts)
                },
                'tags': ['filesystem', 'local'] + list(detected_frameworks),
                'discovered_at': datetime.now(timezone.utc),
                'last_seen': datetime.now(timezone.utc)
            }
            
            return discovery_result
            
        except Exception as e:
            logger.error(f"Error analyzing directory {directory}: {e}")
            return None
    
    async def _analyze_config_file(self, config_file: Path) -> Optional[Dict[str, Any]]:
        """Analyze configuration file content for AI framework indicators"""
        try:
            content = config_file.read_text(encoding='utf-8', errors='ignore')
            frameworks = set()
            service_type = 'unknown'
            
            # Check for framework-specific content
            content_lower = content.lower()
            
            for framework, indicators in self.framework_indicators.items():
                for indicator in indicators:
                    if indicator.lower() in content_lower:
                        frameworks.add(framework)
            
            # Try to parse JSON/YAML for more specific information
            if config_file.suffix.lower() in ['.json']:
                try:
                    config_data = json.loads(content)
                    # Look for AI-specific configuration keys
                    if isinstance(config_data, dict):
                        if any(key in config_data for key in ['model', 'models', 'inference', 'transformers']):
                            service_type = 'ai_model_service'
                        elif any(key in config_data for key in ['api', 'server', 'host', 'port']):
                            service_type = 'ai_api_service'
                except:
                    pass
            
            return {
                'frameworks': list(frameworks),
                'service_type': service_type
            }
            
        except Exception as e:
            logger.debug(f"Could not analyze config file {config_file}: {e}")
            return None
    
    async def _analyze_python_file(self, python_file: Path) -> Optional[Dict[str, Any]]:
        """Analyze Python file for AI framework imports and service patterns"""
        try:
            content = python_file.read_text(encoding='utf-8', errors='ignore')
            frameworks = set()
            service_type = 'unknown'
            
            # Look for AI framework imports
            import_patterns = {
                'tensorflow': r'import\s+tensorflow|from\s+tensorflow',
                'pytorch': r'import\s+torch|from\s+torch',
                'huggingface': r'import\s+transformers|from\s+transformers',
                'scikit-learn': r'import\s+sklearn|from\s+sklearn',
                'fastapi': r'import\s+fastapi|from\s+fastapi|FastAPI\s*\(',
                'flask': r'import\s+flask|from\s+flask|Flask\s*\(',
                'gradio': r'import\s+gradio|from\s+gradio',
                'streamlit': r'import\s+streamlit|from\s+streamlit'
            }
            
            for framework, pattern in import_patterns.items():
                if re.search(pattern, content, re.IGNORECASE):
                    frameworks.add(framework)
            
            # Determine service type based on patterns
            if re.search(r'FastAPI\s*\(|app\s*=\s*FastAPI|@app\.(get|post|put|delete)', content):
                service_type = 'fastapi_service'
            elif re.search(r'Flask\s*\(|app\s*=\s*Flask|@app\.route', content):
                service_type = 'flask_service'
            elif re.search(r'gr\.Interface|gradio\.Interface|demo\.launch', content):
                service_type = 'gradio_service'
            elif re.search(r'st\.|streamlit\.|st\.write', content):
                service_type = 'streamlit_service'
            elif any(fw in frameworks for fw in ['tensorflow', 'pytorch', 'huggingface']):
                service_type = 'ai_model_service'
            
            return {
                'frameworks': list(frameworks),
                'service_type': service_type
            }
            
        except Exception as e:
            logger.debug(f"Could not analyze Python file {python_file}: {e}")
            return None
    
    def _is_excluded(self, path: str) -> bool:
        """Check if path should be excluded from scanning"""
        path_lower = path.lower()
        
        for pattern in self.exclude_patterns:
            if fnmatch.fnmatch(path_lower, pattern.lower()):
                return True
        
        return False
    
    def _matches_ai_pattern(self, filename: str) -> bool:
        """Check if a filename matches AI-related patterns"""
        filename_lower = filename.lower()
        
        # Check model file patterns
        for pattern in self.model_file_patterns:
            if fnmatch.fnmatch(filename_lower, pattern.lower()):
                return True
        
        # Check config file patterns
        for pattern in self.config_file_patterns:
            if fnmatch.fnmatch(filename_lower, pattern.lower()):
                return True
        
        # Check framework indicators
        for framework, indicators in self.framework_indicators.items():
            for indicator in indicators:
                if indicator.lower() in filename_lower:
                    return True
        
        return False
    
    def _is_model_file(self, filename: str) -> bool:
        """Check if a file is a model file"""
        filename_lower = filename.lower()
        
        # Check model file patterns
        for pattern in self.model_file_patterns:
            if fnmatch.fnmatch(filename_lower, pattern.lower()):
                return True
        
        return False

    def _is_config_file(self, filename: str) -> bool:
        """Check if a file is a config file"""
        filename_lower = filename.lower()
        for pattern in self.config_file_patterns:
            if fnmatch.fnmatch(filename_lower, pattern.lower()):
                return True
        return False

    def _detect_framework_from_filename(self, filename: str) -> str:
        """Detect framework from filename"""
        filename_lower = filename.lower()
        for framework, indicators in self.framework_indicators.items():
            for indicator in indicators:
                if indicator.lower() in filename_lower:
                    return framework
        return "unknown"

    def _is_service_file(self, filename: str) -> bool:
        """Check if a file is a service file"""
        filename_lower = filename.lower()
        service_patterns = [
            '*.service', '*.conf', '*.ini', '*.yaml', '*.yml', '*.json',
            'docker-compose.yml', 'docker-compose.yaml', 'Dockerfile',
            'requirements.txt', 'package.json', 'pom.xml', 'build.gradle',
            'Cargo.toml', 'go.mod', 'composer.json', 'Gemfile'
        ]
        for pattern in service_patterns:
            if fnmatch.fnmatch(filename_lower, pattern.lower()):
                return True
        return False
    
    def _deduplicate_items(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate discoveries based on path or package path"""
        seen_paths = set()
        unique_items = []
        
        for item in items:
            # For Python packages, use package_path from metadata
            if item.get('discovery_method') == 'python_environment_scan':
                path = item.get('metadata', {}).get('package_path', '')
            else:
                path = item.get('path', '')
            
            # Use name as fallback for deduplication
            if not path:
                path = item.get('name', '')
            
            if path not in seen_paths:
                seen_paths.add(path)
                unique_items.append(item)
        
        return unique_items
    
    def get_scanner_type(self) -> str:
        return "path_scanner"
