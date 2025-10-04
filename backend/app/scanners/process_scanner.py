import psutil
import re
import os
from typing import List, Dict, Any
from datetime import datetime
from .base_scanner import BaseScanner
from ..config.config_manager import config_manager

class ProcessScanner(BaseScanner):
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Load scanner-specific configuration
        scanner_config = config_manager.get_scanner_config('process')
        self.include_system_processes = scanner_config.get('include_system_processes', False)
        self.min_memory_mb = scanner_config.get('min_memory_mb', 10)
        self.ai_frameworks = scanner_config.get('ai_frameworks', {})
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
    
    async def scan(self) -> List[Dict[str, Any]]:
        """Scan running processes for AI-related applications"""
        discovered_agents = []
        
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'username', 'cpu_percent', 'memory_info', 'create_time']):
                try:
                    agent = await self._analyze_process(proc.info)
                    if agent:
                        discovered_agents.append(agent)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
        except Exception as e:
            self.logger.error(f"Error scanning processes", error=str(e))
        
        return discovered_agents
    
    async def _analyze_process(self, proc_info: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a process to determine if it's AI-related"""
        name = proc_info.get('name', '').lower()
        cmdline_list = proc_info.get('cmdline', [])
        # Ensure cmdline is a list before joining
        if isinstance(cmdline_list, list):
            cmdline = ' '.join(cmdline_list).lower()
        else:
            cmdline = str(cmdline_list).lower()
        username = proc_info.get('username', 'unknown')
        memory_info = proc_info.get('memory_info')
        
        # Skip if it's an infrastructure component
        if any(infra in name or infra in cmdline for infra in self.exclusions):
            return None
        
        # Skip system processes if not including them
        if not self.include_system_processes and username in ['root', 'system']:
            return None
        
        # Check memory usage threshold
        if memory_info and memory_info.rss < self.min_memory_mb * 1024 * 1024:
            return None
        
        # Check process name and command line for AI patterns
        for framework_name, framework_info in self.ai_frameworks.items():
            for pattern in framework_info['patterns']:
                if pattern in name or pattern in cmdline:
                    return {
                        'name': f"{framework_name}_{proc_info.get('pid', 'unknown')}",
                        'type': framework_info['type'],
                        'provider': framework_name,
                        'framework': framework_info['framework'],
                        'endpoints': self._extract_endpoints_from_cmdline(proc_info.get('cmdline', [])),
                        'metadata': {
                            'pid': proc_info.get('pid'),
                            'process_name': proc_info.get('name', ''),
                            'cmdline': proc_info.get('cmdline', []),
                            'username': username,
                            'cpu_percent': proc_info.get('cpu_percent'),
                            'memory_mb': round(memory_info.rss / (1024 * 1024), 2) if memory_info else 0,
                            'create_time': datetime.fromtimestamp(proc_info.get('create_time', 0)).isoformat() if proc_info.get('create_time') else None,
                            'pattern_matched': pattern
                        }
                    }
        
        return None
    
    def _extract_endpoints_from_cmdline(self, cmdline: List[str]) -> List[str]:
        """Extract potential endpoints from command line arguments"""
        endpoints = []
        
        # Ensure cmdline is a list
        if not isinstance(cmdline, list):
            return endpoints
        
        for arg in cmdline:
            # Look for port arguments
            if '--port' in arg or '-p' in arg:
                continue
            # Look for host arguments
            if '--host' in arg or '-h' in arg:
                continue
            # Look for URL-like arguments
            if arg.startswith('http://') or arg.startswith('https://'):
                endpoints.append(arg)
            # Look for port numbers
            if ':' in arg and arg.split(':')[-1].isdigit():
                port = arg.split(':')[-1]
                host = arg.split(':')[0] if len(arg.split(':')) > 1 else 'localhost'
                endpoints.append(f"http://{host}:{port}")
        
        return endpoints
    
    def get_scanner_type(self) -> str:
        return "process"
    
    def get_process_count(self) -> int:
        """Get total number of processes"""
        return len(psutil.pids())
