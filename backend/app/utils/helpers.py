from typing import Dict, Any, List, Optional
import hashlib
import json
from datetime import datetime

def generate_agent_id(discovery_data: Dict[str, Any]) -> str:
    """Generate a consistent ID for an agent based on discovery data"""
    # Create a hash based on key identifying information
    key_data = {
        'name': discovery_data.get('name'),
        'type': discovery_data.get('type'),
        'provider': discovery_data.get('provider'),
        'framework': discovery_data.get('framework')
    }
    
    # Sort keys for consistent hashing
    sorted_data = json.dumps(key_data, sort_keys=True)
    return hashlib.md5(sorted_data.encode()).hexdigest()

def generate_model_id(discovery_data: Dict[str, Any]) -> str:
    """Generate a consistent ID for a model based on discovery data"""
    # Create a hash based on key identifying information
    key_data = {
        'name': discovery_data.get('name'),
        'provider': discovery_data.get('provider'),
        'type': discovery_data.get('type'),
        'version': discovery_data.get('version')
    }
    
    # Sort keys for consistent hashing
    sorted_data = json.dumps(key_data, sort_keys=True)
    return hashlib.md5(sorted_data.encode()).hexdigest()

def normalize_agent_data(discovery_data: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize agent discovery data"""
    normalized = {
        'name': discovery_data.get('name', 'Unknown Agent'),
        'type': discovery_data.get('type', 'unknown'),
        'provider': discovery_data.get('provider'),
        'framework': discovery_data.get('framework'),
        'endpoints': discovery_data.get('endpoints', []),
        'metadata': discovery_data.get('metadata', {})
    }
    
    # Clean up endpoints
    if normalized['endpoints']:
        normalized['endpoints'] = [clean_endpoint(ep) for ep in normalized['endpoints'] if ep]
    
    # Add discovery metadata
    normalized['metadata']['discovery'] = {
        'scanner_type': discovery_data.get('scanner_type'),
        'discovered_at': discovery_data.get('discovered_at'),
        'source': discovery_data.get('metadata', {}).get('source', 'unknown')
    }
    
    return normalized

def normalize_model_data(discovery_data: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize model discovery data"""
    normalized = {
        'name': discovery_data.get('name', 'Unknown Model'),
        'type': discovery_data.get('type', 'unknown'),
        'provider': discovery_data.get('provider'),
        'version': discovery_data.get('version'),
        'size': discovery_data.get('size'),
        'parameters': discovery_data.get('parameters'),
        'endpoints': discovery_data.get('endpoints', []),
        'usage_stats': discovery_data.get('usage_stats', {}),
        'metadata': discovery_data.get('metadata', {})
    }
    
    # Clean up endpoints
    if normalized['endpoints']:
        normalized['endpoints'] = [clean_endpoint(ep) for ep in normalized['endpoints'] if ep]
    
    # Add discovery metadata
    normalized['metadata']['discovery'] = {
        'scanner_type': discovery_data.get('scanner_type'),
        'discovered_at': discovery_data.get('discovered_at'),
        'source': discovery_data.get('metadata', {}).get('source', 'unknown')
    }
    
    return normalized

def clean_endpoint(endpoint: str) -> str:
    """Clean and normalize endpoint URL"""
    if not endpoint:
        return endpoint
    
    # Remove trailing slashes
    endpoint = endpoint.rstrip('/')
    
    # Ensure http:// prefix if no protocol specified
    if not endpoint.startswith(('http://', 'https://')):
        endpoint = f"http://{endpoint}"
    
    return endpoint

def extract_endpoints_from_metadata(metadata: Dict[str, Any]) -> List[str]:
    """Extract endpoints from metadata"""
    endpoints = []
    
    # Look for common endpoint fields
    endpoint_fields = ['endpoint', 'url', 'base_url', 'host', 'address']
    
    for field in endpoint_fields:
        if field in metadata:
            value = metadata[field]
            if isinstance(value, str):
                endpoints.append(clean_endpoint(value))
            elif isinstance(value, list):
                endpoints.extend([clean_endpoint(ep) for ep in value if ep])
    
    return endpoints

def calculate_confidence_score(discovery_data: Dict[str, Any]) -> float:
    """Calculate confidence score for discovery data"""
    score = 0.0
    max_score = 10.0
    
    # Base score for having basic information
    if discovery_data.get('name'):
        score += 1.0
    if discovery_data.get('type'):
        score += 1.0
    if discovery_data.get('provider'):
        score += 1.0
    if discovery_data.get('framework'):
        score += 1.0
    
    # Bonus for having endpoints
    if discovery_data.get('endpoints'):
        score += 2.0
    
    # Bonus for having detailed metadata
    metadata = discovery_data.get('metadata', {})
    if metadata:
        score += 1.0
        
        # Additional bonus for specific metadata fields
        if 'pattern_matched' in metadata:
            score += 1.0
        if 'status' in metadata:
            score += 1.0
        if 'timestamp' in metadata:
            score += 1.0
    
    # Normalize to 0-1 scale
    return min(score / max_score, 1.0)

def merge_discovery_data(existing_data: Dict[str, Any], new_data: Dict[str, Any]) -> Dict[str, Any]:
    """Merge new discovery data with existing data"""
    merged = existing_data.copy()
    
    # Update basic fields if new data has them
    for field in ['name', 'type', 'provider', 'framework']:
        if new_data.get(field) and new_data[field] != 'unknown':
            merged[field] = new_data[field]
    
    # Merge endpoints
    existing_endpoints = set(merged.get('endpoints', []))
    new_endpoints = set(new_data.get('endpoints', []))
    merged['endpoints'] = list(existing_endpoints.union(new_endpoints))
    
    # Merge metadata
    existing_metadata = merged.get('metadata', {})
    new_metadata = new_data.get('metadata', {})
    
    # Merge discovery metadata
    if 'discovery' not in existing_metadata:
        existing_metadata['discovery'] = []
    
    discovery_entry = {
        'scanner_type': new_data.get('scanner_type'),
        'discovered_at': new_data.get('discovered_at'),
        'confidence': calculate_confidence_score(new_data)
    }
    
    existing_metadata['discovery'].append(discovery_entry)
    merged['metadata'] = {**existing_metadata, **new_metadata}
    
    # Update last seen
    merged['last_seen'] = datetime.utcnow().isoformat()
    
    return merged

def validate_discovery_data(discovery_data: Dict[str, Any]) -> bool:
    """Validate discovery data"""
    required_fields = ['name', 'type']
    
    for field in required_fields:
        if not discovery_data.get(field):
            return False
    
    # Validate endpoints if present
    endpoints = discovery_data.get('endpoints', [])
    for endpoint in endpoints:
        if not isinstance(endpoint, str) or not endpoint.strip():
            return False
    
    return True

def format_bytes(bytes_value: int) -> str:
    """Format bytes value to human readable format"""
    if bytes_value is None:
        return "Unknown"
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.1f} {unit}"
        bytes_value /= 1024.0
    
    return f"{bytes_value:.1f} PB"

def format_number(number: int) -> str:
    """Format large numbers with commas"""
    if number is None:
        return "Unknown"
    
    return f"{number:,}"

def get_scanner_display_name(scanner_type: str) -> str:
    """Get display name for scanner type"""
    display_names = {
        'http_log': 'HTTP Log Scanner',
        'process': 'Process Scanner',
        'port': 'Port Scanner',
        'environment': 'Environment Scanner'
    }
    
    return display_names.get(scanner_type, scanner_type.title())

def get_agent_type_display_name(agent_type: str) -> str:
    """Get display name for agent type"""
    display_names = {
        'http_api': 'HTTP API',
        'ml_framework': 'ML Framework',
        'nlp_framework': 'NLP Framework',
        'agent_framework': 'Agent Framework',
        'ui_framework': 'UI Framework',
        'web_framework': 'Web Framework',
        'development_environment': 'Development Environment',
        'ml_platform': 'ML Platform',
        'task_queue': 'Task Queue',
        'model_serving': 'Model Serving',
        'distributed_framework': 'Distributed Framework',
        'api_client': 'API Client',
        'cloud_provider': 'Cloud Provider',
        'cache': 'Cache',
        'search_engine': 'Search Engine',
        'monitoring': 'Monitoring',
        'message_queue': 'Message Queue'
    }
    
    return display_names.get(agent_type, agent_type.title())

def get_model_type_display_name(model_type: str) -> str:
    """Get display name for model type"""
    display_names = {
        'llm': 'Large Language Model',
        'embedding': 'Embedding Model',
        'classification': 'Classification Model',
        'generation': 'Generation Model',
        'api_model': 'API Model',
        'local_model': 'Local Model',
        'served_model': 'Served Model',
        'configured_model': 'Configured Model'
    }
    
    return display_names.get(model_type, model_type.title())
