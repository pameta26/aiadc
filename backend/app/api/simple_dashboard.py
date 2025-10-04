"""
Simple monitoring dashboard API without ObjectId issues
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime, timezone, timedelta
from typing import Optional
import structlog
from ..core.mongodb import mongodb_manager
from ..core.config import settings

logger = structlog.get_logger(__name__)
router = APIRouter()

@router.get("/discovery-sessions")
async def get_discovery_sessions(
    limit: int = 100,  # Increased default limit to 100
    status: Optional[str] = None,
    hours: Optional[int] = None
):
    """Get discovery sessions with optional filtering"""
    try:
        sessions_collection = mongodb_manager.get_collection(settings.mongodb_collection_discovery_sessions)
        
        # Build query
        query = {}
        if status:
            query["status"] = status
        if hours:
            cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
            query["created_at"] = {"$gte": cutoff_time}
        
        # Get sessions
        sessions = list(await sessions_collection.find(
            query,
            sort=[("created_at", -1)]
        ).to_list(length=limit))
        
        # Convert ObjectId to string for JSON serialization
        for session in sessions:
            if '_id' in session:
                session['_id'] = str(session['_id'])
            # Convert any other ObjectId fields
            for key, value in session.items():
                if hasattr(value, '__class__') and value.__class__.__name__ == 'ObjectId':
                    session[key] = str(value)
        
        return {
            "sessions": sessions,
            "total": len(sessions),
            "filters": {
                "status": status,
                "hours": hours
            }
        }
        
    except Exception as e:
        logger.error("Failed to get discovery sessions", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get discovery sessions")
