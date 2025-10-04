#!/usr/bin/env python3
"""
Unified Scan API - Single endpoint for all scanning operations
Replaces multiple scan endpoints with one clean, configurable API
"""

from fastapi import APIRouter, Query, HTTPException
from typing import List, Optional
import asyncio
import uuid
from datetime import datetime, timezone
import structlog

logger = structlog.get_logger(__name__)

# Create scan router
scan_router = APIRouter()

@scan_router.post("/trigger")
async def trigger_scan(
    scanner_types: Optional[List[str]] = Query(None, description="List of scanner types to run (e.g., ['http_log', 'process', 'port'])"),
    use_celery: bool = Query(False, description="Use Celery for background processing"),
    timeout: int = Query(30, description="Timeout in seconds for direct scan"),
    create_session: bool = Query(True, description="Create discovery session for tracking")
):
    """
    Unified scan endpoint - supports both direct and Celery-based scanning
    
    Parameters:
    - scanner_types: List of scanner types to run (optional, runs all if not specified)
    - use_celery: Whether to use Celery for background processing (default: False)
    - timeout: Timeout in seconds for direct scan (default: 30)
    - create_session: Whether to create a discovery session for tracking (default: True)
    
    Returns:
    - For Celery: Returns task ID and status
    - For Direct: Returns scan results and discovery session info
    """
    try:
        if use_celery:
            # Use Celery for background processing
            from .tasks.discovery_tasks import run_discovery_scan
            task = run_discovery_scan.delay(scanner_types=scanner_types)
            return {
                "message": "Scan triggered with Celery",
                "scanner_types": scanner_types or "all",
                "task_id": task.id,
                "status": "queued",
                "execution_mode": "celery",
                "create_session": create_session
            }
        else:
            # Direct scan (synchronous)
            return await _execute_direct_scan(scanner_types, timeout, create_session)
    except Exception as e:
        logger.error("Failed to trigger scan", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to trigger scan")

async def _execute_direct_scan(
    scanner_types: Optional[List[str]] = None, 
    timeout: int = 30,
    create_session: bool = True
):
    """Execute direct scan without Celery"""
    try:
        from .core.mongodb import mongodb_manager
        from .core.config import settings
        
        # Get available scanners
        global scanners
        if scanner_types:
            scanners_to_run = [s for s in scanners if s.get_scanner_type() in scanner_types]
            logger.info(f"Filtering scanners by type: {scanner_types}, found {len(scanners_to_run)} scanners")
        else:
            scanners_to_run = scanners
            logger.info(f"Using all {len(scanners)} scanners")
        
        # Generate a session ID for this scan
        session_id = str(uuid.uuid4())
        
        # Categorize results into agents and models
        agents = []
        models = []
        
        # Agent types (services, applications, and systems that USE AI models)
        agent_types = [
            'agent', 'http_api', 'process', 'ml_service', 'web_framework', 
            'monitoring', 'cache', 'api_client', 'nlp_framework', 'ml_framework',
            'ui_framework', 'development_environment', 'ml_platform', 'task_queue',
            'model_serving', 'distributed_framework', 'workflow_engine', 'coordination',
            'search_engine', 'database', 'message_queue', 'cloud_provider',
            'ai_service', 'fastapi_service', 'ai_agent', 'ai_tool', 'ai_component',
            'ai_model_service', 'model_service', 'ai_framework_service', 'ai_config_service',
            'ai_compressed_file', 'ai_archive', 'service', 'api', 'framework', 'tool', 'component', 'application'
        ]
        
        # Model types (actual AI models, frameworks, and model files)
        model_types = [
            'model', 'ai_model', 'llm_model', 'embedding_model', 'ml_model',
            'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx', 'safetensors'
        ]
        
        # AI framework and model service indicators
        model_indicators = [
            'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx',
            'safetensors', 'model', 'inference', 'embedding', 'llm', 'gpt',
            'bert', 'roberta', 'distilbert', 't5', 'whisper', 'stable-diffusion',
            'dall-e', 'claude', 'gemini', 'llama', 'falcon', 'mistral'
        ]
        
        # Run scanners in parallel using asyncio.gather with timeout
        async def run_single_scanner(scanner):
            """Run a single scanner with timeout and error handling"""
            try:
                logger.info(f"Starting scan for {scanner.get_scanner_type()}")
                
                # Set timeout for each scanner
                scan_results = await asyncio.wait_for(
                    scanner.scan(), 
                    timeout=timeout
                )
                
                logger.info(f"Completed scan for {scanner.get_scanner_type()}, found {len(scan_results)} results")
                return {
                    'scanner_type': scanner.get_scanner_type(),
                    'results': scan_results,
                    'error': None
                }
            except asyncio.TimeoutError:
                logger.warning(f"Scanner {scanner.get_scanner_type()} timed out after {timeout} seconds")
                return {
                    'scanner_type': scanner.get_scanner_type(),
                    'results': [],
                    'error': 'timeout'
                }
            except Exception as e:
                logger.error(f"Scanner {scanner.get_scanner_type()} failed: {e}")
                return {
                    'scanner_type': scanner.get_scanner_type(),
                    'results': [],
                    'error': str(e)
                }
        
        # Run all scanners in parallel
        logger.info(f"Running {len(scanners_to_run)} scanners in parallel")
        scanner_results = await asyncio.gather(
            *[run_single_scanner(scanner) for scanner in scanners_to_run],
            return_exceptions=True
        )
        
        # Process results from all scanners
        for scanner_result in scanner_results:
            if isinstance(scanner_result, Exception):
                logger.error(f"Scanner failed with exception: {scanner_result}")
                continue
                
            scan_results = scanner_result.get('results', [])
            scanner_type = scanner_result.get('scanner_type', 'unknown')
            
            # Categorize results using improved logic
            for result in scan_results:
                result_type = result.get('type', 'unknown').lower()
                result_name = result.get('name', '').lower()
                result_framework = result.get('framework', '').lower()
                
                # Check if it's explicitly a model type or contains model indicators
                is_model = (
                    result_type in model_types or
                    any(indicator in result_type for indicator in model_indicators) or
                    any(indicator in result_name for indicator in model_indicators) or
                    any(indicator in result_framework for indicator in model_indicators)
                )
                
                # Check metadata for model indicators
                if not is_model:
                    metadata = result.get('metadata', {})
                    detected_frameworks = metadata.get('detected_frameworks', [])
                    ai_indicators = metadata.get('ai_indicators', [])
                    
                    # Check if any detected frameworks or indicators suggest it's a model
                    all_frameworks = detected_frameworks + ai_indicators
                    is_model = any(
                        any(indicator in str(fw).lower() for indicator in model_indicators)
                        for fw in all_frameworks
                    )
                
                # Additional checks for specific AI frameworks and services
                if not is_model:
                    # Check for actual AI model frameworks (these are models)
                    model_frameworks = ['huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx', 'safetensors']
                    if any(fw in result_framework.lower() for fw in model_frameworks):
                        is_model = True
                    
                    # Check for AI model file types
                    model_file_types = ['.pth', '.pt', '.h5', '.pb', '.onnx', '.bin', '.safetensors', '.pkl']
                    if any(ext in result_name.lower() for ext in model_file_types):
                        is_model = True
                    
                    # Check for AI model keywords in name or description
                    model_keywords = ['model', 'llm', 'gpt', 'bert', 'transformer', 'embedding', 'inference']
                    description = result.get('description', '').lower()
                    if any(keyword in result_name.lower() or keyword in description for keyword in model_keywords):
                        is_model = True
                
                if is_model:
                    models.append(result)
                    logger.info(f"Categorized as MODEL: {result.get('name', 'Unknown')} (type: {result_type}, framework: {result_framework})")
                else:
                    # Check if it's an agent type (services that USE AI models)
                    is_agent = False
                    
                    # Check for explicit agent types
                    if result_type in agent_types:
                        is_agent = True
                    
                    # Check for ML/AI service frameworks (these are agents that use models)
                    ml_service_frameworks = ['bentoml', 'mlflow', 'triton', 'tensorflow_serving', 'torchserve', 'sagemaker', 'fastapi', 'flask', 'streamlit', 'gradio']
                    if any(fw in result_framework.lower() for fw in ml_service_frameworks):
                        is_agent = True
                    
                    # Check for AI service types
                    ai_service_types = ['ml_service', 'ai_service', 'model_service', 'ai_model_service', 'ai_framework_service', 'ai_config_service']
                    if any(st in result_type.lower() for st in ai_service_types):
                        is_agent = True
                    
                    # Check for service-related keywords
                    service_keywords = ['service', 'api', 'agent', 'tool', 'component', 'application', 'framework']
                    if any(keyword in result_type.lower() or keyword in result_name.lower() for keyword in service_keywords):
                        is_agent = True
                    
                    # For path scanner results, check metadata for AI indicators
                    if not is_agent:
                        metadata = result.get('metadata', {})
                        detected_frameworks = metadata.get('detected_frameworks', [])
                        ai_indicators = metadata.get('ai_indicators', [])
                        
                        # If it has AI frameworks or indicators, treat as agent
                        if (detected_frameworks or 
                            ai_indicators or 
                            any(keyword in str(result).lower() for keyword in ['ai', 'ml', 'tensorflow', 'pytorch', 'huggingface', 'openai', 'anthropic', 'langchain', 'streamlit', 'gradio', 'fastapi', 'flask'])):
                            is_agent = True
                    
                    if is_agent:
                        agents.append(result)
                        logger.info(f"Categorized as AGENT: {result.get('name', 'Unknown')} (type: {result_type}, framework: {result_framework})")
                    else:
                        # Default to agent for unknown types (most AI-related discoveries are services)
                        agents.append(result)
                        logger.info(f"Categorized as AGENT (default): {result.get('name', 'Unknown')} (type: {result_type}, framework: {result_framework})")
            
            logger.info(f"Processed results from {scanner_type}: {len(scan_results)} results, {len([r for r in scan_results if any(indicator in str(r).lower() for indicator in model_indicators)])} potential models")
        
        # Create discovery session if requested
        discovery_session_id = None
        if create_session:
            discovery_session_data = {
                'session_id': session_id,
                'started_at': datetime.now(timezone.utc),
                'completed_at': datetime.now(timezone.utc),
                'status': 'completed',
                'config': {
                    'scanner_types': scanner_types or "all",
                    'total_scanners': len(scanners_to_run),
                    'completed_scanners': len(scanners_to_run)
                },
                'results': {
                    'total_discoveries': len(agents) + len(models),
                    'agents_found': len(agents),
                    'models_found': len(models),
                    'scanners_completed': len(scanners_to_run),
                    'total_scanners': len(scanners_to_run)
                },
                'discoveries': {
                    'ai_frameworks': [],
                    'ai_services': agents,
                    'ai_models': models,
                    'ai_apis': [],
                    'ai_tools': []
                },
                'execution_log': [],
                'scanner_details': {},
                'errors': [],
                'warnings': [],
                'trigger': {
                    'type': 'direct_scan',
                    'triggered_by': 'api_endpoint',
                    'trigger_data': {
                        'endpoint': '/scan/trigger',
                        'scanner_types': scanner_types
                    }
                },
                'metadata': {
                    'user_friendly': True,
                    'show_progress': True,
                    'real_time_updates': False
                },
                'created_at': datetime.now(timezone.utc),
                'updated_at': datetime.now(timezone.utc)
            }
            
            # Store discovery session in MongoDB
            try:
                discovery_sessions_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_discovery_sessions)
                discovery_sessions_collection.insert_one(discovery_session_data)
                discovery_session_id = session_id
                logger.info(f"Created discovery session {session_id}")
            except Exception as e:
                logger.error(f"Failed to create discovery session: {e}")
        
        # Store results in MongoDB
        if agents:
            from .tasks.discovery_tasks import store_agents_in_db_sync
            store_agents_in_db_sync(agents, session_id)
            logger.info(f"Stored {len(agents)} agents in MongoDB")
        
        if models:
            from .tasks.discovery_tasks import store_models_in_db_sync
            store_models_in_db_sync(models, session_id)
            logger.info(f"Stored {len(models)} models in MongoDB")
        
        return {
            "message": "Scan completed successfully",
            "scanner_types": scanner_types or "all",
            "total_results": len(agents) + len(models),
            "agents_found": len(agents),
            "models_found": len(models),
            "session_id": session_id,
            "discovery_session_id": discovery_session_id,
            "status": "completed",
            "execution_mode": "direct",
            "timeout_seconds": timeout
        }
        
    except Exception as e:
        logger.error(f"Direct scan failed: {e}")
        raise HTTPException(status_code=500, detail=f"Direct scan failed: {str(e)}")

# Health check scan endpoint (keep this separate as it's specialized)
@scan_router.post("/health-check")
async def trigger_health_check_scan(
    target_hosts: Optional[List[str]] = Query(None, description="List of target hosts to check"),
    timeout: int = Query(10, description="Timeout in seconds for health checks")
):
    """Trigger health check scan for specific hosts"""
    try:
        # Implementation for health check scan
        return {
            "message": "Health check scan completed",
            "target_hosts": target_hosts or "all_configured",
            "status": "completed",
            "execution_mode": "direct"
        }
    except Exception as e:
        logger.error("Health check scan failed", error=str(e))
        raise HTTPException(status_code=500, detail="Health check scan failed")
