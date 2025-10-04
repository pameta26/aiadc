import socket
import asyncio
import aiohttp
from typing import List, Dict, Any
from datetime import datetime
from .base_scanner import BaseScanner
from ..config.config_manager import config_manager

class PortScanner(BaseScanner):
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Load scanner-specific configuration
        scanner_config = config_manager.get_scanner_config('port')
        self.target_hosts = scanner_config.get('target_hosts', ['localhost', '127.0.0.1'])
        self.timeout = scanner_config.get('timeout', 2)
        self.max_concurrent = scanner_config.get('max_concurrent', 50)
        self.ai_ports = scanner_config.get('ai_ports', {})
        self.service_endpoints = scanner_config.get('service_endpoints', [])
        # Load AI stack configuration from system_config
        try:
            service_paths_cfg = config_manager.get_scanner_config('service_paths') or {}
            ai_stack_candidate = service_paths_cfg.get('ai_stack') if isinstance(service_paths_cfg, dict) else {}
            ai_stack_config = ai_stack_candidate or {}
        except Exception:
            ai_stack_config = {}
        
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
        # Filter out infra services from configured ai_ports at load time
        if isinstance(self.ai_ports, dict):
            self.ai_ports = {
                port: info for port, info in self.ai_ports.items()
                if str(info.get('service', '')).lower() not in self.exclusions
            }
    
    async def scan(self) -> List[Dict[str, Any]]:
        """Scan for AI services on common ports"""
        discovered_agents = []
        
        # Create semaphore to limit concurrent connections
        semaphore = asyncio.Semaphore(self.max_concurrent)
        
        tasks = []
        for host in self.target_hosts:
            for port, service_info in self.ai_ports.items():
                task = self._check_port_with_semaphore(semaphore, host, port, service_info)
                tasks.append(task)
        
        # Run all port checks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, dict) and result:
                discovered_agents.append(result)
            elif isinstance(result, Exception):
                self.logger.debug(f"Port check failed", error=str(result))
        
        return discovered_agents
    
    async def _check_port_with_semaphore(self, semaphore: asyncio.Semaphore, host: str, port: int, service_info: Dict[str, str]) -> Dict[str, Any]:
        """Check port with semaphore to limit concurrent connections"""
        async with semaphore:
            return await self._check_port(host, port, service_info)
    
    async def _check_port(self, host: str, port: int, service_info: Dict[str, str]) -> Dict[str, Any]:
        """Check if a port is open and identify the service"""
        try:
            service_name = service_info['service']
            service_type = service_info['type']
            
            # Skip if it's an infrastructure component
            if any(infra in service_name.lower() for infra in self.exclusions):
                return None
            
            # Only include AI/ML specific services
            ai_ml_services = [
                'tensorflow', 'pytorch', 'huggingface', 'transformers', 'openai', 'anthropic',
                'cohere', 'langchain', 'streamlit', 'gradio', 'mlflow', 'wandb', 'onnx',
                'safetensors', 'jupyter', 'ipython', 'notebook', 'chroma', 'pinecone',
                'weaviate', 'qdrant', 'milvus', 'faiss', 'bentoml', 'cortex', 'triton',
                'sagemaker', 'vertex-ai', 'azure-ml', 'databricks', 'snowflake'
            ]
            
            # Skip if it's not an AI/ML service
            if not any(ai_service in service_name.lower() for ai_service in ai_ml_services):
                return None
            
            # Check if port is open
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(host, port),
                timeout=self.timeout
            )
            writer.close()
            await writer.wait_closed()
            
            # Try to identify the service
            service_details = await self._identify_service(host, port)
            
            return {
                'name': f"{service_info['service']}_{host}_{port}",
                'type': service_info['type'],
                'provider': service_info['service'],
                'framework': service_info['service'],
                'endpoints': [f"http://{host}:{port}"],
                'metadata': {
                    'host': host,
                    'port': port,
                    'service_type': service_info['service'],
                    'status': 'open',
                    'service_details': service_details
                }
            }
            
        except (asyncio.TimeoutError, ConnectionRefusedError, OSError) as e:
            return None
    
    async def _identify_service(self, host: str, port: int) -> Dict[str, Any]:
        """Identify the specific service running on the port"""
        service_info = {}
        
        try:
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                # Try common AI service endpoints
                endpoints_to_try = self.service_endpoints
                
                for endpoint in endpoints_to_try:
                    try:
                        url = f"http://{host}:{port}{endpoint}"
                        async with session.get(url) as response:
                            if response.status in [200, 404, 401, 403]:  # 404/401/403 still indicate service is running
                                service_info[endpoint] = {
                                    'status': response.status,
                                    'content_type': response.headers.get('content-type', ''),
                                    'content_length': response.headers.get('content-length', ''),
                                    'server': response.headers.get('server', '')
                                }
                                
                                # Try to get response content for certain endpoints
                                if endpoint in ['/docs', '/swagger', '/', '/api/v1/models'] and response.status == 200:
                                    try:
                                        content = await response.text()
                                        if content:
                                            service_info[endpoint]['content_preview'] = content[:500]
                                    except Exception:
                                        pass
                                        
                    except Exception:
                        continue
                        
        except Exception as e:
            service_info['error'] = str(e)
        
        return service_info
    
    def get_scanner_type(self) -> str:
        return "port"
    
    def get_port_count(self) -> int:
        """Get total number of ports to scan"""
        return len(self.ai_ports) * len(self.target_hosts)
