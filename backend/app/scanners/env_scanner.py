import os
import re
from typing import List, Dict, Any
from pathlib import Path
from .base_scanner import BaseScanner
from ..config.config_manager import config_manager

class EnvironmentScanner(BaseScanner):
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Load scanner-specific configuration
        scanner_config = config_manager.get_scanner_config('environment')
        self.scan_system_env = scanner_config.get('scan_system_env', True)
        self.scan_user_env = scanner_config.get('scan_user_env', True)
        self.scan_docker_env = scanner_config.get('scan_docker_env', True)
        self.env_file_paths = scanner_config.get('env_file_paths', [
            '.env',
            '.env.local',
            '.env.production',
            '.env.development'
        ])
        self.ai_env_patterns = scanner_config.get('ai_env_patterns', {})
    
    async def scan(self) -> List[Dict[str, Any]]:
        """Scan environment variables for AI configurations"""
        discovered_agents = []
        
        # Scan system environment
        if self.scan_system_env:
            system_agents = self._scan_environment(os.environ, "system")
            discovered_agents.extend(system_agents)
        
        # Scan user environment files
        if self.scan_user_env:
            for env_file in self.env_file_paths:
                env_file_path = Path(env_file)
                if env_file_path.exists():
                    try:
                        file_env = self._load_env_file(env_file_path)
                        file_agents = self._scan_environment(file_env, f"file:{env_file}")
                        discovered_agents.extend(file_agents)
                    except Exception as e:
                        self.logger.error(f"Error reading env file {env_file}", error=str(e))
        
        # Scan Docker environment files
        if self.scan_docker_env:
            docker_env_paths = [
                '/proc/1/environ',  # Docker container environment
                '/.dockerenv'  # Docker container marker
            ]
            
            for docker_path in docker_env_paths:
                docker_path_obj = Path(docker_path)
                if docker_path_obj.exists():
                    try:
                        if docker_path == '/proc/1/environ':
                            docker_env = self._load_docker_environ()
                        else:
                            docker_env = {'DOCKER_CONTAINER': 'true'}
                        
                        docker_agents = self._scan_environment(docker_env, f"docker:{docker_path}")
                        discovered_agents.extend(docker_agents)
                    except Exception as e:
                        self.logger.debug(f"Error reading Docker env {docker_path}", error=str(e))
        
        return discovered_agents
    
    def _scan_environment(self, env_vars: Dict[str, str], source: str) -> List[Dict[str, Any]]:
        """Scan a set of environment variables"""
        discovered_agents = []
        
        for provider, provider_info in self.ai_env_patterns.items():
            found_vars = {}
            for pattern in provider_info['patterns']:
                if pattern in env_vars:
                    value = env_vars[pattern]
                    # Mask sensitive values
                    if 'key' in pattern.lower() or 'secret' in pattern.lower() or 'token' in pattern.lower():
                        found_vars[pattern] = self._mask_sensitive_value(value)
                    else:
                        found_vars[pattern] = value
            
            if found_vars:
                discovered_agents.append({
                    'name': f"{provider}_env_{source}",
                    'type': provider_info['type'],
                    'provider': provider,
                    'framework': provider_info['framework'],
                    'endpoints': self._extract_endpoints_from_env(found_vars),
                    'metadata': {
                        'source': source,
                        'variable_count': len(found_vars),
                        'has_api_key': any('api_key' in var.lower() or 'token' in var.lower() for var in found_vars.keys()),
                        'variables': found_vars
                    }
                })
        
        return discovered_agents
    
    def _load_env_file(self, file_path: Path) -> Dict[str, str]:
        """Load environment variables from a file"""
        env_vars = {}
        
        try:
            with open(file_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        # Remove quotes if present
                        value = value.strip('\'"')
                        env_vars[key] = value
        except Exception as e:
            self.logger.error(f"Error loading env file {file_path}", error=str(e))
        
        return env_vars
    
    def _load_docker_environ(self) -> Dict[str, str]:
        """Load environment variables from Docker container"""
        env_vars = {}
        
        try:
            with open('/proc/1/environ', 'r') as f:
                content = f.read()
                for item in content.split('\0'):
                    if '=' in item:
                        key, value = item.split('=', 1)
                        env_vars[key] = value
        except Exception as e:
            self.logger.error("Error loading Docker environment", error=str(e))
        
        return env_vars
    
    def _mask_sensitive_value(self, value: str) -> str:
        """Mask sensitive values for logging"""
        if not value:
            return value
        
        if len(value) <= 8:
            return '*' * len(value)
        else:
            return value[:4] + '*' * (len(value) - 8) + value[-4:]
    
    def _extract_endpoints_from_env(self, env_vars: Dict[str, str]) -> List[str]:
        """Extract potential endpoints from environment variables"""
        endpoints = []
        
        for key, value in env_vars.items():
            if 'url' in key.lower() or 'endpoint' in key.lower() or 'base' in key.lower():
                if value.startswith(('http://', 'https://')):
                    endpoints.append(value)
            elif 'host' in key.lower() and value:
                # Try to construct URL from host
                port_key = key.replace('host', 'port').replace('HOST', 'PORT')
                port = env_vars.get(port_key, '80')
                endpoints.append(f"http://{value}:{port}")
        
        return endpoints
    
    def get_scanner_type(self) -> str:
        return "environment"
