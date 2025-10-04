from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import uuid

from ..core.mongodb import get_workers_collection, mongodb_manager
from ..core.config import settings

router = APIRouter()

@router.get("/", response_model=List[Dict[str, Any]])
async def get_workers(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    status: Optional[str] = Query(None, description="Filter by status"),
    sort_by: str = Query("last_seen", description="Sort by field"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)")
):
    """Get all workers with optional filtering and sorting"""
    try:
        collection = await get_workers_collection()
        
        # Build MongoDB query
        query = {}
        if status:
            query["status"] = status
        
        # Build sort order
        sort_direction = -1 if sort_order.lower() == "desc" else 1
        sort_criteria = [(sort_by, sort_direction)]
        
        # Apply pagination and sorting
        cursor = collection.find(query).sort(sort_criteria).skip(skip).limit(limit)
        workers = await cursor.to_list(length=limit)
        
        # Convert to dict format
        result = []
        for worker in workers:
            worker_dict = {
                "worker_id": str(worker.get("_id")),
                "name": worker.get("name", "Unknown Worker"),
                "hostname": worker.get("hostname", "unknown"),
                "status": worker.get("status", "unknown"),
                "active_tasks": worker.get("active_tasks", 0),
                "total_tasks": worker.get("total_tasks", 0),
                "completed_tasks": worker.get("completed_tasks", 0),
                "failed_tasks": worker.get("failed_tasks", 0),
                "cpu_percent": worker.get("cpu_percent", 0.0),
                "memory_mb": worker.get("memory_mb", 0.0),
                "last_seen": worker.get("last_seen").isoformat() if worker.get("last_seen") else None,
                "created_at": worker.get("created_at").isoformat() if worker.get("created_at") else None,
                "updated_at": worker.get("updated_at").isoformat() if worker.get("updated_at") else None,
                "metadata": worker.get("metadata", {})
            }
            result.append(worker_dict)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving workers: {str(e)}")

@router.get("/stats/summary")
async def get_worker_stats():
    """Get worker statistics summary"""
    try:
        collection = await get_workers_collection()
        
        # Get basic counts
        total_workers = await collection.count_documents({})
        active_workers = await collection.count_documents({"status": "online"})
        offline_workers = await collection.count_documents({"status": "offline"})
        
        # Get recent activity (last 5 minutes)
        from datetime import timedelta
        recent_cutoff = datetime.now(timezone.utc) - timedelta(minutes=5)
        recent_workers = await collection.count_documents({
            "last_seen": {"$gte": recent_cutoff}
        })
        
        # Get total task counts
        pipeline = [
            {"$group": {
                "_id": None,
                "total_active_tasks": {"$sum": "$active_tasks"},
                "total_completed_tasks": {"$sum": "$completed_tasks"},
                "total_failed_tasks": {"$sum": "$failed_tasks"},
                "avg_cpu_percent": {"$avg": "$cpu_percent"},
                "avg_memory_mb": {"$avg": "$memory_mb"}
            }}
        ]
        
        stats_result = await collection.aggregate(pipeline).to_list(length=None)
        task_stats = stats_result[0] if stats_result else {
            "total_active_tasks": 0,
            "total_completed_tasks": 0,
            "total_failed_tasks": 0,
            "avg_cpu_percent": 0.0,
            "avg_memory_mb": 0.0
        }
        
        return {
            "total_workers": total_workers,
            "active_workers": active_workers,
            "offline_workers": offline_workers,
            "recent_workers": recent_workers,
            "task_stats": task_stats,
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving worker stats: {str(e)}")

@router.get("/activity")
async def get_worker_activity(hours: int = 24):
    """Get worker activity over time"""
    try:
        collection = await get_workers_collection()
        
        # Calculate time range
        from datetime import timedelta
        end_time = datetime.now(timezone.utc)
        start_time = end_time - timedelta(hours=hours)
        
        # Get activity data points
        activity_data = []
        for i in range(0, hours, max(1, hours//24)):  # Max 24 data points
            time_point = start_time + timedelta(hours=i)
            next_time_point = time_point + timedelta(hours=max(1, hours//24))
            
            # Count workers active in this time window
            active_workers = await collection.count_documents({
                "last_seen": {
                    "$gte": time_point,
                    "$lt": next_time_point
                },
                "status": "online"
            })
            
            # Get task counts for this time window
            task_pipeline = [
                {"$match": {
                    "last_seen": {
                        "$gte": time_point,
                        "$lt": next_time_point
                    }
                }},
                {"$group": {
                    "_id": None,
                    "total_active": {"$sum": "$active_tasks"},
                    "total_completed": {"$sum": "$completed_tasks"},
                    "total_failed": {"$sum": "$failed_tasks"}
                }}
            ]
            
            task_stats = await collection.aggregate(task_pipeline).to_list(length=None)
            task_counts = task_stats[0] if task_stats else {
                "total_active": 0,
                "total_completed": 0,
                "total_failed": 0
            }
            
            activity_data.append({
                "timestamp": time_point.isoformat(),
                "active_workers": active_workers,
                "active_tasks": task_counts["total_active"],
                "completed_tasks": task_counts["total_completed"],
                "failed_tasks": task_counts["total_failed"]
            })
        
        return {
            "time_range": {
                "start": start_time.isoformat(),
                "end": end_time.isoformat(),
                "hours": hours
            },
            "activity": activity_data,
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving worker activity: {str(e)}")

def store_worker_data(worker_data: Dict[str, Any]):
    """Store worker data in MongoDB synchronously"""
    try:
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_workers)
        
        # Prepare worker document
        worker_doc = {
            "name": worker_data.get("name", "Unknown Worker"),
            "hostname": worker_data.get("hostname", "unknown"),
            "status": worker_data.get("status", "unknown"),
            "active_tasks": worker_data.get("active_tasks", 0),
            "total_tasks": worker_data.get("total_tasks", 0),
            "completed_tasks": worker_data.get("completed_tasks", 0),
            "failed_tasks": worker_data.get("failed_tasks", 0),
            "cpu_percent": worker_data.get("cpu_percent", 0.0),
            "memory_mb": worker_data.get("memory_mb", 0.0),
            "last_seen": worker_data.get("last_seen", datetime.now(timezone.utc)),
            "created_at": worker_data.get("created_at", datetime.now(timezone.utc)),
            "updated_at": datetime.now(timezone.utc),
            "metadata": worker_data.get("metadata", {})
        }
        
        # Insert or update worker
        collection.update_one(
            {"name": worker_doc["name"], "hostname": worker_doc["hostname"]},
            {"$set": worker_doc},
            upsert=True
        )
        
        return True
        
    except Exception as e:
        print(f"Failed to store worker data: {e}")
        return False
