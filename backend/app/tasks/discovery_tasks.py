"""
Discovery Tasks for AI Agent Discovery & Catalog
These tasks handle the main discovery scanning operations
"""
from celery import current_task
from ..core.celery_app import celery_app
from ..core.mongodb import mongodb_manager
from ..core.config import settings
from ..scanners import HTTPScanner, ProcessScanner, PortScanner, EnvironmentScanner
from ..scanners.health_check_scanner import HealthCheckScanner
from ..scanners.path_scanner import PathScanner
from ..config.config_manager import ConfigManager
from ..services.scan_execution_service import scan_execution_service
import structlog
import asyncio
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import uuid
from ..services.llm_service import get_llm_service
import hashlib

logger = structlog.get_logger(__name__)

@celery_app.task(bind=True, name='app.tasks.discovery_tasks.run_discovery_scan')
def run_discovery_scan(self, scanner_types: List[str] = None, session_id: str = None):
    """
    Run a complete discovery scan using specified scanners
    
    Args:
        scanner_types: List of scanner types to run (None for all)
        session_id: Optional session ID for tracking
    """
    if not session_id:
        session_id = str(uuid.uuid4())
    
    logger.info(
        "Starting discovery scan",
        task_id=self.request.id,
        session_id=session_id,
        scanner_types=scanner_types
    )
    
    try:
        # Update task status
        self.update_state(
            state='PROGRESS',
            meta={
                'session_id': session_id,
                'status': 'initializing',
                'progress': 0,
                'scanners': scanner_types or 'all'
            }
        )
        
        # Initialize configuration manager
        config_manager = ConfigManager()
        
        # Create scanner instances with their specific configurations
        scanners = []
        if not scanner_types or 'http_log' in scanner_types:
            http_config = config_manager.get_scanner_config('http_log') or {}
            scanners.append(HTTPScanner(http_config))
        if not scanner_types or 'process' in scanner_types:
            process_config = config_manager.get_scanner_config('process') or {}
            scanners.append(ProcessScanner(process_config))
        if not scanner_types or 'port' in scanner_types:
            port_config = config_manager.get_scanner_config('port') or {}
            scanners.append(PortScanner(port_config))
        if not scanner_types or 'environment' in scanner_types:
            env_config = config_manager.get_scanner_config('environment') or {}
            scanners.append(EnvironmentScanner(env_config))
        if not scanner_types or 'health_check' in scanner_types:
            health_config = config_manager.get_scanner_config('health_check') or {}
            scanners.append(HealthCheckScanner(health_config))
        if not scanner_types or 'path_scanner' in scanner_types:
            # Create PathScannerTask instances for each path pattern (same as direct scan)
            from app.scanners.path_scanner_task import PathScannerTask
            path_config = config_manager.get_scanner_config('service_paths') or {}
            service_paths = path_config.get('service_paths', []) if isinstance(path_config, dict) else []
            _sdp = path_config.get('service_discovery_paths') if isinstance(path_config, dict) else {}
            _sdp = _sdp or {}
            python_environments = _sdp.get('python_environments', []) if isinstance(_sdp, dict) else []
            application_dirs = _sdp.get('application_dirs', []) if isinstance(_sdp, dict) else []
            
            # Create tasks for service paths
            for path in service_paths:
                task = PathScannerTask(path_config, path, "service_path")
                scanners.append(task)
            
            # Create tasks for Python environments
            for path in python_environments:
                task = PathScannerTask(path_config, path, "python_env")
                scanners.append(task)
            
            # Create tasks for application directories
            for path in application_dirs:
                task = PathScannerTask(path_config, path, "application_dir")
                scanners.append(task)
            
            logger.info(f"Created {len(service_paths) + len(python_environments) + len(application_dirs)} PathScanner tasks")
        
        # Run discovery scan
        results = run_discovery_scan_sync(scanners, session_id, self)
        
        logger.info(
            "Discovery scan completed",
            task_id=self.request.id,
            session_id=session_id,
            agents_found=results.get('agents_found', 0),
            models_found=results.get('models_found', 0)
        )
        
        return results
        
    except Exception as exc:
        logger.error(
            "Discovery scan failed",
            task_id=self.request.id,
            session_id=session_id,
            error=str(exc)
        )
        raise self.retry(exc=exc, countdown=60, max_retries=3)

def update_discovery_session(session_id: str, updates: Dict[str, Any]):
    """Update discovery session with progress and results"""
    try:
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_discovery_sessions)
        # Build a proper update document that supports mixed operators
        # Copy to avoid mutating caller's dict
        incoming = dict(updates or {})

        # Start with $set from incoming if present
        set_doc: Dict[str, Any] = dict(incoming.pop('$set', {}) or {})

        # Move plain fields (non $-prefixed) into $set
        for key in list(incoming.keys()):
            if not key.startswith('$'):
                set_doc[key] = incoming.pop(key)

        # Always set updated_at
        set_doc['updated_at'] = datetime.now(timezone.utc)

        update_doc: Dict[str, Any] = {}
        if set_doc:
            update_doc['$set'] = set_doc

        # Pass-through known operators if provided by caller
        for op in ['$push', '$addToSet', '$inc', '$unset', '$setOnInsert']:
            if op in incoming:
                update_doc[op] = incoming.pop(op)

        # Any remaining $-operators: include as-is
        for op_key, op_val in list(incoming.items()):
            if op_key.startswith('$'):
                update_doc[op_key] = op_val

        # Execute update
        result = collection.update_one({'session_id': session_id}, update_doc)
        
        if result.modified_count == 0:
            logger.warning(f"Session {session_id} not found for update")
        
    except Exception as e:
        logger.error(f"Failed to update discovery session {session_id}: {e}")

def generate_user_friendly_summary(agents_found: int, models_found: int, scanner_results: List[Dict]) -> str:
    """Generate user-friendly summary of scan results"""
    if agents_found == 0 and models_found == 0:
        return "No AI agents or models discovered in this scan"
    
    summary_parts = []
    
    if agents_found > 0:
        summary_parts.append(f"Found {agents_found} AI agent{'s' if agents_found != 1 else ''}")
    
    if models_found > 0:
        summary_parts.append(f"Found {models_found} AI model{'s' if models_found != 1 else ''}")
    
    # Add scanner-specific details
    for result in scanner_results:
        scanner_type = result.get('scanner_type', 'unknown')
        items_found = result.get('items_found', 0)
        
        if items_found > 0:
            scanner_names = {
                'http_log': 'HTTP Log Analysis',
                'process': 'Process Scanning',
                'port': 'Port Scanning',
                'environment': 'Environment Analysis',
                'health_check': 'Health Check Testing'
            }
            scanner_name = scanner_names.get(scanner_type, scanner_type)
            summary_parts.append(f"{scanner_name}: {items_found} item{'s' if items_found != 1 else ''}")
    
    return "; ".join(summary_parts)

def run_discovery_scan_sync(scanners: List, session_id: str, task_instance) -> Dict[str, Any]:
    """Run discovery scan synchronously"""
    
    # Create discovery session record
    # Create user-friendly scanner descriptions
    scanner_descriptions = {
        'http_log': 'HTTP Log Scanner - Analyzing web server logs for AI/ML API calls',
        'process': 'Process Scanner - Checking running processes for AI/ML frameworks',
        'port': 'Port Scanner - Scanning network ports for AI/ML services',
        'environment': 'Environment Scanner - Checking environment variables for AI/ML tools',
        'health_check': 'Health Check Scanner - Testing standard endpoints for AI services'
    }
    
    session_data = {
        'session_id': session_id,
        'started_at': datetime.now(timezone.utc),
        'status': 'running',
        'config': {
            'scanner_types': [scanner.get_scanner_type() for scanner in scanners],
            'scanner_descriptions': [scanner_descriptions.get(scanner.get_scanner_type(), scanner.get_scanner_type()) for scanner in scanners],
            'parallel_scans': True,
            'timeout_seconds': 300
        },
        'scanner_results': [],
        'progress': {
            'current_step': 'Initializing scanners',
            'completed_scanners': 0,
            'total_scanners': len(scanners),
            'percentage': 0,
            'estimated_remaining_seconds': 60
        },
        'results': {
            'agents_found': 0,
            'models_found': 0,
            'new_agents': 0,
            'new_models': 0,
            'updated_agents': 0,
            'updated_models': 0,
            'summary': 'Scan in progress...'
        },
        'performance': {
            'total_duration_seconds': 0,
            'scanner_durations': {},
            'files_scanned': 0,
            'processes_checked': 0,
            'ports_scanned': 0,
            'endpoints_tested': 0
        },
        'discoveries': {
            'ai_frameworks': [],
            'ai_services': [],
            'ai_models': [],
            'ai_apis': [],
            'ai_tools': []
        },
        'execution_log': [],
        'scanner_details': {},
        'errors': [],
        'warnings': [],
        'trigger': {
            'type': 'celery_task',
            'triggered_by': 'discovery_scan_task',
            'trigger_data': {
                'task_id': task_instance.request.id
            }
        },
        'metadata': {
            'user_friendly': True,
            'show_progress': True,
            'real_time_updates': True
        },
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    }
    
    # Store session in MongoDB
    collection = None
    try:
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_discovery_sessions)
        collection.insert_one(session_data)
    except Exception as e:
        logger.error("Failed to create discovery session", error=str(e))
        return {
            'session_id': session_id,
            'status': 'failed',
            'error': 'db_unavailable',
            'agents_found': 0,
            'models_found': 0,
            'scanners_completed': 0,
            'total_scanners': len(scanners)
        }
    
    total_scanners = len(scanners)
    completed_scanners = 0
    total_agents_found = 0
    total_models_found = 0
    scanner_results_list = []  # Initialize list to accumulate scanner results
    
    # Run each scanner
    for i, scanner in enumerate(scanners):
        scanner_type = scanner.get_scanner_type()
        
        # Handle PathScannerTask which returns complex scanner types
        if scanner_type.startswith('path_scanner_'):
            scanner_type = 'path_scanner'
        
        try:
            # Update progress
            progress = int((completed_scanners / total_scanners) * 100)
            
            # Log execution step
            execution_step = {
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'step': f'Starting {scanner_type} scanner',
                'description': scanner_descriptions.get(scanner_type, scanner_type),
                'status': 'starting',
                'details': {
                    'scanner_index': i + 1,
                    'total_scanners': total_scanners,
                    'progress_percentage': progress
                }
            }
            
            # Update progress in session
            update_discovery_session(session_id, {
                'progress': {
                    'current_step': f'Running {scanner_descriptions.get(scanner_type, scanner_type)}',
                    'completed_scanners': completed_scanners,
                    'total_scanners': total_scanners,
                    'percentage': progress,
                    'estimated_remaining_seconds': max(10, (total_scanners - completed_scanners) * 15)
                },
                '$push': {
                    'execution_log': execution_step
                }
            })
            
            task_instance.update_state(
                state='PROGRESS',
                meta={
                    'session_id': session_id,
                    'status': f'Running {scanner_type} scanner',
                    'progress': progress,
                    'current_scanner': scanner_type,
                    'completed_scanners': completed_scanners,
                    'total_scanners': total_scanners
                }
            )
            
            logger.info(f"Running {scanner_type} scanner", session_id=session_id)
            
            # Run scanner (this would need to be adapted for sync execution)
            scanner_result = {
                'scanner_type': scanner_type,
                'started_at': datetime.now(timezone.utc),
                'status': 'running',
                'items_found': 0,
                'errors': [],
                'warnings': [],
                'description': scanner_descriptions.get(scanner_type, scanner_type)
            }
            
            # Run actual scanner and collect real results
            try:
                start_time = datetime.now(timezone.utc)
                
                # Log scanner start
                start_step = {
                    'timestamp': start_time.isoformat(),
                    'step': f'Executing {scanner_type} scanner',
                    'description': f'Running {scanner_descriptions.get(scanner_type, scanner_type)}',
                    'status': 'running',
                    'details': {
                        'scanner_type': scanner_type,
                        'start_time': start_time.isoformat()
                    }
                }
                
                # Store scanner start step in MongoDB
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    loop.run_until_complete(
                        scan_execution_service.store_scanner_step(session_id, start_step)
                    )
                finally:
                    loop.close()
                
                # Execute the scanner synchronously
                scanner_results = run_scanner_sync(scanner, session_id)
                
                end_time = datetime.now(timezone.utc)
                execution_duration = (end_time - start_time).total_seconds()
                
                # Process discovered agents
                agents_found = scanner_results.get('agents', [])
                models_found = scanner_results.get('models', [])
                
                # Store agents in MongoDB
                if agents_found:
                    logger.info(f"Dispatching {len(agents_found)} agent enrichment tasks.")
                    total_agents_found += len(agents_found)
                    for agent in agents_found:
                        enrich_and_store_item.delay(agent, 'agent', session_id)
                
                # ✅ Dispatch background tasks for each item instead of processing here
                if models_found:
                    logger.info(f"Dispatching {len(models_found)} model enrichment tasks.")
                    total_models_found += len(models_found)
                    for model in models_found:
                        enrich_and_store_item.delay(model, 'model', session_id)


                
                scanner_result['items_found'] = len(agents_found) + len(models_found)
                scanner_result['status'] = 'completed'
                scanner_result['completed_at'] = end_time
                scanner_result['execution_duration'] = execution_duration
                scanner_result['agents_found'] = len(agents_found)
                scanner_result['models_found'] = len(models_found)
                
                # Log scanner completion
                # Include scanned paths for PathScanner tasks
                scanned_paths = []
                if hasattr(scanner, 'get_last_paths_scanned'):
                    try:
                        scanned_paths = scanner.get_last_paths_scanned() or []
                    except Exception:
                        scanned_paths = []

                completion_step = {
                    'timestamp': end_time.isoformat(),
                    'step': f'Completed {scanner_type} scanner',
                    'description': f'Finished {scanner_descriptions.get(scanner_type, scanner_type)}',
                    'status': 'completed',
                    'details': {
                        'scanner_type': scanner_type,
                        'execution_duration': execution_duration,
                        'agents_found': len(agents_found),
                        'models_found': len(models_found),
                        'items_scanned': scanner_results.get('items_scanned', 0),
                        'files_processed': scanner_results.get('files_processed', 0),
                        'endpoints_tested': scanner_results.get('endpoints_tested', 0),
                        'processes_checked': scanner_results.get('processes_checked', 0),
                        'paths_scanned': scanned_paths
                    }
                }
                
                # Store detailed execution log in MongoDB
                execution_log_data = {
                    'status': 'completed',
                    'scanner_type': scanner_type,
                    'execution_duration': execution_duration,
                    'items_found': len(agents_found) + len(models_found),
                    'agents_found': len(agents_found),
                    'models_found': len(models_found),
                    'started_at': start_time.isoformat(),
                    'completed_at': end_time.isoformat(),
                    'performance_metrics': scanner_results.get('performance_metrics', {}),
                    'discovered_items': {
                        'agents': [{'id': agent.get('agent_id'), 'name': agent.get('name'), 'type': agent.get('type')} for agent in agents_found],
                        'models': [{'id': model.get('model_id'), 'name': model.get('name'), 'provider': model.get('provider')} for model in models_found]
                    },
                    'scan_details': scanner_results,
                    'paths_scanned': scanned_paths
                }
                
                # Store completion step and execution log
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    loop.run_until_complete(asyncio.gather(
                        scan_execution_service.store_scanner_step(session_id, completion_step),
                        scan_execution_service.store_scan_execution_log(session_id, execution_log_data)
                    ))
                finally:
                    loop.close()
                
                # Add scanner result to the list
                scanner_results_list.append(scanner_result)
                
                # Update session with detailed results
                update_discovery_session(session_id, {
                    'results.agents_found': total_agents_found,
                    'results.models_found': total_models_found,
                    'results.summary': generate_user_friendly_summary(total_agents_found, total_models_found, scanner_results_list),
                    f'scanner_details.{scanner_type}': {
                        'status': 'completed',
                        'execution_duration': execution_duration,
                        'items_found': len(agents_found) + len(models_found),
                        'agents_found': len(agents_found),
                        'models_found': len(models_found),
                        'started_at': start_time.isoformat(),
                        'completed_at': end_time.isoformat(),
                        'performance_metrics': scanner_results.get('performance_metrics', {}),
                        'paths_scanned': scanned_paths
                    },
                    '$push': {
                        'execution_log': [start_step, completion_step]
                    }
                })
                
            except Exception as e:
                end_time = datetime.now(timezone.utc)
                logger.error(f"Scanner {scanner_type} execution failed: {e}")
                scanner_result['items_found'] = 0
                scanner_result['errors'].append(str(e))
                scanner_result['status'] = 'failed'
                scanner_result['completed_at'] = end_time
                
                # Log scanner failure
                failure_step = {
                    'timestamp': end_time.isoformat(),
                    'step': f'Failed {scanner_type} scanner',
                    'description': f'Error in {scanner_descriptions.get(scanner_type, scanner_type)}',
                    'status': 'failed',
                    'details': {
                        'scanner_type': scanner_type,
                        'error': str(e)
                    }
                }
                
                # Update session with scanner failure details
                collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_discovery_sessions)
                collection.update_one(
                    {'session_id': session_id},
                    {
                        '$set': {
                            f'scanner_details.{scanner_type}': {
                                'status': 'failed',
                                'error': str(e),
                                'completed_at': end_time.isoformat()
                            }
                        },
                        '$push': {
                            'execution_log': failure_step
                        }
                    }
                )
            
            scanner_result['completed_at'] = datetime.now(timezone.utc)
            scanner_result['status'] = 'completed'
            
            # Update session with scanner results
            if collection is not None:
                collection.update_one(
                    {'session_id': session_id},
                    {'$push': {'scanner_results': scanner_result}}
                )
            
            completed_scanners += 1
            
        except Exception as e:
            logger.error(f"Scanner {scanner_type} failed", error=str(e))
            scanner_result = {
                'scanner_type': scanner_type,
                'started_at': datetime.now(timezone.utc),
                'completed_at': datetime.now(timezone.utc),
                'status': 'failed',
                'items_found': 0,
                'errors': [str(e)],
                'warnings': []
            }
            
            if collection is not None:
                collection.update_one(
                    {'session_id': session_id},
                    {'$push': {'scanner_results': scanner_result}}
                )
    
    # Update final session status - only complete if all scanners are done
    final_results = {
        'agents_found': total_agents_found,
        'models_found': total_models_found,
        'new_agents': total_agents_found,  # Simplified for demo
        'new_models': total_models_found,  # Simplified for demo
        'updated_agents': 0,
        'updated_models': 0
    }
    
    # Determine session status based on scanner completion
    session_status = 'completed' if completed_scanners == total_scanners else 'running'
    
    if collection is not None:
        update_data = {
            'status': session_status,
            'results': final_results,
            'performance.total_duration_seconds': 30.0,  # Mock duration
            # keep progress in sync for UI table rendering
            'progress.status': session_status,
            'progress.completed_scanners': completed_scanners,
            'progress.total_scanners': total_scanners,
            'progress.current_step': 'Completed' if session_status == 'completed' else 'Running',
            'progress.percentage': 100 if session_status == 'completed' else int((completed_scanners / max(1, total_scanners)) * 100),
            'updated_at': datetime.now(timezone.utc)
        }
        
        # Only set completed_at if all scanners are done
        if session_status == 'completed':
            update_data['completed_at'] = datetime.now(timezone.utc)
        
        collection.update_one(
            {'session_id': session_id},
            {'$set': update_data}
        )
    
    return {
        'session_id': session_id,
        'status': session_status,
        'agents_found': total_agents_found,
        'models_found': total_models_found,
        'scanners_completed': completed_scanners,
        'total_scanners': total_scanners
    }

@celery_app.task(bind=True, name='app.tasks.discovery_tasks.run_scheduled_discovery_scan')
def run_scheduled_discovery_scan(self):
    """Run a scheduled discovery scan"""
    logger.info("Running scheduled discovery scan", task_id=self.request.id)
    
    try:
        result = run_discovery_scan.delay()
        return {
            'scheduled_scan_triggered': True,
            'discovery_task_id': result.id,
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
    except Exception as exc:
        logger.error("Scheduled discovery scan failed", error=str(exc))
        raise self.retry(exc=exc, countdown=300, max_retries=2)

@celery_app.task(bind=True, name='app.tasks.discovery_tasks.run_targeted_scan')
def run_targeted_scan(self, target_hosts: List[str], scanner_types: List[str] = None):
    """
    Run a targeted discovery scan for specific hosts
    
    Args:
        target_hosts: List of hosts to scan
        scanner_types: List of scanner types to run
    """
    logger.info(
        "Starting targeted scan",
        task_id=self.request.id,
        target_hosts=target_hosts,
        scanner_types=scanner_types
    )
    
    try:
        # This would implement targeted scanning logic
        # For now, return empty results since we're removing mock data
        return {
            'target_hosts': target_hosts,
            'scanner_types': scanner_types or ['all'],
            'status': 'completed',
            'agents_found': 0,
            'models_found': 0,
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
    except Exception as exc:
        logger.error("Targeted scan failed", error=str(exc))
        raise self.retry(exc=exc, countdown=60, max_retries=3)

@celery_app.task(bind=True, name='app.tasks.discovery_tasks.validate_discovery_results')
def validate_discovery_results(self, session_id: str):
    """
    Validate and clean up discovery results
    
    Args:
        session_id: Discovery session ID to validate
    """
    logger.info("Validating discovery results", session_id=session_id)
    
    try:
        # Get discovery session
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_discovery_sessions)
        session = collection.find_one({'session_id': session_id})
        
        if not session:
            raise ValueError(f"Discovery session {session_id} not found")
        
        # Validate results (implement validation logic)
        validation_results = {
            'session_id': session_id,
            'valid_agents': 0,
            'invalid_agents': 0,
            'valid_models': 0,
            'invalid_models': 0,
            'validation_errors': [],
            'status': 'completed'
        }
        
        # Update session with validation results
        collection.update_one(
            {'session_id': session_id},
            {
                '$set': {
                    'validation_results': validation_results,
                    'updated_at': datetime.now(timezone.utc)
                }
            }
        )
        
        return validation_results
        
    except Exception as exc:
        logger.error("Validation failed", session_id=session_id, error=str(exc))
        raise self.retry(exc=exc, countdown=60, max_retries=2)

def categorize_path_scanner_results(results: List[Dict[str, Any]], ai_stack_config: Dict[str, Any]) -> tuple:
    """Categorize raw items from PathScannerTask into agents and models"""
    agents = []
    models = []
    
    # Agent types (AI/ML specific services and applications)
    agent_types = ai_stack_config.get('agent_types', [
        'ai_agent', 'ai_service', 'ai_tool', 'ai_component', 'ai_framework',
        'ml_service', 'ml_platform', 'model_serving', 'ai_model_service', 
        'ai_framework_service', 'ai_config_service', 'nlp_framework', 'ml_framework',
        'ai_ui_framework', 'ai_development_environment', 'ai_workflow_engine',
        'ai_api_client', 'ai_compressed_file', 'ai_archive'
    ])
    
    # Model types (actual AI models, frameworks, and model files)
    model_types = ai_stack_config.get('model_types', [
        'model', 'ai_model', 'llm_model', 'embedding_model', 'ml_model',
        'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx', 'safetensors',
        'language_model', 'text_model', 'generative_model', 'transformer_model',
        'neural_network', 'deep_learning_model', 'inference_model', 'ai_dependencies'
    ])
    
    # Infrastructure components to exclude
    infrastructure_components = ai_stack_config.get('infrastructure_components', [
        'mongodb', 'mongo', 'redis', 'postgresql', 'mysql', 'sqlite', 'elasticsearch',
        'kibana', 'logstash', 'beats', 'influxdb', 'prometheus', 'grafana',
        'celery', 'rabbitmq', 'kafka', 'pulsar', 'nats', 'zeromq', 'activemq',
        'nginx', 'apache', 'tomcat', 'jetty', 'undertow', 'gunicorn', 'uwsgi',
        'docker', 'kubernetes', 'k8s', 'helm', 'terraform', 'ansible', 'vagrant',
        'nodejs', 'npm', 'yarn', 'webpack', 'babel', 'eslint', 'prettier',
        'git', 'github', 'gitlab', 'bitbucket', 'jenkins', 'gitlab-ci'
    ])
    
    # Non-AI file patterns to exclude (UI components, generic files, etc.)
    non_ai_file_patterns = [
        # JavaScript UI components
        'sharp.js', 'outlined.js', 'filled.js', 'rounded.js', 'two-tone.js',
        'material-ui', 'mui', 'react', 'vue', 'angular', 'bootstrap',
        'icons', 'components', 'ui', 'frontend', 'client',
        
        # Generic file extensions
        '.js', '.ts', '.jsx', '.tsx', '.css', '.scss', '.sass', '.less',
        '.html', '.htm', '.xml', '.svg', '.png', '.jpg', '.jpeg', '.gif',
        '.ico', '.woff', '.woff2', '.ttf', '.eot',
        
        # Build and config files
        'webpack', 'babel', 'eslint', 'prettier', 'rollup', 'vite',
        'package.json', 'yarn.lock', 'package-lock.json',
        
        # Documentation and assets
        'readme', 'changelog', 'license', 'contributing', 'docs',
        'assets', 'static', 'public', 'dist', 'build'
    ]
    
    # AI framework and model service indicators
    model_indicators = ai_stack_config.get('ai_model_indicators', [
        'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx',
        'safetensors', 'model', 'inference', 'embedding', 'llm', 'gpt',
        'bert', 'roberta', 'distilbert', 't5', 'whisper', 'stable-diffusion',
        'dall-e', 'claude', 'gemini', 'llama', 'falcon', 'mistral'
    ])
    
    # AI/ML frameworks
    ai_ml_frameworks = ai_stack_config.get('ai_ml_frameworks', [
        'tensorflow', 'pytorch', 'torch', 'keras', 'scikit-learn', 'sklearn',
        'huggingface', 'transformers', 'openai', 'anthropic', 'cohere', 'langchain',
        'streamlit', 'gradio', 'mlflow', 'wandb', 'onnx', 'safetensors',
        'jupyter', 'ipython', 'notebook', 'chroma', 'pinecone', 'weaviate'
    ])
    
    for result in results:
        result_type = result.get('type', 'unknown').lower()
        result_name = result.get('name', '').lower()
        result_framework = result.get('framework', '').lower()
        result_path = result.get('path', '').lower()
        matched_keywords = result.get('matched_keywords', [])
        
        # Store matched keywords for debugging
        matched_patterns = []
        
        # CONTENT-BASED FILTERING: Only accept items that have AI/ML content
        # Check if the item has matched keywords (indicating AI/ML content was found)
        has_ai_content = matched_keywords and len(matched_keywords) > 0
        
        # Also check for AI file types that indicate content analysis was performed
        ai_content_types = ['ai_file', 'ai_compressed_file', 'ai_archive', 'ai_dependencies']
        is_ai_content_type = result_type in ai_content_types
        
        # If no AI content was found, exclude the item
        if not has_ai_content and not is_ai_content_type:
            result['matched_keywords'] = []
            result['categorization_reason'] = "Excluded: No AI/ML content found in file"
            continue  # Skip files without AI content
        
        # Check if it's an infrastructure component (exclude these)
        is_infrastructure = any(
            infra in result_name or 
            infra in result_framework or 
            infra in result_type or
            infra in result_path
            for infra in infrastructure_components
        )
        
        if is_infrastructure:
            matched_keywords.extend([infra for infra in infrastructure_components 
                                    if infra in result_name or infra in result_framework or infra in result_type or infra in result_path])
            result['matched_keywords'] = matched_keywords
            result['categorization_reason'] = f"Excluded as infrastructure component: {', '.join(matched_keywords)}"
            continue  # Skip infrastructure components
        
        # Check if it's a non-AI file pattern (exclude these)
        is_non_ai_file = any(
            pattern in result_name or 
            pattern in result_path or
            pattern in result_type
            for pattern in non_ai_file_patterns
        )
        
        if is_non_ai_file:
            matched_patterns.extend([pattern for pattern in non_ai_file_patterns 
                                    if pattern in result_name or pattern in result_path or pattern in result_type])
            result['matched_keywords'] = matched_patterns
            result['categorization_reason'] = f"Excluded as non-AI file: {', '.join(matched_patterns)}"
            continue  # Skip non-AI files
        
        # Check if it's explicitly a model type or contains model indicators
        # But exclude common non-model files and patterns
        non_model_patterns = [
            # Common file types
            'requirements.txt', 'package.json', 'dockerfile', 'docker-compose.yml',
            'readme.md', 'readme.txt', 'license', 'changelog', 'makefile',
            'openapi_spec.json', 'swagger.json', 'api_spec.json', 'schema.json',
            'config.json', 'settings.json', 'app.json', 'manifest.json',
            '.gitignore', '.dockerignore', '.env', '.env.example',
            'setup.py', 'pyproject.toml', 'poetry.lock', 'pipfile',
            'yarn.lock', 'package-lock.json', 'composer.json', 'gemfile',
            'cargo.toml', 'go.mod', 'pom.xml', 'build.gradle',
            'index.html', 'index.js', 'main.py', 'app.py', 'server.py',
            
            # Log files
            '.log', '.logs', 'log_', '_log', 'celery', 'worker', 'flower',
            
            # Common Python files that are not models
            'model.py', 'models.py', 'models_simple.py', 'agent.py', 'agents.py',
            'config.py', 'settings.py', 'utils.py', 'helpers.py', 'base.py',
            'main.py', 'app.py', 'server.py', 'client.py', 'api.py',
            'test_', 'tests/', 'spec/', 'specs/', 'example', 'sample',
            'doc', 'docs/', 'documentation', 'tutorial', 'guide',
            
            # Backup and config files
            'config_backup_', 'backup_', '.backup', '.bak',
        ]
        
        # Check if it's a non-model pattern
        # But don't filter out AI files that contain AI content
        is_non_model = any(
            pattern in result_name or pattern in result_type
            for pattern in non_model_patterns
        )
        
        # Don't filter out AI files even if they match non-model patterns
        is_ai_file = result_type in ['ai_file', 'ai_compressed_file', 'ai_archive', 'ai_dependencies']
        
        if is_non_model and not is_ai_file:
            continue  # Skip non-model files (but keep AI files)
        
        # Strong model indicators (files that are definitely models)
        strong_model_indicators = [
            '.safetensors', '.bin', '.pt', '.pth', '.ckpt', '.pkl', '.joblib',
            '.onnx', '.tflite', '.h5', '.pb', '.tflite', '.mlmodel',
            'model', 'checkpoint', 'weights', 'embeddings', 'tokenizer'
        ]
        
        is_strong_model = any(
            indicator in result_name or indicator in result_type
            for indicator in strong_model_indicators
        )

        # SPECIAL HANDLING: content-based AI files should be persisted
        # If it's an ai_file/ai_compressed_file/ai_archive with AI content, decide bucket
        if result_type in ['ai_file', 'ai_compressed_file', 'ai_archive']:
            model_like = (
                is_strong_model or
                any(framework in result_framework for framework in ai_ml_frameworks) or
                any(framework in result_name for framework in ai_ml_frameworks) or
                any(ind in result_name for ind in model_indicators)
            )
            if model_like:
                # Store as model
                result['matched_keywords'] = matched_keywords or ["content_ai"]
                result['categorization_reason'] = result.get('categorization_reason', 'AI content with model indicators')
                models.append(result)
                continue
            else:
                # Store as agent component
                result['type'] = 'ai_component'
                result['matched_keywords'] = matched_keywords or ["content_ai"]
                result['categorization_reason'] = result.get('categorization_reason', 'AI content detected; stored as AI component')
                agents.append(result)
                continue
        
        # Check if it's a model
        model_keywords = []
        if result_type in model_types:
            model_keywords.append(f"type:{result_type}")
        if any(indicator in result_name for indicator in model_indicators):
            model_keywords.extend([f"indicator:{ind}" for ind in model_indicators if ind in result_name])
        if any(framework in result_name for framework in ai_ml_frameworks):
            model_keywords.extend([f"framework:{fw}" for fw in ai_ml_frameworks if fw in result_name])
        if any(framework in result_framework for framework in ai_ml_frameworks):
            model_keywords.extend([f"framework_field:{fw}" for fw in ai_ml_frameworks if fw in result_framework])
        if is_strong_model:
            model_keywords.append("strong_model_indicator")
        
        is_model = (
            result_type in model_types or
            any(indicator in result_name for indicator in model_indicators) or
            any(framework in result_name for framework in ai_ml_frameworks) or
            any(framework in result_framework for framework in ai_ml_frameworks) or  # Check framework field too
            is_strong_model
        )
        
        if is_model:
            result['matched_keywords'] = model_keywords
            result['categorization_reason'] = f"Categorized as model: {', '.join(model_keywords)}"
            models.append(result)
        else:
            # Check if it's an agent (AI/ML service or application)
            agent_keywords = []
            if result_type in agent_types:
                agent_keywords.append(f"type:{result_type}")
            if any(framework in result_name for framework in ai_ml_frameworks):
                agent_keywords.extend([f"framework:{fw}" for fw in ai_ml_frameworks if fw in result_name])
            if any(indicator in result_name for indicator in model_indicators):
                agent_keywords.extend([f"indicator:{ind}" for ind in model_indicators if ind in result_name])
            
            is_agent = (
                result_type in agent_types or
                any(framework in result_name for framework in ai_ml_frameworks) or
                any(indicator in result_name for indicator in model_indicators)
            )
            
            if is_agent:
                result['matched_keywords'] = agent_keywords
                result['categorization_reason'] = f"Categorized as agent: {', '.join(agent_keywords)}"
                agents.append(result)
            else:
                result['matched_keywords'] = []
                result['categorization_reason'] = "Not categorized as AI/ML component"
    
    return agents, models

@celery_app.task(bind=True, name='app.tasks.discovery_tasks.enrich_and_store_item', max_retries=3, default_retry_delay=60)
def enrich_and_store_item(self, item: Dict[str, Any], item_category: str, session_id: str):
    """
    Enriches all discovered items, creating clean, user-facing metadata.
    """
    item_name = item.get("name", "Unknown")
    logger.info(f"Enriching and storing {item_category}: {item_name}")
    
    try:
        llm_service = get_llm_service()
        if not llm_service:
            logger.warning("LLM Service not available, storing with basic info.")
            # Fallback to store without enrichment if LLM is down
            if item_category == 'agent': _store_single_agent(item, session_id)
            elif item_category == 'model': _store_single_model(item, session_id)
            return

        # Step 1: Get the full enrichment data from the LLM
        enrichment_data = llm_service.enrich_discovered_item(item, item_category)

        # Step 2: Prepare the item for storage based on classification
        if 'metadata' not in item: item['metadata'] = {}
        
        # Always set the description field to the new summary format
        item['description'] = enrichment_data.get('summary', f"Discovered component: {item_name}")

        if enrichment_data.get("is_ai_related") is True:
            # --- This is a TRUE AI ASSET ---
            logger.info(f"Storing fully enriched AI asset: {item_name}")
            
            # Update type and tags from LLM suggestions
            
            item['type'] = enrichment_data.get('suggested_type', item.get('type'))
            item['type'] = item['type'].lower().replace(' ', '_')
            item['tags'] = sorted(list(set(item.get('tags', [])).union(set(enrichment_data.get('suggested_tags', [])))))
            
            # Create the CLEAN, user-facing metadata object
            clean_llm_metadata = {
                "summary": enrichment_data.get('summary'),
                "reasoning": enrichment_data.get('reasoning')
            }
            item['metadata']['llm_enrichment'] = clean_llm_metadata
            
        else:
            # --- This is a NON-AI ASSET ---
            logger.info(f"Storing non-AI asset with simple description: {item_name}")
            
            # Ensure no LLM analysis is stored for non-AI components
            item['metadata']['llm_enrichment'] = {}

        # Step 3: Store the item in the correct collection
        if item_category == 'agent':
            _store_single_agent(item, session_id)
        elif item_category == 'model':
            _store_single_model(item, session_id)

    except Exception as e:
        logger.error(f"Failed to process and store item {item_name}. Error: {e}", exc_info=True)
        raise self.retry(exc=e)

def _store_single_agent(agent: Dict[str, Any], session_id: str):
    """Helper function to store a single agent document."""
    agents_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_agents)
    
    if not agent.get("agent_id"):
        name = agent.get("name", "Unknown Agent")
        path = agent.get("path", "")
        agent["agent_id"] = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{name}_{path}_{session_id}"))

    original_name = agent.get("name", "Unknown Agent")
    server_ip = agent.get("server_ip", "localhost")
    port = agent.get("port", 0)
    path = agent.get("path", "")
    package_path = agent.get("metadata", {}).get("package_path", "")
    unique_path = package_path if package_path else path
    
    key_string = "_".join([str(server_ip), str(port), unique_path, original_name])
    key_hash = hashlib.md5(key_string.encode()).hexdigest()[:8]
    unique_name = f"{original_name}_{key_hash}"
    
    agent_data = {
        "agent_id": agent["agent_id"], "name": unique_name, "original_name": original_name,
        "type": agent.get("type", "ai_agent"), "status": agent.get("status", "active"),
        "framework": agent.get("framework", "unknown"), "description": agent.get("description", ""),
        "endpoint": agent.get("endpoint", ""), "path": path, "server_ip": server_ip, "port": port,
        "metadata": agent.get("metadata", {}), "discovered_at": agent.get("discovered_at", datetime.now(timezone.utc)),
        "last_seen": datetime.now(timezone.utc), "discovery_method": agent.get("discovery_method", "path_scanner"),
        "tags": agent.get("tags", []), "discovery_session": session_id
    }
    
    query_key = {"name": unique_name, "server_ip": server_ip, "port": port}
    
    agents_collection.update_one(
        query_key,
        {"$set": agent_data, "$setOnInsert": {"created_at": datetime.now(timezone.utc)}},
        upsert=True
    )
    logger.info(f"Stored or updated agent: {unique_name}")

def _store_single_model(model: Dict[str, Any], session_id: str):
    """Helper function to store a single model document."""
    models_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_models)

    original_name = model.get("name", "Unknown Model")
    server_ip = model.get("server_ip", "localhost")
    port = model.get("port", 0)
    path = model.get("path", "")
    
    key_components = [str(server_ip), str(port), path, original_name]
    key_string = "_".join(key_components)
    key_hash = hashlib.md5(key_string.encode()).hexdigest()[:8]
    unique_name = f"{original_name}_{key_hash}"

    model_data = {
        "model_id": model.get("model_id", str(uuid.uuid4())), "name": unique_name,
        "original_name": original_name, "type": model.get("type", "unknown"),
        "provider": model.get("provider", "unknown"), "status": model.get("status", "active"),
        "description": model.get("description", ""), "endpoint": model.get("endpoint", ""),
        "path": path, "server_ip": server_ip, "port": port, "metadata": model.get("metadata", {}),
        "discovered_at": model.get("discovered_at", datetime.now(timezone.utc)),
        "last_seen": datetime.now(timezone.utc), "discovery_method": model.get("discovery_method", "unknown"),
        "tags": model.get("tags", []), "discovery_session": session_id
    }
    
    query_key = {"name": unique_name, "server_ip": server_ip, "port": port}
    
    models_collection.update_one(
        query_key,
        {"$set": model_data, "$setOnInsert": {"created_at": datetime.now(timezone.utc)}},
        upsert=True
    )
    logger.info(f"Stored or updated model: {unique_name}")
def run_scanner_sync(scanner, session_id: str) -> Dict[str, Any]:
    """Run a scanner synchronously and return results"""
    try:
        # Get AI stack configuration from system_config
        from app.config.config_manager import config_manager
        try:
            scanner_config = config_manager.get_scanner_config('service_paths') or {}
            ai_stack_config = (scanner_config.get('ai_stack') or {}) if isinstance(scanner_config, dict) else {}
        except Exception:
            ai_stack_config = {}
        
        # Create a new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            # Call the scanner's scan method
            results = loop.run_until_complete(scanner.scan())
            
            # Check if this is a PathScannerTask (returns raw items that need categorization)
            if hasattr(scanner, 'task_type') and scanner.task_type in ['service_path', 'python_env', 'application_dir']:
                # PathScannerTask returns raw items, categorize them
                agents, models = categorize_path_scanner_results(results, ai_stack_config)
            else:
                # Other scanners return pre-categorized results
                agents = results.get('agents', [])
                models = results.get('models', [])
            
            # Agent types (AI/ML specific services and applications)
            agent_types = ai_stack_config.get('agent_types', [
                'ai_agent', 'ai_service', 'ai_tool', 'ai_component', 'ai_framework',
                'ml_service', 'ml_platform', 'model_serving', 'ai_model_service', 
                'ai_framework_service', 'ai_config_service', 'nlp_framework', 'ml_framework',
                'ai_ui_framework', 'ai_development_environment', 'ai_workflow_engine',
                'ai_api_client', 'ai_compressed_file', 'ai_archive'
            ])
            
            # Model types (actual AI models, frameworks, and model files)
            model_types = ai_stack_config.get('model_types', [
                'model', 'ai_model', 'llm_model', 'embedding_model', 'ml_model',
                'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx', 'safetensors',
                'language_model', 'text_model', 'generative_model', 'transformer_model',
                'neural_network', 'deep_learning_model', 'inference_model'
            ])
            
            # Infrastructure components to exclude
            infrastructure_components = ai_stack_config.get('infrastructure_components', [
                'mongodb', 'mongo', 'redis', 'postgresql', 'mysql', 'sqlite', 'elasticsearch',
                'kibana', 'logstash', 'beats', 'influxdb', 'prometheus', 'grafana',
                'celery', 'rabbitmq', 'kafka', 'pulsar', 'nats', 'zeromq', 'activemq',
                'nginx', 'apache', 'tomcat', 'jetty', 'undertow', 'gunicorn', 'uwsgi',
                'docker', 'kubernetes', 'k8s', 'helm', 'terraform', 'ansible', 'vagrant',
                'nodejs', 'npm', 'yarn', 'webpack', 'babel', 'eslint', 'prettier',
                'git', 'github', 'gitlab', 'bitbucket', 'jenkins', 'gitlab-ci'
            ])
            
            # AI framework and model service indicators
            model_indicators = ai_stack_config.get('ai_model_indicators', [
                'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx',
                'safetensors', 'model', 'inference', 'embedding', 'llm', 'gpt',
                'bert', 'roberta', 'distilbert', 't5', 'whisper', 'stable-diffusion',
                'dall-e', 'claude', 'gemini', 'llama', 'falcon', 'mistral'
            ])
            
            # AI/ML frameworks
            ai_ml_frameworks = ai_stack_config.get('ai_ml_frameworks', [
                'tensorflow', 'pytorch', 'torch', 'keras', 'scikit-learn', 'sklearn',
                'huggingface', 'transformers', 'openai', 'anthropic', 'cohere', 'langchain',
                'streamlit', 'gradio', 'mlflow', 'wandb', 'onnx', 'safetensors',
                'jupyter', 'ipython', 'notebook', 'chroma', 'pinecone', 'weaviate'
            ])
            
            for result in results:
                result_type = result.get('type', 'unknown').lower()
                result_name = result.get('name', '').lower()
                result_framework = result.get('framework', '').lower()
                
                # Check if it's an infrastructure component (exclude these)
                is_infrastructure = any(
                    infra in result_name or 
                    infra in result_framework or 
                    infra in result_type
                    for infra in infrastructure_components
                )
                
                if is_infrastructure:
                    continue  # Skip infrastructure components
                
                # Check if it's explicitly a model type or contains model indicators
                # But exclude common non-model files and patterns
                non_model_patterns = [
                    # Common file types
                    'requirements.txt', 'package.json', 'dockerfile', 'docker-compose.yml',
                    'readme.md', 'readme.txt', 'license', 'changelog', 'makefile',
                    'openapi_spec.json', 'swagger.json', 'api_spec.json', 'schema.json',
                    'config.json', 'settings.json', 'app.json', 'manifest.json',
                    '.gitignore', '.dockerignore', '.env', '.env.example',
                    'setup.py', 'pyproject.toml', 'poetry.lock', 'pipfile',
                    'yarn.lock', 'package-lock.json', 'composer.json', 'gemfile',
                    'cargo.toml', 'go.mod', 'pom.xml', 'build.gradle',
                    'index.html', 'index.js', 'main.py', 'app.py', 'server.py',
                    
                    # Log files
                    '.log', '.logs', 'log_', '_log', 'celery', 'worker', 'flower',
                    
                    # Test and documentation
                    'test_', 'tests/', 'spec/', 'specs/', 'example', 'sample',
                    'doc', 'docs/', 'documentation', 'tutorial', 'guide',
                    
                    # Configuration and data files
                    'patterns.json', 'embeddings.json', 'config_', 'settings_',
                    'data.json', 'metadata.json', 'info.json', 'stats.json',
                    'network_categories.json', 'card_network', 'categories.json',
                    
                    # Monitoring and infrastructure configs
                    'prometheus', 'grafana', 'agent.yml', 'monitoring', 'metrics',
                    'alert', 'dashboard', 'probe', 'scrape', 'target',
                    
                    # Development files
                    'dev', 'development', 'staging', 'production', 'local',
                    'debug', 'trace', 'error', 'warning', 'info'
                ]
                
                # Skip if it matches any non-model pattern
                if any(pattern in result_name.lower() for pattern in non_model_patterns):
                    continue
                
                # Additional check: only consider it a model if it has strong AI/ML indicators
                strong_model_indicators = [
                    'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx',
                    'safetensors', 'model', 'llm', 'gpt', 'bert', 'roberta', 'distilbert',
                    't5', 'whisper', 'stable-diffusion', 'claude', 'gemini', 'llama',
                    'falcon', 'mistral', 'checkpoint', 'weights', 'state_dict',
                    'pytorch_model', 'tf_model', 'saved_model', 'tflite', 'coreml',
                    'tensorrt', 'openvino', 'inference', 'embedding', 'neural',
                    'transformer', 'language_model', 'generative_model'
                ]
                
                # Only proceed with model detection if it has strong indicators
                has_strong_indicators = any(
                    indicator in result_name.lower() or 
                    indicator in result_framework.lower() or 
                    indicator in result_type.lower()
                    for indicator in strong_model_indicators
                )
                
                if not has_strong_indicators:
                    continue
                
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
                else:
                    # Check if it's an agent type (services that USE AI models)
                    is_agent = False
                    
                    # Check for explicit agent types
                    if result_type in agent_types:
                        is_agent = True
                    
                    # Check for AI/ML specific frameworks
                    if any(fw in result_framework.lower() for fw in ai_ml_frameworks):
                        is_agent = True
                    
                    # Check for AI service types
                    ai_service_types = ai_stack_config.get('ai_service_types', [
                        'ml_service', 'ai_service', 'model_service', 'ai_model_service', 
                        'ai_framework_service', 'ai_config_service', 'llm_service',
                        'embedding_service', 'vector_service', 'ai_pipeline', 'ai_workflow'
                    ])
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
                    else:
                        # Default to agent for unknown types (most AI-related discoveries are services)
                        agents.append(result)
            
            return {
                'agents': agents,
                'models': models,
                'errors': [],
                'warnings': []
            }
        except Exception as e:
            logger.error(f"Error running scanner {scanner.get_scanner_type()}", error=str(e))
            return {
                'agents': [],
                'models': [],
                'errors': [str(e)],
                'warnings': []
            }
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"Scanner execution failed: {e}")
        return {
            'agents': [],
            'models': [],
            'errors': [str(e)],
            'warnings': []
        }

async def run_scanner_async(scanner, session_id: str) -> Dict[str, Any]:
    """Run a scanner asynchronously and return results"""
    try:
        # This would call the actual scanner's scan method
        # For now, return empty results since we're removing mock data
        return {
            'agents': [],
            'models': [],
            'errors': [],
            'warnings': []
        }
    except Exception as e:
        logger.error(f"Scanner execution failed: {e}")
        return {
            'agents': [],
            'models': [],
            'errors': [str(e)],
            'warnings': []
        }

def store_agents_in_db_sync(agents: List[Dict[str, Any]], session_id: str):
    """Store discovered agents in MongoDB synchronously"""
    try:
        agents_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_agents)
        
        stored_count = 0
        for agent in agents:
            # Generate a unique agent_id if not present
            if not agent.get("agent_id"):
                # Create a deterministic ID based on name and path
                name = agent.get("name", "Unknown Agent")
                path = agent.get("path", "")
                agent_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{name}_{path}_{session_id}"))
            else:
                agent_id = agent.get("agent_id")
            
            # Create unique name using server_ip + port + path + name to avoid duplicate key constraints
            original_name = agent.get("name", "Unknown Agent")
            server_ip = agent.get("server_ip", "localhost")
            port = agent.get("port", 0)
            path = agent.get("path", "")
            package_path = agent.get("metadata", {}).get("package_path", "")
            
            # Use package_path for Python packages, otherwise use path
            unique_path = package_path if package_path else path
            
            # Create unique name by combining server_ip + port + path + name
            import hashlib
            key_components = [str(server_ip), str(port), unique_path, original_name]
            key_string = "_".join(key_components)
            key_hash = hashlib.md5(key_string.encode()).hexdigest()[:8]
            unique_name = f"{original_name}_{key_hash}"
            
            # Ensure agent has required fields with better defaults
            agent_data = {
                "agent_id": agent_id,
                "name": unique_name,
                "type": agent.get("type", "ai_agent"),
                "status": agent.get("status", "active"),
                "framework": agent.get("framework", "unknown"),
                "description": agent.get("description", ""),
                "endpoint": agent.get("endpoint", ""),
                "path": path,  # Add path information
                "server_ip": agent.get("server_ip", "localhost"),  # Add server_ip with default
                "port": agent.get("port", 0),  # Add port with default
                "metadata": agent.get("metadata", {}),
                "discovered_at": agent.get("discovered_at", datetime.now(timezone.utc)),
                "last_seen": agent.get("last_seen", datetime.now(timezone.utc)),
                "discovery_method": agent.get("discovery_method", "path_scanner"),
                "tags": agent.get("tags", []),
                "discovery_session": session_id,
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
            
            # Insert or update agent - use name+server_ip+port as the unique key
            try:
                result = agents_collection.update_one(
                    {
                        "name": agent_data["name"],
                        "server_ip": agent_data["server_ip"],
                        "port": agent_data["port"]
                    },
                    {"$set": agent_data},
                    upsert=True
                )
            except Exception as e:
                # If update fails due to unique constraint, try to find and update by agent_id
                logger.warning(f"Update failed for {agent_data['name']}, trying by agent_id: {e}")
                result = agents_collection.update_one(
                    {"agent_id": agent_data["agent_id"]},
                    {"$set": agent_data},
                    upsert=True
                )
            
            if result.upserted_id or result.modified_count > 0:
                stored_count += 1
            
        logger.info(f"Stored {stored_count} agents in database (processed {len(agents)} total)")
        
    except Exception as e:
        logger.error(f"Failed to store agents: {e}")
        import traceback
        traceback.print_exc()

def store_models_in_db_sync(models: List[Dict[str, Any]], session_id: str):
    """Store discovered models in MongoDB synchronously"""
    try:
        models_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_models)
        
        for model in models:
            # Create unique name using server_ip + port + path + name to avoid duplicate key constraints
            original_name = model.get("name", "Unknown Model")
            server_ip = model.get("server_ip", "localhost")
            port = model.get("port", 0)
            path = model.get("path", "")
            
            # Create unique name by combining server_ip + port + path + name
            import hashlib
            key_components = [str(server_ip), str(port), path, original_name]
            key_string = "_".join(key_components)
            key_hash = hashlib.md5(key_string.encode()).hexdigest()[:8]
            unique_name = f"{original_name}_{key_hash}"
            
            # Ensure model has required fields with proper defaults
            model_data = {
                "model_id": model.get("model_id", str(uuid.uuid4())),
                "name": unique_name,
                "type": model.get("type", "unknown"),
                "provider": model.get("provider", "unknown"),
                "status": model.get("status", "active"),
                "description": model.get("description", ""),
                "endpoint": model.get("endpoint", ""),
                "path": path,  # Add path information
                "server_ip": server_ip,  # Add server_ip with default
                "port": port,  # Add port with default
                "metadata": model.get("metadata", {}),
                "discovered_at": model.get("discovered_at", datetime.now(timezone.utc)),
                "last_seen": model.get("last_seen", datetime.now(timezone.utc)),
                "discovery_method": model.get("discovery_method", "unknown"),
                "tags": model.get("tags", []),
                "discovery_session": session_id,
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
            
            # Insert or update model - use name+server_ip+port as the unique key
            try:
                result = models_collection.update_one(
                    {
                        "name": model_data["name"],
                        "server_ip": model_data["server_ip"],
                        "port": model_data["port"]
                    },
                    {"$set": model_data},
                    upsert=True
                )
            except Exception as e:
                # If update fails due to unique constraint, try to find and update by model_id
                logger.warning(f"Update failed for {model_data['name']}, trying by model_id: {e}")
                result = models_collection.update_one(
                    {"model_id": model_data["model_id"]},
                    {"$set": model_data},
                    upsert=True
                )
            
        logger.info(f"Stored {len(models)} models in database")
        
    except Exception as e:
        logger.error(f"Failed to store models: {e}")

async def store_agents_in_db(agents: List[Dict[str, Any]], session_id: str):
    """Store discovered agents in MongoDB"""
    try:
        agents_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_agents)
        
        for agent in agents:
            # Create unique name using server_ip + port + path + name to avoid duplicate key constraints
            original_name = agent.get("name", "Unknown Agent")
            server_ip = agent.get("server_ip", "localhost")
            port = agent.get("port", 0)
            path = agent.get("path", "")
            package_path = agent.get("metadata", {}).get("package_path", "")
            
            # Use package_path for Python packages, otherwise use path
            unique_path = package_path if package_path else path
            
            # Create unique name by combining server_ip + port + path + name
            import hashlib
            key_components = [str(server_ip), str(port), unique_path, original_name]
            key_string = "_".join(key_components)
            key_hash = hashlib.md5(key_string.encode()).hexdigest()[:8]
            unique_name = f"{original_name}_{key_hash}"
            
            # Ensure agent has required fields
            agent_data = {
                "agent_id": agent.get("agent_id", str(uuid.uuid4())),
                "name": unique_name,
                "type": agent.get("type", "ai_agent"),
                "status": agent.get("status", "active"),
                "framework": agent.get("framework", "unknown"),
                "description": agent.get("description", ""),
                "endpoint": agent.get("endpoint", ""),
                "path": path,  # Add path information
                "server_ip": agent.get("server_ip", "localhost"),  # Add server_ip with default
                "port": agent.get("port", 0),  # Add port with default
                "metadata": agent.get("metadata", {}),
                "discovered_at": agent.get("discovered_at", datetime.now(timezone.utc)),
                "last_seen": agent.get("last_seen", datetime.now(timezone.utc)),
                "discovery_method": agent.get("discovery_method", "unknown"),
                "tags": agent.get("tags", []),
                "discovery_session": session_id,
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
            
            # Insert or update agent
            agents_collection.update_one(
                {"agent_id": agent_data["agent_id"]},
                {"$set": agent_data},
                upsert=True
            )
            
        logger.info(f"Stored {len(agents)} agents in database")
        
    except Exception as e:
        logger.error(f"Failed to store agents: {e}")

async def store_models_in_db(models: List[Dict[str, Any]], session_id: str):
    """Store discovered models in MongoDB"""
    try:
        models_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_models)
        
        for model in models:
            # Create unique name using server_ip + port + path + name to avoid duplicate key constraints
            original_name = model.get("name", "Unknown Model")
            server_ip = model.get("server_ip", "localhost")
            port = model.get("port", 0)
            path = model.get("path", "")
            
            # Create unique name by combining server_ip + port + path + name
            import hashlib
            key_components = [str(server_ip), str(port), path, original_name]
            key_string = "_".join(key_components)
            key_hash = hashlib.md5(key_string.encode()).hexdigest()[:8]
            unique_name = f"{original_name}_{key_hash}"
            
            # Ensure model has required fields with proper defaults
            model_data = {
                "model_id": model.get("model_id", str(uuid.uuid4())),
                "name": unique_name,
                "type": model.get("type", "unknown"),
                "provider": model.get("provider", "unknown"),
                "status": model.get("status", "active"),
                "description": model.get("description", ""),
                "endpoint": model.get("endpoint", ""),
                "path": path,  # Add path information
                "server_ip": server_ip,  # Add server_ip with default
                "port": port,  # Add port with default
                "metadata": model.get("metadata", {}),
                "discovered_at": model.get("discovered_at", datetime.now(timezone.utc)),
                "last_seen": model.get("last_seen", datetime.now(timezone.utc)),
                "discovery_method": model.get("discovery_method", "unknown"),
                "tags": model.get("tags", []),
                "discovery_session": session_id,
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
            
            # Insert or update model - use name+server_ip+port as the unique key
            try:
                result = models_collection.update_one(
                    {
                        "name": model_data["name"],
                        "server_ip": model_data["server_ip"],
                        "port": model_data["port"]
                    },
                    {"$set": model_data},
                    upsert=True
                )
            except Exception as e:
                # If update fails due to unique constraint, try to find and update by model_id
                logger.warning(f"Update failed for {model_data['name']}, trying by model_id: {e}")
                result = models_collection.update_one(
                    {"model_id": model_data["model_id"]},
                    {"$set": model_data},
                    upsert=True
                )
            
        logger.info(f"Stored {len(models)} models in database")
        
    except Exception as e:
        logger.error(f"Failed to store models: {e}")
