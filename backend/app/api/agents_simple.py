from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from ..core.mongodb import get_agents_collection

router = APIRouter()

@router.get("/")
async def get_agents(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    status: Optional[str] = Query(None, description="Filter by status"),
    framework: Optional[str] = Query(None, description="Filter by framework"),
    provider: Optional[str] = Query(None, description="Filter by provider"),
    type: Optional[str] = Query(None, description="Filter by type"),
    sort_by: str = Query("last_seen", description="Sort by field"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)"),
    format: Optional[str] = Query(None, description="Response format: 'paginated' or 'simple'")
):
    """Get all agents with optional filtering and sorting"""
    try:
        collection = await get_agents_collection()
        
        # Build MongoDB query
        query = {}
        if status:
            query["status"] = status
        if framework:
            query["framework"] = framework
        if provider:
            query["metadata.provider"] = provider
        if type:
            query["type"] = type
        
        # Get total count for pagination
        total_count = await collection.count_documents(query)
        
        # Build sort order
        sort_direction = -1 if sort_order.lower() == "desc" else 1
        sort_criteria = [(sort_by, sort_direction)]
        
        # Apply pagination and sorting
        cursor = collection.find(query).sort(sort_criteria).skip(skip).limit(limit)
        agents = await cursor.to_list(length=limit)
        
        # Convert to dict format
        result = []
        for agent in agents:
            agent_dict = {
                "agent_id": str(agent.get("_id")),
                "name": agent.get("name", "Unknown"),
                "type": agent.get("type", "unknown"),
                "status": agent.get("status", "unknown"),
                "framework": agent.get("framework", "unknown"),
                "description": agent.get("description", ""),
                "endpoint": agent.get("endpoint", ""),
                "path": agent.get("path", ""),  # Add file path information
                "metadata": agent.get("metadata", {}),
                "matched_keywords": agent.get("matched_keywords", []),
                "categorization_reason": agent.get("categorization_reason", ""),
                "discovered_at": agent.get("discovered_at").isoformat() if agent.get("discovered_at") else None,
                "last_seen": agent.get("last_seen").isoformat() if agent.get("last_seen") else None,
                "discovery_method": agent.get("discovery_method", "unknown"),
                "tags": agent.get("tags", [])
            }
            result.append(agent_dict)
        
        # Return format based on request
        if format == "simple":
            # Return simple array format for backward compatibility
            return result
        elif format == "paginated":
            # Return paginated format with metadata
            total_pages = (total_count + limit - 1) // limit
            current_page = (skip // limit) + 1
            has_next = skip + limit < total_count
            has_prev = skip > 0
            
            return {
                "agents": result,
                "pagination": {
                    "total_count": total_count,
                    "total_pages": total_pages,
                    "current_page": current_page,
                    "page_size": limit,
                    "skip": skip,
                    "has_next": has_next,
                    "has_prev": has_prev
                }
            }
        else:
            # Default to simple format for backward compatibility
            return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving agents: {str(e)}")

@router.get("/{agent_id}", response_model=Dict[str, Any])
async def get_agent(agent_id: str):
    """Get a specific agent by ID"""
    try:
        from bson import ObjectId
        collection = await get_agents_collection()
        
        # Try to find by MongoDB _id first (since that's what we use in the list)
        try:
            agent = await collection.find_one({"_id": ObjectId(agent_id)})
        except Exception as e:
            print(f"ObjectId conversion failed for {agent_id}: {e}")
            # If ObjectId conversion fails, try by agent_id field
            agent = await collection.find_one({"agent_id": agent_id})
        
        if not agent:
            print(f"Agent not found for ID: {agent_id}")
            raise HTTPException(status_code=404, detail="Agent not found")
        
        return {
            "agent_id": str(agent.get("_id")),
            "name": agent.get("name", "Unknown"),
            "type": agent.get("type", "unknown"),
            "status": agent.get("status", "unknown"),
            "framework": agent.get("framework", "unknown"),
            "description": agent.get("description", ""),
            "endpoint": agent.get("endpoint", ""),
            "path": agent.get("path", ""),  # Add file path information
            "metadata": agent.get("metadata", {}),
            "matched_keywords": agent.get("matched_keywords", []),
            "categorization_reason": agent.get("categorization_reason", ""),
            "discovered_at": agent.get("discovered_at").isoformat() if agent.get("discovered_at") else None,
            "last_seen": agent.get("last_seen").isoformat() if agent.get("last_seen") else None,
            "discovery_method": agent.get("discovery_method", "unknown"),
            "tags": agent.get("tags", [])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving agent: {str(e)}")

@router.get("/stats/summary")
async def get_agent_stats():
    """Get agent statistics summary"""
    try:
        collection = await get_agents_collection()
        
        # Get basic counts
        total_agents = await collection.count_documents({})
        active_agents = await collection.count_documents({"status": "active"})
        inactive_agents = await collection.count_documents({"status": "inactive"})
        
        # Get recent activity (last 24 hours)
        from datetime import timedelta
        recent_cutoff = datetime.utcnow() - timedelta(hours=24)
        recent_agents = await collection.count_documents({
            "last_seen": {"$gte": recent_cutoff}
        })
        
        # Get counts by status
        status_counts = {}
        status_pipeline = [
            {"$group": {"_id": "$status", "count": {"$sum": 1}}}
        ]
        async for doc in collection.aggregate(status_pipeline):
            status_counts[doc["_id"]] = doc["count"]
        
        # Get counts by framework
        framework_counts = {}
        framework_pipeline = [
            {"$group": {"_id": "$framework", "count": {"$sum": 1}}}
        ]
        async for doc in collection.aggregate(framework_pipeline):
            framework_counts[doc["_id"]] = doc["count"]
        
        return {
            "total_agents": total_agents,
            "active_agents": active_agents,
            "inactive_agents": inactive_agents,
            "recent_agents": recent_agents,
            "status_breakdown": status_counts,
            "framework_breakdown": framework_counts,
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving agent stats: {str(e)}")

@router.get("/stats/activity")
async def get_agent_activity(hours: int = 24):
    """Get agent activity over time"""
    try:
        collection = await get_agents_collection()
        
        # Calculate time range
        from datetime import timedelta
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # Get real activity data from database
        activity_data = []
        for i in range(0, hours, max(1, hours//24)):  # Max 24 data points
            time_point = start_time + timedelta(hours=i)
            next_time_point = time_point + timedelta(hours=max(1, hours//24))
            
            # Count agents discovered in this time window
            agents_discovered = await collection.count_documents({
                "discovered_at": {
                    "$gte": time_point,
                    "$lt": next_time_point
                }
            })
            
            # Count agents active in this time window
            agents_active = await collection.count_documents({
                "last_seen": {
                    "$gte": time_point,
                    "$lt": next_time_point
                },
                "status": "active"
            })
            
            activity_data.append({
                "timestamp": time_point.isoformat(),
                "agents_discovered": agents_discovered,
                "agents_active": agents_active
            })
        
        return {
            "time_range": {
                "start": start_time.isoformat(),
                "end": end_time.isoformat(),
                "hours": hours
            },
            "activity": activity_data,
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving agent activity: {str(e)}")

@router.put("/{agent_id}/status")
async def update_agent_status(agent_id: str, status: str = Query(...)):
    """Update agent status"""
    try:
        collection = await get_agents_collection()
        
        result = await collection.update_one(
            {"agent_id": agent_id},
            {"$set": {"status": status, "updated_at": datetime.utcnow()}}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Agent not found")
        
        return {"message": "Agent status updated successfully", "agent_id": agent_id, "status": status}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating agent status: {str(e)}")

@router.post("/scan")
async def trigger_agent_scan():
    """Trigger a manual agent discovery scan"""
    try:
        # This would trigger the discovery scan
        # For now, return a success message
        return {
            "message": "Agent discovery scan triggered",
            "scan_id": str(uuid.uuid4()),
            "status": "started",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error triggering scan: {str(e)}")

@router.delete("/{agent_id}")
async def delete_agent(agent_id: str):
    """Delete an agent by ID"""
    try:
        collection = await get_agents_collection()
        result = await collection.delete_one({"agent_id": agent_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Agent not found")
        
        return {"message": f"Agent {agent_id} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting agent: {str(e)}")
