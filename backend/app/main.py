from fastapi import FastAPI, BackgroundTasks, HTTPException, APIRouter, Query
from typing import List, Optional
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
# MongoDB is used instead of SQLAlchemy
from contextlib import asynccontextmanager
import asyncio
import logging
import structlog
import uuid
import time
from datetime import datetime, timezone, timedelta

from .core.config import settings
from .core.mongodb import mongodb_manager
from .core.celery_app import celery_app
from .scanners import HTTPScanner, ProcessScanner, PortScanner, EnvironmentScanner
from .scanners.path_scanner import PathScanner
from .api.agents_simple import router as agents_router
from .api.models_simple import router as models_router
from .api.config import router as config_router
from .api.workers import router as workers_router
from .api.simple_dashboard import router as simple_dashboard_router
from .api.monitoring_dashboard import router as monitoring_dashboard_router
from .config.init_config import initialize_configuration
from .tasks.discovery_tasks import run_discovery_scan, run_scheduled_discovery_scan
from .tasks.scanner_tasks import run_parallel_scanners
from .tasks.maintenance_tasks import cleanup_old_discovery_sessions, update_agent_status

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)

# Global scanner instances
scanners = []

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting AI Agent Discovery & Catalog system")
    
    # Initialize configuration system
    initialize_configuration()
    
    # Connect to MongoDB
    if await mongodb_manager.connect():
        logger.info("Connected to MongoDB Atlas")
        # Create only essential indexes to prevent hanging
        await mongodb_manager.create_indexes()
        logger.info("Essential MongoDB indexes created")
        
        # Create additional indexes in background (non-blocking)
        import asyncio
        asyncio.create_task(mongodb_manager.create_additional_indexes())
    else:
        logger.warning("Failed to connect to MongoDB - running in offline mode")
        # Don't raise error, just log warning and continue
    
    # Initialize scanners
    await initialize_scanners()
    
    # Start scanner tasks
    await start_scanner_tasks()
    
    logger.info("AI Agent Discovery system started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Agent Discovery system")
    await stop_scanner_tasks()
    await mongodb_manager.disconnect()
    logger.info("AI Agent Discovery system shut down")

# Create FastAPI app
app = FastAPI(
    title="AI Agent Discovery & Catalog",
    description="System for discovering and cataloging AI agents and models across servers",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware with explicit configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Add trusted host middleware for production
if settings.environment == "production":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "*.yourdomain.com"]
    )

# Include API routers
app.include_router(
    agents_router,
    prefix=f"{settings.api_prefix}/agents",
    tags=["agents"]
)

app.include_router(
    models_router,
    prefix=f"{settings.api_prefix}/models",
    tags=["models"]
)

app.include_router(
    config_router,
    prefix=f"{settings.api_prefix}/config",
    tags=["configuration"]
)

app.include_router(
    workers_router,
    prefix=f"{settings.api_prefix}/workers",
    tags=["workers"]
)

app.include_router(
    monitoring_dashboard_router,
    prefix=f"{settings.api_prefix}",
    tags=["monitoring"]
)

app.include_router(
    simple_dashboard_router,
    prefix=f"{settings.api_prefix}/monitoring",
    tags=["monitoring"]
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Agent Discovery & Catalog API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.utcnow().isoformat()
    }

# UI compatibility alias: expose discovery sessions at /api/v1/discovery-sessions
@app.get(f"{settings.api_prefix}/discovery-sessions")
async def get_discovery_sessions_ui_alias(
    limit: int = 50,
    status: Optional[str] = None,
    hours: Optional[int] = None
):
    try:
        from .core.mongodb import mongodb_manager
        from .core.config import settings as _settings
        from datetime import datetime, timezone, timedelta

        sessions_collection = mongodb_manager.get_collection(_settings.mongodb_collection_discovery_sessions)

        query: dict = {}
        if status:
            query["status"] = status
        if hours:
            cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
            query["$or"] = [
                {"created_at": {"$gte": cutoff_time}},
                {"started_at": {"$gte": cutoff_time}},
            ]

        sessions = list(await sessions_collection.find(query, sort=[("created_at", -1)]).to_list(length=limit))

        for s in sessions:
            if "_id" in s:
                s["_id"] = str(s["_id"]) 
        return {
            "sessions": sessions,
            "total": len(sessions),
            "filters": {"status": status, "hours": hours}
        }
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"Failed to get discovery sessions: {e}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check MongoDB connection
        db_healthy = await mongodb_manager.health_check()
        
        # Check scanner status
        scanner_status = {
            scanner.get_scanner_type(): "running" if scanner.is_running else "stopped"
            for scanner in scanners
        }
        
        if not db_healthy:
            raise HTTPException(status_code=503, detail="Database connection unhealthy")
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "scanners": scanner_status,
            "database": "connected",
            "mongodb": "healthy"
        }
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        raise HTTPException(status_code=503, detail="Service unhealthy")

# Add system endpoints under /api/v1 prefix
system_router = APIRouter()

@system_router.get("/health")
async def get_health():
    """Health check endpoint"""
    try:
        # Check MongoDB connection
        db_healthy = await mongodb_manager.health_check()
        
        # Check scanner status
        scanner_status = {
            scanner.get_scanner_type(): "running" if scanner.is_running else "stopped"
            for scanner in scanners
        }
        
        if not db_healthy:
            raise HTTPException(status_code=503, detail="Database connection unhealthy")
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "scanners": scanner_status,
            "database": "connected",
            "mongodb": "healthy"
        }
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        raise HTTPException(status_code=503, detail="Service unhealthy")

@system_router.get("/metrics")
async def get_metrics():
    """Get system metrics"""
    try:
        # Get MongoDB collections
        agents_collection = mongodb_manager.get_collection(settings.mongodb_collection_agents)
        models_collection = mongodb_manager.get_collection(settings.mongodb_collection_models)
        
        # Get basic counts
        agent_count = await agents_collection.count_documents({})
        model_count = await models_collection.count_documents({})
        active_agents = await agents_collection.count_documents({"status": "active"})
        
        return {
            "agents": {
                "total": agent_count,
                "active": active_agents,
                "inactive": agent_count - active_agents
            },
            "models": {
                "total": model_count
            },
            "scanners": {
                "total": len(scanners),
                "running": len([s for s in scanners if s.is_running])
            },
            "database": {
                "type": "mongodb",
                "status": "connected"
            }
        }
    except Exception as e:
        logger.error("Failed to get metrics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get metrics")

# Include system router
app.include_router(
    system_router,
    prefix=f"{settings.api_prefix}",
    tags=["system"]
)

# Keep the original endpoints for backward compatibility
@app.get("/health")
async def get_health_legacy():
    """Health check endpoint (legacy)"""
    return await get_health()

@app.get("/metrics")
async def get_metrics_legacy():
    """Get system metrics (legacy)"""
    return await get_metrics()

# Add scan endpoints under /api/v1 prefix
scan_router = APIRouter()

@scan_router.post("/trigger")
async def trigger_scan(
    scanner_types: Optional[List[str]] = Query(None, description="List of scanner types to run"),
    use_celery: bool = Query(True, description="Use Celery for background processing"),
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
    """
    try:
        logger.info(f"=== SCAN TRIGGER STARTED ===")
        logger.info(f"Parameters - scanner_types: {scanner_types}, use_celery: {use_celery}, timeout: {timeout}, create_session: {create_session}")
        
        if use_celery:
            logger.info("Using Celery for background processing")
            # Use Celery for background processing
            task = run_discovery_scan.delay(scanner_types=scanner_types)
            
            # Update monitoring with Celery scan details (simplified approach)
            try:
                from .simple_monitoring import update_monitoring_with_scan_details_sync
                
                # Generate session ID for monitoring
                session_id = str(uuid.uuid4())
                
                logger.info(f"Updating Celery monitoring for session {session_id}")
                update_monitoring_with_scan_details_sync(
                    session_id=session_id,
                    total_tasks=1,  # Single Celery task
                    parallel_tasks=1,
                    queued_tasks=0
                )
                logger.info(f"Successfully updated Celery monitoring for session {session_id}")
            except Exception as e:
                logger.error(f"Failed to update Celery scan monitoring: {e}")
            
            return {
                "message": "Scan triggered with Celery",
                "scanner_types": scanner_types or "all",
                "task_id": task.id,
                "status": "queued",
                "execution_mode": "celery",
                "create_session": create_session
            }
        else:
            # Run direct scan inline (no Celery)
            logger.info("Using direct inline execution for scan (use_celery=false)")
            return await _execute_direct_scan(
                scanner_types=scanner_types,
                timeout=timeout,
                create_session=create_session
            )
    except Exception as e:
        logger.error("Failed to trigger scan", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to trigger scan")

async def _execute_parallel_scan(
    scanner_types: Optional[List[str]] = None, 
    timeout: int = 30,
    create_session: bool = True
):
    """Execute parallel scan with Celery workers (max parallel + queue)"""
    try:
        global scanners
        if scanner_types:
            # Map common scanner type names to actual scanner types
            scanner_type_mapping = {
                "path": "path_scanner",
                "http": "http_log", 
                "process": "process",
                "port": "port",
                "environment": "environment"
            }
            
            # Convert requested types to actual scanner types
            actual_types = []
            for st in scanner_types:
                if st in scanner_type_mapping:
                    actual_types.append(scanner_type_mapping[st])
                else:
                    actual_types.append(st)
            
            scanners_to_run = [s for s in scanners if s.get_scanner_type() in actual_types]
            logger.info(f"Filtering scanners by type: {scanner_types} -> {actual_types}, found {len(scanners_to_run)} scanners")
        else:
            scanners_to_run = scanners
            logger.info(f"Using all {len(scanners)} scanners")
        
        # Generate a session ID for this scan
        session_id = str(uuid.uuid4())
        
        # Create individual tasks for PathScanner paths
        path_scanner_tasks = []
        other_scanners = []
        
        for scanner in scanners_to_run:
            if scanner.get_scanner_type() == 'path_scanner':
                # Break PathScanner into individual tasks
                from app.scanners.path_scanner_task import PathScannerTask
                from app.config.config_manager import config_manager
                
                # Get path patterns from config
                scanner_config = config_manager.get_scanner_config('service_paths')
                service_paths = scanner_config.get('service_paths', [])
                python_environments = scanner_config.get('service_discovery_paths', {}).get('python_environments', [])
                application_dirs = scanner_config.get('service_discovery_paths', {}).get('application_dirs', [])
                
                # Create tasks for service paths
                for path in service_paths:
                    task = PathScannerTask(scanner_config, path, "service_path")
                    path_scanner_tasks.append(task)
                
                # Create tasks for Python environments
                for path in python_environments:
                    task = PathScannerTask(scanner_config, path, "python_env")
                    path_scanner_tasks.append(task)
                
                # Create tasks for application directories
                for path in application_dirs:
                    task = PathScannerTask(scanner_config, path, "application_dir")
                    path_scanner_tasks.append(task)
                
                logger.info(f"Created {len(path_scanner_tasks)} PathScanner tasks")
            else:
                other_scanners.append(scanner)
        
        # Combine all scanners
        all_scanners = other_scanners + path_scanner_tasks
        
        # Maximum number of parallel tasks
        MAX_PARALLEL_TASKS = 5
        
        # Create Celery tasks for all scanners
        celery_tasks = []
        for scanner in all_scanners:
            # Check if this is a PathScannerTask (not a Celery task)
            if hasattr(scanner, 'path_pattern'):
                # This is a PathScannerTask - we'll run it directly in the parallel scan
                celery_tasks.append({
                    'task': None,  # No Celery task
                    'scanner_type': scanner.get_scanner_type(),
                    'scanner': scanner,
                    'is_direct_task': True
                })
            else:
                # This is a regular scanner - create a Celery task
                from .tasks.single_scanner_task import run_single_scanner_task
                task = run_single_scanner_task.delay(
                    scanner_type=scanner.get_scanner_type(),
                    scanner_config={},
                    timeout=timeout,
                    session_id=session_id
                )
                celery_tasks.append({
                    'task': task,
                    'scanner_type': scanner.get_scanner_type(),
                    'scanner': scanner,
                    'is_direct_task': False
                })
        
        # Run first batch in parallel (up to MAX_PARALLEL_TASKS)
        parallel_tasks = celery_tasks[:MAX_PARALLEL_TASKS]
        queued_tasks = celery_tasks[MAX_PARALLEL_TASKS:]
        
        logger.info(f"Running {len(parallel_tasks)} tasks in parallel, {len(queued_tasks)} tasks queued")
        
        # Update monitoring collections with task details (simplified approach)
        try:
            from .simple_monitoring import update_monitoring_with_scan_details_sync
            logger.info(f"Updating monitoring for session {session_id} with {len(celery_tasks)} tasks")
            update_monitoring_with_scan_details_sync(
                session_id=session_id,
                total_tasks=len(celery_tasks),
                parallel_tasks=len(parallel_tasks),
                queued_tasks=len(queued_tasks)
            )
            logger.info(f"Successfully updated monitoring for session {session_id}")
        except Exception as e:
            logger.error(f"Failed to update monitoring: {e}")
        
        # Wait for parallel tasks to complete
        logger.info(f"Starting execution of {len(parallel_tasks)} parallel tasks with timeout {timeout}s")
        parallel_results = []
        for i, task_info in enumerate(parallel_tasks):
            scanner_type = task_info['scanner_type']
            task = task_info['task']
            is_direct_task = task_info.get('is_direct_task', False)
            scanner = task_info.get('scanner')
            
            logger.info(f"Executing parallel task {i+1}/{len(parallel_tasks)}: {scanner_type}")
            
            try:
                start_time = time.time()
                
                if is_direct_task and scanner:
                    # This is a PathScannerTask - run it directly
                    logger.info(f"Running direct PathScannerTask: {scanner_type}")
                    result = await scanner.scan()
                else:
                    # This is a Celery task
                    logger.info(f"Running Celery task: {scanner_type} (Task ID: {task.id})")
                    result = task.get(timeout=timeout)
                
                execution_time = time.time() - start_time
                
                logger.info(f"✓ Task {scanner_type} completed in {execution_time:.2f}s, found {len(result)} items")
                parallel_results.append({
                    'scanner_type': scanner_type,
                    'result': result,
                    'status': 'completed',
                    'execution_time': execution_time
                })
            except Exception as e:
                execution_time = time.time() - start_time if 'start_time' in locals() else 0
                logger.error(f"✗ Task {scanner_type} failed after {execution_time:.2f}s: {e}")
                parallel_results.append({
                    'scanner_type': scanner_type,
                    'result': [],
                    'status': 'failed',
                    'error': str(e),
                    'execution_time': execution_time
                })
        
        # Queue remaining tasks
        queued_task_ids = [task_info['task'].id for task_info in queued_tasks if task_info['task'] is not None]
        
        # Process results from parallel tasks
        agents = []
        models = []
        completed_tasks = 0
        failed_tasks = 0

        for result in parallel_results:
            if result['status'] == 'completed':
                completed_tasks += 1
                scan_results = result['result'].get('results', [])
                # Use the same AI-specific categorization logic
                for item in scan_results:
                    item_type = item.get('type', '').lower()
                    item_name = item.get('name', '').lower()
                    item_framework = item.get('framework', '').lower()
                    
                    # Check if it's a model first
                    is_model = (
                        item_type in ['model', 'ai_model', 'llm_model', 'embedding_model', 'ml_model'] or
                        any(indicator in item_type for indicator in ['huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx', 'safetensors']) or
                        any(indicator in item_name for indicator in ['model', 'llm', 'gpt', 'bert', 'claude', 'gemini', 'llama']) or
                        any(indicator in item_framework for indicator in ['huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx'])
                    )
                    
                    if is_model:
                        models.append(item)
                    else:
                        # Exclude infrastructure components
                        infrastructure_components = [
                            'celery', 'redis', 'mongodb', 'postgresql', 'mysql', 'neo4j',
                            'nginx', 'apache', 'nodejs', 'express', 'react', 'vue', 'angular',
                            'docker', 'kubernetes', 'k8s', 'helm', 'terraform', 'ansible',
                            'rabbitmq', 'kafka', 'elasticsearch', 'kibana', 'logstash',
                            'prometheus', 'grafana', 'influxdb', 'zookeeper', 'consul',
                            'vault', 'nomad', 'airflow', 'prefect', 'dask', 'ray'
                        ]
                        
                        # Check if it's an infrastructure component (exclude these)
                        is_infrastructure = any(
                            infra in item_name.lower() or 
                            infra in item_framework.lower() or 
                            infra in item_type.lower()
                            for infra in infrastructure_components
                        )
                        
                        if is_infrastructure:
                            continue  # Skip infrastructure components
                        
                        # Check if it's an AI/ML specific agent
                        is_ai_agent = (
                            item_type in agent_types or
                            any(fw in item_framework.lower() for fw in ai_ml_frameworks) or
                            any(fw in item_name.lower() for fw in ai_ml_frameworks) or
                            (item_type == 'python_package' and any(fw in item_name.lower() for fw in ai_ml_frameworks))
                        )
                        
                        if is_ai_agent:
                            agents.append(item)
            else:
                failed_tasks += 1
        
        # Store results in database
        if agents:
            try:
                from .tasks.discovery_tasks import store_agents_in_db_sync
                store_agents_in_db_sync(agents, session_id)
                logger.info(f"Stored {len(agents)} agents in database")
            except Exception as e:
                logger.error(f"Failed to store agents: {e}")

        if models:
            try:
                from .tasks.discovery_tasks import store_models_in_db_sync
                store_models_in_db_sync(models, session_id)
                logger.info(f"Stored {len(models)} models in database")
            except Exception as e:
                logger.error(f"Failed to store models: {e}")

        # Update monitoring with task completion stats (simplified approach)
        try:
            from .simple_monitoring import update_monitoring_with_completion_sync
            logger.info(f"Updating completion monitoring for session {session_id}")
            update_monitoring_with_completion_sync(
                session_id=session_id,
                completed_tasks=completed_tasks,
                failed_tasks=failed_tasks,
                discoveries_found=len(agents) + len(models)
            )
            logger.info(f"Successfully updated completion monitoring for session {session_id}")
        except Exception as e:
            logger.error(f"Failed to update completion monitoring: {e}")
        
        # Create discovery session
        if create_session:
            try:
                discovery_session_data = {
                    'session_id': session_id,
                    'started_at': datetime.now(timezone.utc),
                    'completed_at': datetime.now(timezone.utc),
                    'status': 'completed',
                    'config': {
                        'scanner_types': scanner_types or "all",
                        'total_scanners': len(all_scanners),
                        'completed_scanners': len(parallel_tasks),
                        'queued_scanners': len(queued_tasks)
                    },
                    'results': {
                        'total_discoveries': len(agents) + len(models),
                        'agents_found': len(agents),
                        'models_found': len(models),
                        'scanners_completed': len(parallel_tasks),
                        'scanners_queued': len(queued_tasks),
                        'total_scanners': len(all_scanners)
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
                        'type': 'parallel_scan',
                        'triggered_by': 'api_endpoint',
                        'trigger_data': {
                            'endpoint': '/scan/trigger',
                            'scanner_types': scanner_types,
                            'max_parallel_tasks': MAX_PARALLEL_TASKS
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
                
                discovery_sessions_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_discovery_sessions)
                discovery_sessions_collection.insert_one(discovery_session_data)
                logger.info(f"Created discovery session {session_id}")
            except Exception as e:
                logger.error(f"Failed to create discovery session: {e}")
        
        return {
            "message": "Parallel scan completed successfully",
            "scanner_types": scanner_types or "all",
            "total_results": len(agents) + len(models),
            "agents_found": len(agents),
            "models_found": len(models),
            "session_id": session_id,
            "discovery_session_id": session_id,
            "status": "completed",
            "execution_mode": "direct",
            "parallel_tasks_completed": len(parallel_tasks),
            "queued_tasks": len(queued_tasks),
            "queued_task_ids": queued_task_ids,
            "timeout_seconds": timeout
        }
        
    except Exception as e:
        logger.error(f"Parallel scan failed: {e}")
        raise HTTPException(status_code=500, detail=f"Parallel scan failed: {str(e)}")

async def _execute_direct_scan(
    scanner_types: Optional[List[str]] = None, 
    timeout: int = 30,
    create_session: bool = True
):
    """Execute direct scan without Celery"""
    try:
        global scanners
        if scanner_types:
            # Map common scanner type names to actual scanner types
            scanner_type_mapping = {
                "path": "path_scanner",
                "http": "http_log", 
                "process": "process",
                "port": "port",
                "environment": "environment"
            }
            
            # Convert requested types to actual scanner types
            actual_types = []
            for st in scanner_types:
                if st in scanner_type_mapping:
                    actual_types.append(scanner_type_mapping[st])
                else:
                    actual_types.append(st)
            
            scanners_to_run = [s for s in scanners if s.get_scanner_type() in actual_types]
            logger.info(f"Filtering scanners by type: {scanner_types} -> {actual_types}, found {len(scanners_to_run)} scanners")
        else:
            scanners_to_run = scanners
            logger.info(f"Using all {len(scanners)} scanners")
        
        # Generate a session ID for this scan
        session_id = str(uuid.uuid4())
        
        # Categorize results into agents and models
        agents = []
        models = []
        
        # Get AI stack configuration from system_config
        from .config.config_manager import config_manager
        try:
            scanner_config = config_manager.get_scanner_config('service_paths')
            ai_stack_config = scanner_config.get('ai_stack', {})
        except:
            ai_stack_config = {}
        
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
        ai_ml_frameworks = ai_stack_config.get('ai_ml_frameworks', [
            'tensorflow', 'pytorch', 'torch', 'keras', 'scikit-learn', 'sklearn',
            'huggingface', 'transformers', 'openai', 'anthropic', 'cohere', 'langchain',
            'streamlit', 'gradio', 'mlflow', 'wandb', 'onnx', 'safetensors',
            'jupyter', 'ipython', 'notebook', 'chroma', 'pinecone', 'weaviate'
        ])
        
        model_indicators = ai_stack_config.get('ai_model_indicators', [
            'huggingface', 'transformers', 'tensorflow', 'pytorch', 'onnx',
            'safetensors', 'model', 'inference', 'embedding', 'llm', 'gpt',
            'bert', 'roberta', 'distilbert', 't5', 'whisper', 'stable-diffusion',
            'dall-e', 'claude', 'gemini', 'llama', 'falcon', 'mistral', 'vicuna',
            'alpaca', 'orca', 'codellama', 'phi', 'qwen', 'baichuan', 'chatglm',
            'bloom', 'opt', 'gpt-neo', 'gpt-j', 'gpt-neox', 'pythia', 'ul2',
            'flan-t5', 't0', 'unifiedqa', 'bigscience', 'eleutherai', 'stabilityai',
            'together', 'replicate', 'cohere', 'anthropic', 'openai', 'google',
            'microsoft', 'meta', 'huggingface', 'ai21', 'aleph-alpha', 'nomic',
            'mosaic', 'databricks', 'snowflake', 'snowflake-ai', 'snowflake-ml',
            'model_file', 'checkpoint', 'weights', 'state_dict', 'pytorch_model',
            'tf_model', 'saved_model', 'tflite', 'coreml', 'tensorrt', 'openvino'
        ])
        
        # Create individual tasks for PathScanner paths
        path_scanner_tasks = []
        other_scanners = []
        
        for scanner in scanners_to_run:
            if scanner.get_scanner_type() == 'path_scanner':
                # Break PathScanner into individual tasks
                from app.scanners.path_scanner_task import PathScannerTask
                from app.config.config_manager import config_manager
                
                # Get path patterns from config
                scanner_config = config_manager.get_scanner_config('service_paths')
                service_paths = scanner_config.get('service_paths', [])
                python_environments = scanner_config.get('service_discovery_paths', {}).get('python_environments', [])
                application_dirs = scanner_config.get('service_discovery_paths', {}).get('application_dirs', [])
                
                # Create tasks for service paths
                for path in service_paths:
                    task = PathScannerTask(scanner_config, path, "service_path")
                    path_scanner_tasks.append(task)
                
                # Create tasks for Python environments
                for path in python_environments:
                    task = PathScannerTask(scanner_config, path, "python_env")
                    path_scanner_tasks.append(task)
                
                # Create tasks for application directories
                for path in application_dirs:
                    task = PathScannerTask(scanner_config, path, "application_dir")
                    path_scanner_tasks.append(task)
                
                logger.info(f"Created {len(path_scanner_tasks)} PathScanner tasks")
            else:
                other_scanners.append(scanner)
        
        # Combine all scanners
        all_scanners = other_scanners + path_scanner_tasks
        
        # Run scanners in parallel using asyncio.gather with timeout
        async def run_single_scanner(scanner):
            """Run a single scanner with timeout and error handling"""
            try:
                logger.info(f"Starting scan for {scanner.get_scanner_type()}")
                
                # Set timeout for each scanner (increased for path scanner tasks)
                scanner_timeout = 120 if 'path_scanner' in scanner.get_scanner_type() else timeout
                scan_results = await asyncio.wait_for(
                    scanner.scan(), 
                    timeout=scanner_timeout
                )
                
                logger.info(f"Completed scan for {scanner.get_scanner_type()}, found {len(scan_results)} results")
                return {
                    'scanner_type': scanner.get_scanner_type(),
                    'results': scan_results,
                    'error': None
                }
            except asyncio.TimeoutError:
                logger.warning(f"Scanner {scanner.get_scanner_type()} timed out after {scanner_timeout} seconds")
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
        
        # Run all scanners in parallel with overall timeout
        logger.info(f"Running {len(all_scanners)} scanners in parallel")
        try:
            scanner_results = await asyncio.wait_for(
                asyncio.gather(
                    *[run_single_scanner(scanner) for scanner in all_scanners],
                    return_exceptions=True
                ),
                timeout=timeout
            )
        except asyncio.TimeoutError:
            logger.warning(f"Overall scan timed out after {timeout} seconds")
            scanner_results = []
        
        # Process results from all scanners with error handling
        for scanner_result in scanner_results:
            if isinstance(scanner_result, Exception):
                logger.error(f"Scanner failed with exception: {scanner_result}")
                continue
                
            try:
                scan_results = scanner_result.get('results', [])
                scanner_type = scanner_result.get('scanner_type', 'unknown')
            except Exception as e:
                logger.error(f"Error processing scanner result: {e}")
                continue
            
            # Categorize results using improved logic with error handling
            for result in scan_results:
                try:
                    result_type = result.get('type', 'unknown').lower()
                    result_name = result.get('name', '').lower()
                    result_framework = result.get('framework', '').lower()
                except Exception as e:
                    logger.error(f"Error processing result: {e}")
                    continue
                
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
                    model_keywords = ['model', 'llm', 'gpt', 'bert', 'transformer', 'embedding', 'inference', 'checkpoint', 'weights', 'claude', 'gemini', 'llama', 'falcon', 'mistral']
                    description = result.get('description', '').lower()
                    if any(keyword in result_name.lower() or keyword in description for keyword in model_keywords):
                        is_model = True
                    
                    # Check metadata for model indicators
                    metadata = result.get('metadata', {})
                    if metadata:
                        # Check for model-related metadata
                        model_metadata_keys = ['model_name', 'model_type', 'model_version', 'model_size', 'model_parameters']
                        if any(key in metadata for key in model_metadata_keys):
                            is_model = True
                        
                        # Check for Hugging Face model indicators
                        if 'huggingface' in str(metadata).lower() or 'transformers' in str(metadata).lower():
                            is_model = True
                        
                        # Check for model file paths
                        file_path = metadata.get('file_path', '')
                        if any(ext in file_path.lower() for ext in model_file_types):
                            is_model = True
                
                if is_model:
                    models.append(result)
                    logger.info(f"Categorized as MODEL: {result.get('name', 'Unknown')} (type: {result_type}, framework: {result_framework})")
                else:
                    # Check if it's an AI/ML specific agent
                    is_agent = False
                    
                    # Check for explicit AI agent types
                    if result_type in agent_types:
                        is_agent = True
                    
                    # Skip if it's a general infrastructure component
                    is_infrastructure = any(
                        infra in result_name.lower() or 
                        infra in result_framework.lower() or 
                        infra in result_type.lower()
                        for infra in infrastructure_components
                    )
                    
                    if is_infrastructure:
                        logger.info(f"Skipped infrastructure component: {result.get('name', 'Unknown')} (type: {result_type}, framework: {result_framework})")
                        continue
                    
                    # Check if framework is AI/ML specific
                    if any(fw in result_framework.lower() for fw in ai_ml_frameworks):
                        is_agent = True
                    
                    # Check for AI/ML specific service types
                    ai_service_types = ai_stack_config.get('ai_service_types', [
                        'ml_service', 'ai_service', 'model_service', 'ai_model_service', 
                        'ai_framework_service', 'ai_config_service', 'llm_service',
                        'embedding_service', 'vector_service', 'ai_pipeline', 'ai_workflow'
                    ])
                    if any(st in result_type.lower() for st in ai_service_types):
                        is_agent = True
                    
                    # Check for Python packages with AI/ML specific names
                    if result_type == 'python_package' or result.get('discovery_method') == 'python_environment_scan':
                        # Only include if it's clearly AI/ML related
                        if any(fw in result_name.lower() for fw in ai_ml_frameworks):
                            is_agent = True
                    
                    # Check metadata for AI/ML specific indicators
                    if not is_agent:
                        metadata = result.get('metadata', {})
                        detected_frameworks = metadata.get('detected_frameworks', [])
                        ai_indicators = metadata.get('ai_indicators', [])
                        
                        # Only include if it has clear AI/ML indicators
                        ai_ml_indicators = [
                            'tensorflow', 'pytorch', 'huggingface', 'transformers', 'openai',
                            'anthropic', 'cohere', 'langchain', 'streamlit', 'gradio',
                            'mlflow', 'wandb', 'onnx', 'safetensors', 'model', 'llm',
                            'gpt', 'bert', 'roberta', 'claude', 'gemini', 'llama'
                        ]
                        
                        all_indicators = detected_frameworks + ai_indicators
                        if any(any(ai_indicator in str(indicator).lower() for ai_indicator in ai_ml_indicators) 
                               for indicator in all_indicators):
                            is_agent = True
                    
                    if is_agent:
                        agents.append(result)
                        logger.info(f"Categorized as AI AGENT: {result.get('name', 'Unknown')} (type: {result_type}, framework: {result_framework})")
                    else:
                        # Skip non-AI components (don't categorize as agent)
                        logger.info(f"Skipped non-AI component: {result.get('name', 'Unknown')} (type: {result_type}, framework: {result_framework})")
            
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
                    'ai_frameworks': [a for a in agents if a.get('type') in ['ai_framework', 'ml_framework', 'nlp_framework']],
                    'ai_services': [a for a in agents if a.get('type') in ['ai_service', 'ml_service', 'ai_agent', 'model_serving']],
                    'ai_models': models,
                    'ai_apis': [a for a in agents if a.get('type') in ['ai_api_client', 'api_client']],
                    'ai_tools': [a for a in agents if a.get('type') in ['ai_tool', 'ai_component', 'ai_ui_framework']]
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
            
            # Store discovery session in MongoDB with error handling
            try:
                discovery_sessions_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_discovery_sessions)
                discovery_sessions_collection.insert_one(discovery_session_data)
                discovery_session_id = session_id
                logger.info(f"Created discovery session {session_id}")
            except Exception as e:
                logger.error(f"Failed to create discovery session: {e}")
                # Continue execution even if session creation fails
                discovery_session_id = session_id  # Still return the session_id for consistency
        
        # Store results in MongoDB with error handling
        if agents:
            try:
                from .tasks.discovery_tasks import store_agents_in_db_sync
                store_agents_in_db_sync(agents, session_id)
                logger.info(f"Stored {len(agents)} agents in MongoDB")
            except Exception as e:
                logger.error(f"Failed to store agents in MongoDB: {e}")
                # Continue execution even if storage fails
        
        if models:
            try:
                from .tasks.discovery_tasks import store_models_in_db_sync
                store_models_in_db_sync(models, session_id)
                logger.info(f"Stored {len(models)} models in MongoDB")
            except Exception as e:
                logger.error(f"Failed to store models in MongoDB: {e}")
                # Continue execution even if storage fails
        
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



# Include scan router
app.include_router(
    scan_router,
    prefix=f"{settings.api_prefix}/scan",
    tags=["scanning"]
)


@app.get("/tasks/{task_id}")
async def get_task_status(task_id: str):
    """Get status of a Celery task"""
    try:
        task = celery_app.AsyncResult(task_id)
        
        if task.state == 'PENDING':
            response = {
                'task_id': task_id,
                'state': task.state,
                'status': 'Task is waiting to be processed'
            }
        elif task.state == 'PROGRESS':
            response = {
                'task_id': task_id,
                'state': task.state,
                'status': 'Task is being processed',
                'progress': task.info.get('progress', 0),
                'current_status': task.info.get('status', ''),
                'details': task.info
            }
        elif task.state == 'SUCCESS':
            response = {
                'task_id': task_id,
                'state': task.state,
                'status': 'Task completed successfully',
                'result': task.result
            }
        elif task.state == 'FAILURE':
            response = {
                'task_id': task_id,
                'state': task.state,
                'status': 'Task failed',
                'error': str(task.info)
            }
        else:
            response = {
                'task_id': task_id,
                'state': task.state,
                'status': f'Task state: {task.state}',
                'result': task.result if task.result else None
            }
        
        return response
        
    except Exception as e:
        logger.error("Failed to get task status", task_id=task_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get task status")

# Add monitoring endpoints under /api/v1 prefix
from fastapi import APIRouter

monitoring_router = APIRouter()

# Discovery sessions endpoint moved to simple_dashboard.py

# Direct discovery-sessions endpoint removed - using simple_dashboard.py instead

@monitoring_router.get("/task-logs")
async def get_task_logs(
    limit: int = 100,
    filter: str = "all",
    search: str = None
):
    """Get task execution logs"""
    try:
        # Return empty array - no dummy data
        # In production, you would query from a logs collection or log files
        return []
    except Exception as e:
        logger.error("Failed to get task logs", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get task logs")

# Old dashboard function removed - using simple_dashboard.py instead

@monitoring_router.post("/collect-data")
async def trigger_monitoring_collection():
    """Trigger immediate monitoring data collection"""
    try:
        from .tasks.monitoring_tasks import collect_monitoring_data
        
        # Trigger the monitoring collection task
        result = collect_monitoring_data.delay()
        
        return {
            "message": "Monitoring data collection triggered",
            "task_id": result.id,
            "status": "started"
        }
        
    except Exception as e:
        logger.error("Failed to trigger monitoring collection", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to trigger monitoring collection")

@monitoring_router.get("/latest-data")
async def get_latest_monitoring_data():
    """Get the latest monitoring data from MongoDB"""
    try:
        monitoring_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_monitoring)
        
        # Get the most recent monitoring data
        latest_doc = monitoring_collection.find_one(
            {},
            sort=[('timestamp', -1)]
        )
        
        if not latest_doc:
            return {
                "status": "no_data",
                "message": "No monitoring data found"
            }
        
        # Convert ObjectId to string
        latest_doc['_id'] = str(latest_doc['_id'])
        
        return {
            "status": "success",
            "data": latest_doc
        }
        
    except Exception as e:
        logger.error("Failed to get latest monitoring data", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get latest monitoring data")

# Include monitoring router (commented out - using simple_dashboard instead)
# app.include_router(
#     monitoring_router,
#     prefix=f"{settings.api_prefix}/monitoring",
#     tags=["monitoring"]
# )

# Aliases to match frontend expectations
@app.get(f"{settings.api_prefix}/celery/workers")
async def get_celery_workers_alias():
    return await get_celery_workers()

# Discovery sessions endpoint moved to simple_dashboard.py

@app.get(f"{settings.api_prefix}/task-logs")
async def get_task_logs_alias(
    limit: int = 100,
    filter: str = "all",
    search: str = None
):
    return await get_task_logs(limit=limit, filter=filter, search=search)

@app.get(f"{settings.api_prefix}/scan-execution-logs/{{session_id}}")
async def get_scan_execution_logs(session_id: str):
    """Get detailed scan execution logs for a session"""
    try:
        from .services.scan_execution_service import scan_execution_service
        
        # Get execution logs for the session
        execution_logs = await scan_execution_service.get_execution_logs_by_session(session_id)
        
        # Get session summary
        session_summary = await scan_execution_service.get_session_summary(session_id)
        
        return {
            "session_id": session_id,
            "execution_logs": execution_logs,
            "summary": session_summary,
            "total_logs": len(execution_logs)
        }
        
    except Exception as e:
        logger.error("Failed to get scan execution logs", session_id=session_id, error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to get scan execution logs: {str(e)}")

@app.get(f"{settings.api_prefix}/scan-execution-summary/{{session_id}}")
async def get_scan_execution_summary(session_id: str):
    """Get execution summary for a session"""
    try:
        from .services.scan_execution_service import scan_execution_service
        
        summary = await scan_execution_service.get_session_summary(session_id)
        
        return summary
        
    except Exception as e:
        logger.error("Failed to get scan execution summary", session_id=session_id, error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to get scan execution summary: {str(e)}")

# Keep the original endpoints for backward compatibility
@app.get("/celery/workers")
async def get_celery_workers_legacy():
    """Get information about Celery workers (legacy endpoint)"""
    return await get_celery_workers()

# Legacy discovery-sessions endpoint removed - using simple_dashboard.py instead

@app.get("/task-logs")
async def get_task_logs_legacy(
    limit: int = 100,
    filter: str = "all",
    search: str = None
):
    """Get task execution logs (legacy endpoint)"""
    return await get_task_logs(limit, filter, search)

async def initialize_scanners():
    """Initialize all scanner instances"""
    global scanners
    
    # Use auto-scan frequency if enabled, otherwise use manual scan interval
    scan_interval = settings.auto_scan_frequency_seconds if settings.auto_scan_enabled else settings.scan_interval
    
    scanner_config = {
        'scan_interval': scan_interval,
        'log_paths': settings.log_paths,
        'target_hosts': settings.target_hosts,
        'timeout': settings.scanner_timeout,
        'auto_scan_enabled': settings.auto_scan_enabled
    }
    
    scanners = [
        HTTPScanner(scanner_config),
        ProcessScanner(scanner_config),
        PortScanner(scanner_config),
        EnvironmentScanner(scanner_config),
        PathScanner(scanner_config)
    ]
    
    logger.info("Scanners initialized", 
                scanner_count=len(scanners),
                auto_scan_enabled=settings.auto_scan_enabled,
                scan_interval=scan_interval)

async def start_scanner_tasks():
    """Start all scanner tasks"""
    global scanners
    
    if settings.auto_scan_enabled:
        for scanner in scanners:
            task = asyncio.create_task(scanner.run_continuous())
            logger.info(f"Started {scanner.get_scanner_type()} scanner with auto-scan enabled")
    
        logger.info("All scanner tasks started with auto-scan enabled", 
                   frequency=settings.auto_scan_frequency)
    else:
        logger.info("Auto-scan is disabled - scanners will only run on manual trigger")

async def stop_scanner_tasks():
    """Stop all scanner tasks"""
    global scanners
    
    for scanner in scanners:
        scanner.stop()
        logger.info(f"Stopped {scanner.get_scanner_type()} scanner")
    
    logger.info("All scanner tasks stopped")

async def run_manual_scan(scanner_types: list[str] = None):
    """Run manual scan with specified scanners"""
    global scanners
    
    if scanner_types:
        # Map common scanner type names to actual scanner types
        scanner_type_mapping = {
            "path": "path_scanner",
            "http": "http_log", 
            "process": "process",
            "port": "port",
            "environment": "environment"
        }
        
        # Convert requested types to actual scanner types
        actual_types = []
        for st in scanner_types:
            if st in scanner_type_mapping:
                actual_types.append(scanner_type_mapping[st])
            else:
                actual_types.append(st)
        
        scanners_to_run = [s for s in scanners if s.get_scanner_type() in actual_types]
    else:
        scanners_to_run = scanners
    
    logger.info("Running manual scan", scanner_count=len(scanners_to_run))
    
    for scanner in scanners_to_run:
        try:
            results = await scanner.scan()
            logger.info(
                f"Manual scan completed for {scanner.get_scanner_type()}",
                results_count=len(results)
            )
        except Exception as e:
            logger.error(
                f"Manual scan failed for {scanner.get_scanner_type()}",
                error=str(e)
            )

@app.post(f"{settings.api_prefix}/scan/health-check")
async def trigger_health_check_scan(
    target_hosts: List[str] = None,
    background_tasks: BackgroundTasks = None
):
    """Trigger health check scan to discover AI services via standard endpoints"""
    try:
        from ..tasks.scanner_tasks import run_health_check_scanner
        
        # Start health check scan task
        task = run_health_check_scanner.delay(target_hosts)
        
        return {
            "message": "Health check scan started",
            "task_id": task.id,
            "target_hosts": target_hosts or ["localhost"],
            "status": "started"
        }
    except Exception as e:
        logger.error("Failed to start health check scan", error=str(e))
        raise HTTPException(status_code=500, detail=f"Failed to start health check scan: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        log_level="info" if settings.environment == "production" else "debug"
    )
