from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
# MongoDB is used instead of SQLAlchemy
# MongoDB is used instead of SQLAlchemy
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import uuid

# MongoDB is used instead of SQLAlchemy
from ..models.model import Model
from ..scanners import HTTPScanner, ProcessScanner, PortScanner, EnvironmentScanner
from ..core.config import settings

router = APIRouter()

@router.get("/", response_model=List[Dict[str, Any]])
async def get_models(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    provider: Optional[str] = Query(None, description="Filter by provider"),
    type: Optional[str] = Query(None, description="Filter by type"),
    version: Optional[str] = Query(None, description="Filter by version"),
    sort_by: str = Query("last_seen", description="Sort by field"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)"),
    db: Session = Depends(get_db)
):
    """Get all models with optional filtering and sorting"""
    query = db.query(Model)
    
    # Apply filters
    if provider:
        query = query.filter(Model.provider == provider)
    if type:
        query = query.filter(Model.type == type)
    if version:
        query = query.filter(Model.version == version)
    
    # Apply sorting
    if hasattr(Model, sort_by):
        sort_column = getattr(Model, sort_by)
        if sort_order.lower() == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(asc(sort_column))
    
    models = query.offset(skip).limit(limit).all()
    return [model.to_dict() for model in models]

@router.get("/{model_id}", response_model=Dict[str, Any])
async def get_model(model_id: str, db: Session = Depends(get_db)):
    """Get a specific model by ID"""
    try:
        model_uuid = uuid.UUID(model_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid model ID format")
    
    model = db.query(Model).filter(Model.id == model_uuid).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    return model.to_dict()

@router.get("/stats/summary")
async def get_model_stats(db: Session = Depends(get_db)):
    """Get model statistics summary"""
    total_models = db.query(Model).count()
    
    # Get provider distribution
    provider_stats = db.query(
        Model.provider, 
        func.count(Model.id)
    ).group_by(Model.provider).all()
    
    # Get type distribution
    type_stats = db.query(
        Model.type,
        func.count(Model.id)
    ).group_by(Model.type).all()
    
    # Get version distribution
    version_stats = db.query(
        Model.version,
        func.count(Model.id)
    ).group_by(Model.version).all()
    
    # Get recent activity (last 24 hours)
    recent_threshold = datetime.utcnow() - timedelta(hours=24)
    recent_models = db.query(Model).filter(
        Model.last_seen >= recent_threshold
    ).count()
    
    # Get size statistics
    size_stats = db.query(
        func.avg(Model.size).label('avg_size'),
        func.min(Model.size).label('min_size'),
        func.max(Model.size).label('max_size'),
        func.sum(Model.size).label('total_size')
    ).first()
    
    return {
        "total_models": total_models,
        "recent_models_24h": recent_models,
        "provider_distribution": dict(provider_stats),
        "type_distribution": dict(type_stats),
        "version_distribution": dict(version_stats),
        "size_statistics": {
            "average_size_mb": round(size_stats.avg_size or 0, 2),
            "min_size_mb": size_stats.min_size or 0,
            "max_size_mb": size_stats.max_size or 0,
            "total_size_mb": round(size_stats.total_size or 0, 2)
        }
    }

@router.get("/stats/usage")
async def get_model_usage_stats(
    hours: int = Query(24, ge=1, le=168, description="Number of hours to look back"),
    db: Session = Depends(get_db)
):
    """Get model usage statistics"""
    threshold = datetime.utcnow() - timedelta(hours=hours)
    
    # Get models with usage stats
    models_with_usage = db.query(Model).filter(
        Model.usage_stats.isnot(None),
        Model.last_seen >= threshold
    ).all()
    
    usage_data = []
    for model in models_with_usage:
        usage_stats = model.usage_stats or {}
        usage_data.append({
            "model_id": str(model.id),
            "model_name": model.name,
            "provider": model.provider,
            "usage_stats": usage_stats
        })
    
    return {
        "period_hours": hours,
        "models_with_usage": len(usage_data),
        "usage_data": usage_data
    }

@router.get("/providers")
async def get_model_providers(db: Session = Depends(get_db)):
    """Get list of all model providers"""
    providers = db.query(Model.provider).distinct().all()
    return [provider[0] for provider in providers if provider[0]]

@router.get("/types")
async def get_model_types(db: Session = Depends(get_db)):
    """Get list of all model types"""
    types = db.query(Model.type).distinct().all()
    return [type[0] for type in types if type[0]]

@router.post("/scan")
async def trigger_model_scan(
    background_tasks: BackgroundTasks,
    scanner_types: Optional[List[str]] = Query(None, description="Specific scanners to run"),
    db: Session = Depends(get_db)
):
    """Trigger manual model scan"""
    background_tasks.add_task(run_model_scan, scanner_types, db)
    return {"message": "Model scan triggered", "scanner_types": scanner_types}

@router.delete("/{model_id}")
async def delete_model(model_id: str, db: Session = Depends(get_db)):
    """Delete a model"""
    try:
        model_uuid = uuid.UUID(model_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid model ID format")
    
    model = db.query(Model).filter(Model.id == model_uuid).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    db.delete(model)
    db.commit()
    
    return {"message": "Model deleted successfully"}

@router.put("/{model_id}/usage")
async def update_model_usage(
    model_id: str,
    usage_stats: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """Update model usage statistics"""
    try:
        model_uuid = uuid.UUID(model_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid model ID format")
    
    model = db.query(Model).filter(Model.id == model_uuid).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    # Update usage stats
    current_stats = model.usage_stats or {}
    current_stats.update(usage_stats)
    model.usage_stats = current_stats
    model.last_seen = datetime.utcnow()
    model.updated_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Model usage statistics updated successfully"}

async def run_model_scan(scanner_types: Optional[List[str]], db: Session):
    """Run model scan in background"""
    config = {
        'scan_interval': 300,
        'log_paths': settings.log_paths,
        'target_hosts': settings.target_hosts,
        'timeout': settings.scanner_timeout
    }
    
    # Initialize scanners
    scanners = {
        'http': HTTPScanner(config),
        'process': ProcessScanner(config),
        'port': PortScanner(config),
        'env': EnvironmentScanner(config)
    }
    
    # Filter scanners if specific types requested
    if scanner_types:
        scanners = {k: v for k, v in scanners.items() if k in scanner_types}
    
    for scanner_name, scanner in scanners.items():
        try:
            results = await scanner.scan()
            
            # Process results and save to database
            for result in results:
                await save_model_from_discovery(result, db)
                
        except Exception as e:
            print(f"Error in {scanner_name} scanner: {e}")

async def save_model_from_discovery(discovery_data: Dict[str, Any], db: Session):
    """Save model from discovery data"""
    try:
        # Extract model information from discovery data
        model_data = extract_model_info(discovery_data)
        if not model_data:
            return
        
        # Try to find existing model by name and provider
        existing_model = db.query(Model).filter(
            Model.name == model_data.get('name'),
            Model.provider == model_data.get('provider')
        ).first()
        
        if existing_model:
            # Update existing model
            existing_model.update_from_discovery(model_data)
        else:
            # Create new model
            new_model = Model.create_from_discovery(model_data)
            db.add(new_model)
        
        db.commit()
        
    except Exception as e:
        print(f"Error saving model: {e}")
        db.rollback()

def extract_model_info(discovery_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Extract model information from discovery data"""
    # This function would extract model-specific information
    # from the discovery data based on the scanner type
    
    scanner_type = discovery_data.get('scanner_type')
    
    if scanner_type == 'http_log':
        # Extract model info from HTTP logs
        return {
            'name': discovery_data.get('name', 'Unknown Model'),
            'provider': discovery_data.get('provider'),
            'type': 'api_model',
            'endpoints': discovery_data.get('endpoints', [])
        }
    
    elif scanner_type == 'process':
        # Extract model info from processes
        return {
            'name': discovery_data.get('name', 'Unknown Model'),
            'provider': discovery_data.get('provider'),
            'type': 'local_model',
            'endpoints': discovery_data.get('endpoints', [])
        }
    
    elif scanner_type == 'port':
        # Extract model info from port scans
        return {
            'name': discovery_data.get('name', 'Unknown Model'),
            'provider': discovery_data.get('provider'),
            'type': 'served_model',
            'endpoints': discovery_data.get('endpoints', [])
        }
    
    elif scanner_type == 'environment':
        # Extract model info from environment variables
        return {
            'name': discovery_data.get('name', 'Unknown Model'),
            'provider': discovery_data.get('provider'),
            'type': 'configured_model',
            'endpoints': discovery_data.get('endpoints', [])
        }
    
    return None
