from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import uuid

from ..core.mongodb import get_agents_collection, get_sync_agents_collection
from ..models.agent import Agent
from ..scanners import HTTPScanner, ProcessScanner, PortScanner, EnvironmentScanner
from ..core.config import settings

router = APIRouter()

@router.get("/", response_model=List[Dict[str, Any]])
async def get_agents(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    status: Optional[str] = Query(None, description="Filter by status"),
    framework: Optional[str] = Query(None, description="Filter by framework"),
    provider: Optional[str] = Query(None, description="Filter by provider"),
    type: Optional[str] = Query(None, description="Filter by type"),
    sort_by: str = Query("last_seen", description="Sort by field"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)"),
    db: Session = Depends(get_db)
):
    """Get all agents with optional filtering and sorting"""
    query = db.query(Agent)
    
    # Apply filters
    if status:
        query = query.filter(Agent.status == status)
    if framework:
        query = query.filter(Agent.framework == framework)
    if provider:
        query = query.filter(Agent.metadata.contains({"provider": provider}))
    if type:
        query = query.filter(Agent.type == type)
    
    # Apply sorting
    if hasattr(Agent, sort_by):
        sort_column = getattr(Agent, sort_by)
        if sort_order.lower() == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(asc(sort_column))
    
    agents = query.offset(skip).limit(limit).all()
    return [agent.to_dict() for agent in agents]

@router.get("/{agent_id}", response_model=Dict[str, Any])
async def get_agent(agent_id: str, db: Session = Depends(get_db)):
    """Get a specific agent by ID"""
    try:
        agent_uuid = uuid.UUID(agent_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid agent ID format")
    
    agent = db.query(Agent).filter(Agent.id == agent_uuid).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    return agent.to_dict()

@router.get("/stats/summary")
async def get_agent_stats(db: Session = Depends(get_db)):
    """Get agent statistics summary"""
    total_agents = db.query(Agent).count()
    active_agents = db.query(Agent).filter(Agent.status == "active").count()
    inactive_agents = total_agents - active_agents
    
    # Get framework distribution
    framework_stats = db.query(
        Agent.framework, 
        func.count(Agent.id)
    ).group_by(Agent.framework).all()
    
    # Get type distribution
    type_stats = db.query(
        Agent.type,
        func.count(Agent.id)
    ).group_by(Agent.type).all()
    
    # Get status distribution
    status_stats = db.query(
        Agent.status,
        func.count(Agent.id)
    ).group_by(Agent.status).all()
    
    # Get recent activity (last 24 hours)
    recent_threshold = datetime.utcnow() - timedelta(hours=24)
    recent_agents = db.query(Agent).filter(
        Agent.last_seen >= recent_threshold
    ).count()
    
    return {
        "total_agents": total_agents,
        "active_agents": active_agents,
        "inactive_agents": inactive_agents,
        "recent_agents_24h": recent_agents,
        "framework_distribution": dict(framework_stats),
        "type_distribution": dict(type_stats),
        "status_distribution": dict(status_stats)
    }

@router.get("/stats/activity")
async def get_agent_activity(
    hours: int = Query(24, ge=1, le=168, description="Number of hours to look back"),
    db: Session = Depends(get_db)
):
    """Get agent activity over time"""
    threshold = datetime.utcnow() - timedelta(hours=hours)
    
    # Get hourly activity
    hourly_activity = db.query(
        func.date_trunc('hour', Agent.last_seen).label('hour'),
        func.count(Agent.id).label('count')
    ).filter(
        Agent.last_seen >= threshold
    ).group_by(
        func.date_trunc('hour', Agent.last_seen)
    ).order_by('hour').all()
    
    return {
        "period_hours": hours,
        "hourly_activity": [
            {"hour": hour.isoformat(), "count": count} 
            for hour, count in hourly_activity
        ]
    }

@router.post("/scan")
async def trigger_agent_scan(
    background_tasks: BackgroundTasks,
    scanner_types: Optional[List[str]] = Query(None, description="Specific scanners to run"),
    db: Session = Depends(get_db)
):
    """Trigger manual agent scan"""
    background_tasks.add_task(run_agent_scan, scanner_types, db)
    return {"message": "Agent scan triggered", "scanner_types": scanner_types}

@router.delete("/{agent_id}")
async def delete_agent(agent_id: str, db: Session = Depends(get_db)):
    """Delete an agent"""
    try:
        agent_uuid = uuid.UUID(agent_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid agent ID format")
    
    agent = db.query(Agent).filter(Agent.id == agent_uuid).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    db.delete(agent)
    db.commit()
    
    return {"message": "Agent deleted successfully"}

@router.put("/{agent_id}/status")
async def update_agent_status(
    agent_id: str,
    status: str = Query(..., description="New status"),
    db: Session = Depends(get_db)
):
    """Update agent status"""
    try:
        agent_uuid = uuid.UUID(agent_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid agent ID format")
    
    if status not in ["active", "inactive", "error"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    agent = db.query(Agent).filter(Agent.id == agent_uuid).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    agent.status = status
    agent.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Agent status updated successfully", "status": status}

async def run_agent_scan(scanner_types: Optional[List[str]], db: Session):
    """Run agent scan in background"""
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
                await save_agent_from_discovery(result, db)
                
        except Exception as e:
            print(f"Error in {scanner_name} scanner: {e}")

async def save_agent_from_discovery(discovery_data: Dict[str, Any], db: Session):
    """Save agent from discovery data"""
    try:
        # Try to find existing agent by name and type
        existing_agent = db.query(Agent).filter(
            Agent.name == discovery_data.get('name'),
            Agent.type == discovery_data.get('type')
        ).first()
        
        if existing_agent:
            # Update existing agent
            existing_agent.update_from_discovery(discovery_data)
        else:
            # Create new agent
            new_agent = Agent.create_from_discovery(discovery_data)
            db.add(new_agent)
        
        db.commit()
        
    except Exception as e:
        print(f"Error saving agent: {e}")
        db.rollback()
