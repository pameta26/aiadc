import re
import json
import asyncio
import aiofiles
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
from .base_scanner import BaseScanner
from ..config.config_manager import config_manager

class HTTPScanner(BaseScanner):
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Load scanner-specific configuration
        scanner_config = config_manager.get_scanner_config('http_log')
        self.log_paths = scanner_config.get('log_paths', [
            '/var/log/nginx/access.log',
            '/var/log/apache2/access.log',
            '/var/log/httpd/access_log',
            '/var/log/access.log'
        ])
        self.max_lines_to_scan = scanner_config.get('max_lines_to_scan', 1000)
        self.ai_patterns = scanner_config.get('ai_patterns', {})
        self.supported_log_formats = scanner_config.get('supported_log_formats', [])
    
    async def scan(self) -> List[Dict[str, Any]]:
        """Scan HTTP logs for AI API calls"""
        discovered_agents = []
        
        for log_path in self.log_paths:
            if Path(log_path).exists():
                try:
                    agents = await self._parse_log_file(log_path)
                    discovered_agents.extend(agents)
                except Exception as e:
                    self.logger.error(f"Error parsing log file {log_path}", error=str(e))
        
        return discovered_agents
    
    async def _parse_log_file(self, log_path: str) -> List[Dict[str, Any]]:
        """Parse a single log file"""
        agents = []
        
        try:
            async with aiofiles.open(log_path, 'r') as f:
                lines = await f.readlines()
        except Exception as e:
            self.logger.error(f"Error reading log file {log_path}", error=str(e))
            return []
        
        # Process last N lines to avoid memory issues
        recent_lines = lines[-self.max_lines_to_scan:] if len(lines) > self.max_lines_to_scan else lines
        
        for line_num, line in enumerate(recent_lines):
            line = line.strip()
            agent = self._extract_from_json_line(line)
            if not agent:
                agent = self._extract_agent_from_line(line)
            if agent:
                agent['log_file'] = log_path
                agent['line_number'] = line_num
                agents.append(agent)
        
        return agents
    
    def _extract_agent_from_line(self, line: str) -> Optional[Dict[str, Any]]:
        """Extract agent information from a log line"""
        # Common log format: IP - - [timestamp] "METHOD path HTTP/1.1" status size "referer" "user-agent"
        log_pattern = r'(\S+) - - \[([^\]]+)\] "(\S+) (\S+) HTTP/\d\.\d" (\d+) (\S+) "([^"]*)" "([^"]*)"'
        match = re.match(log_pattern, line)
        
        if not match:
            return None
        
        ip, timestamp, method, path, status, size, referer, user_agent = match.groups()
        return self._match_ai_patterns(
            path=path, method=method, ip=ip, timestamp=timestamp,
            user_agent=user_agent, status=status, referer=referer, size=size
        )

    def _extract_from_json_line(self, line: str) -> Optional[Dict[str, Any]]:
        """Try to parse structured JSON logs (Nginx/Envoy/Custom)."""
        try:
            data = json.loads(line)
        except Exception:
            return None
        
        # Try common fields
        method = data.get('method') or data.get('httpMethod') or 'GET'
        path = (
            data.get('path') or data.get('requestPath') or data.get('uri') or
            data.get('request', {}).get('path') or data.get('request', {}).get('uri') or ''
        )
        host = data.get('host') or data.get('request', {}).get('host') or data.get('server_name') or ''
        full_path = (f"{host}{path}" if host and path else path)
        status = str(data.get('status') or data.get('status_code') or data.get('response', {}).get('status') or '')
        referer = data.get('referer') or data.get('headers', {}).get('referer') or ''
        user_agent = data.get('user_agent') or data.get('headers', {}).get('user-agent') or ''
        ip = data.get('remote_addr') or data.get('ip') or data.get('client_ip') or ''
        timestamp = data.get('time_local') or data.get('ts') or data.get('timestamp') or ''
        size = str(data.get('body_bytes_sent') or data.get('size') or '')

        return self._match_ai_patterns(
            path=full_path or path, method=method, ip=ip, timestamp=timestamp,
            user_agent=user_agent, status=status, referer=referer, size=size
        )

    def _match_ai_patterns(self, *, path: str, method: str, ip: str, timestamp: str,
                            user_agent: str, status: str, referer: str, size: str) -> Optional[Dict[str, Any]]:
        """Match configured AI patterns against a URL/path and return an agent record."""
        if not path:
            return None
        for provider, patterns in self.ai_patterns.items():
            for pattern in patterns:
                try:
                    if re.search(pattern, path, re.IGNORECASE):
                        return {
                            'name': f"{provider}_api",
                            'type': 'http_api',
                            'provider': provider,
                            'framework': 'api_client',
                            'endpoints': [path],
                            'metadata': {
                                'method': method,
                                'ip': ip,
                                'timestamp': timestamp,
                                'user_agent': user_agent,
                                'status': status,
                                'referer': referer,
                                'size': size,
                                'pattern_matched': pattern
                            }
                        }
                except re.error:
                    continue
        return None
    
    def get_scanner_type(self) -> str:
        return "http_log"
    
    def get_supported_log_formats(self) -> List[str]:
        """Return supported log formats"""
        return self.supported_log_formats
