"""
Health Check Scanner for AI Agent Discovery
Scans standard health check endpoints to discover running AI/ML services
"""

import asyncio
import aiohttp
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from .base_scanner import BaseScanner
from ..config.config_manager import config_manager

class HealthCheckScanner(BaseScanner):
    """
    Scanner that checks standard health check endpoints to discover AI/ML services
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Load scanner-specific configuration
        scanner_config = config_manager.get_scanner_config('health_check')
        self.target_hosts = scanner_config.get('target_hosts', ['localhost'])
        self.timeout = scanner_config.get('timeout', 5)
        self.standard_endpoints = scanner_config.get('standard_endpoints', [])
        self.ai_specific_endpoints = scanner_config.get('ai_specific_endpoints', {})
        
    async def scan(self) -> List[Dict[str, Any]]:
        """Scan for AI services using health check endpoints"""
        discovered_agents = []
        
        # Create HTTP session with timeout
        timeout = aiohttp.ClientTimeout(total=self.timeout)
        
        async with aiohttp.ClientSession(timeout=timeout) as session:
            # Scan each target host
            for host in self.target_hosts:
                try:
                    # Check standard health endpoints
                    agents = await self._check_standard_endpoints(session, host)
                    discovered_agents.extend(agents)
                    
                    # Check AI-specific endpoints
                    agents = await self._check_ai_specific_endpoints(session, host)
                    discovered_agents.extend(agents)
                    
                except Exception as e:
                    self.logger.error(f"Error scanning host {host}", error=str(e))
        
        return discovered_agents
    
    async def _check_standard_endpoints(self, session: aiohttp.ClientSession, host: str) -> List[Dict[str, Any]]:
        """Check standard health check endpoints"""
        agents = []
        
        for endpoint in self.standard_endpoints:
            try:
                url = f"http://{host}{endpoint}"
                async with session.get(url) as response:
                    if response.status == 200:
                        agent = await self._parse_health_response(host, endpoint, response)
                        if agent:
                            agents.append(agent)
            except Exception as e:
                # Silently continue - endpoint not available
                pass
        
        return agents
    
    async def _check_ai_specific_endpoints(self, session: aiohttp.ClientSession, host: str) -> List[Dict[str, Any]]:
        """Check AI-specific endpoints"""
        agents = []
        
        for provider, endpoints in self.ai_specific_endpoints.items():
            for endpoint in endpoints:
                try:
                    url = f"http://{host}{endpoint}"
                    async with session.get(url) as response:
                        if response.status == 200:
                            agent = await self._parse_ai_response(host, endpoint, response, provider)
                            if agent:
                                agents.append(agent)
                except Exception as e:
                    # Silently continue - endpoint not available
                    pass
        
        return agents
    
    async def _parse_health_response(self, host: str, endpoint: str, response: aiohttp.ClientResponse) -> Optional[Dict[str, Any]]:
        """Parse standard health check response"""
        try:
            content_type = response.headers.get('content-type', '')
            text = await response.text()
            
            # Try to parse JSON response
            try:
                data = json.loads(text)
            except:
                data = {'raw_response': text}
            
            # Determine service type based on endpoint and response
            service_type = self._determine_service_type(endpoint, data, content_type)
            
            if service_type:
                return {
                    'agent_id': f"health_check_{host}_{endpoint.replace('/', '_')}",
                    'name': f"AI Service on {host}",
                    'type': 'ai_service',
                    'provider': service_type.get('provider', 'unknown'),
                    'framework': service_type.get('framework', 'unknown'),
                    'status': 'active',
                    'endpoint': f"http://{host}{endpoint}",
                    'description': f"AI service discovered via health check at {endpoint}",
                    'metadata': {
                        'host': host,
                        'endpoint': endpoint,
                        'response_data': data,
                        'content_type': content_type,
                        'discovery_method': 'health_check',
                        'discovered_at': datetime.now(timezone.utc).isoformat()
                    },
                    'tags': ['health_check', 'discovered', service_type.get('provider', 'unknown')],
                    'discovery_method': 'health_check'
                }
        except Exception as e:
            self.logger.error(f"Error parsing health response from {host}{endpoint}: {e}")
        
        return None
    
    async def _parse_ai_response(self, host: str, endpoint: str, response: aiohttp.ClientResponse, provider: str) -> Optional[Dict[str, Any]]:
        """Parse AI-specific endpoint response"""
        try:
            content_type = response.headers.get('content-type', '')
            text = await response.text()
            
            # Try to parse JSON response
            try:
                data = json.loads(text)
            except:
                data = {'raw_response': text}
            
            # Extract model/service information based on provider
            service_info = self._extract_ai_service_info(provider, data, endpoint)
            
            return {
                'agent_id': f"{provider}_{host}_{endpoint.replace('/', '_')}",
                'name': f"{provider.title()} AI Service",
                'type': 'ai_model_service',
                'provider': provider,
                'framework': service_info.get('framework', 'api'),
                'status': 'active',
                'endpoint': f"http://{host}{endpoint}",
                'description': f"{provider.title()} AI service discovered at {endpoint}",
                'metadata': {
                    'host': host,
                    'endpoint': endpoint,
                    'provider': provider,
                    'response_data': data,
                    'content_type': content_type,
                    'service_info': service_info,
                    'discovery_method': 'ai_endpoint_check',
                    'discovered_at': datetime.now(timezone.utc).isoformat()
                },
                'tags': [provider, 'ai_service', 'api', 'discovered'],
                'discovery_method': 'ai_endpoint_check'
            }
        except Exception as e:
            self.logger.error(f"Error parsing AI response from {host}{endpoint}: {e}")
        
        return None
    
    def _determine_service_type(self, endpoint: str, data: Dict[str, Any], content_type: str) -> Optional[Dict[str, str]]:
        """Determine service type based on endpoint and response"""
        endpoint_lower = endpoint.lower()
        
        # Check for common AI/ML service patterns
        if '/health' in endpoint_lower or '/status' in endpoint_lower:
            if 'models' in data or 'version' in data:
                return {'provider': 'ai_service', 'framework': 'unknown'}
        
        if '/metrics' in endpoint_lower:
            if 'prometheus' in content_type or 'metrics' in str(data):
                return {'provider': 'monitoring', 'framework': 'prometheus'}
        
        if '/docs' in endpoint_lower or '/swagger' in endpoint_lower:
            if 'openapi' in str(data) or 'swagger' in str(data):
                return {'provider': 'api_service', 'framework': 'openapi'}
        
        return None
    
    def _extract_ai_service_info(self, provider: str, data: Dict[str, Any], endpoint: str) -> Dict[str, Any]:
        """Extract AI service information based on provider"""
        service_info = {}
        
        if provider == 'openai':
            if 'data' in data and isinstance(data['data'], list):
                service_info['models'] = [model.get('id', '') for model in data['data']]
            service_info['framework'] = 'openai_api'
        
        elif provider == 'anthropic':
            if 'models' in data:
                service_info['models'] = data['models']
            service_info['framework'] = 'anthropic_api'
        
        elif provider == 'huggingface':
            if 'models' in data:
                service_info['models'] = data['models']
            service_info['framework'] = 'huggingface_api'
        
        elif provider == 'mlflow':
            if 'experiments' in data:
                service_info['experiments'] = len(data['experiments'])
            service_info['framework'] = 'mlflow'
        
        elif provider == 'triton':
            if 'models' in data:
                service_info['models'] = [model.get('name', '') for model in data['models']]
            service_info['framework'] = 'triton_inference'
        
        return service_info
    
    def get_scanner_type(self) -> str:
        return "health_check"
