from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from ..core.mongodb import get_models_collection

router = APIRouter()

@router.get("/")
async def get_models(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    status: Optional[str] = Query(None, description="Filter by status"),
    provider: Optional[str] = Query(None, description="Filter by provider"),
    type: Optional[str] = Query(None, description="Filter by type"),
    sort_by: str = Query("last_seen", description="Sort by field"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)"),
    format: Optional[str] = Query(None, description="Response format: 'paginated' or 'simple'")
):
    """Get all models with optional filtering and sorting"""
    try:
        collection = await get_models_collection()
        
        # Build MongoDB query
        query = {}
        if status:
            query["status"] = status
        if provider:
            query["provider"] = provider
        if type:
            query["type"] = type
        
        # Get total count for pagination
        total_count = await collection.count_documents(query)
        
        # Build sort order
        sort_direction = -1 if sort_order.lower() == "desc" else 1
        sort_criteria = [(sort_by, sort_direction)]
        
        # Apply pagination and sorting
        cursor = collection.find(query).sort(sort_criteria).skip(skip).limit(limit)
        models = await cursor.to_list(length=limit)
        
        # Convert to dict format
        result = []
        for model in models:
            model_dict = {
                "model_id": str(model.get("_id")),
                "name": model.get("name", "Unknown"),
                "type": model.get("type", "unknown"),
                "status": model.get("status", "unknown"),
                "provider": model.get("provider", "unknown"),
                "description": model.get("description", ""),
                "version": model.get("version", ""),
                "endpoint": model.get("endpoint", ""),
                "path": model.get("path", ""),  # Add file path information
                "metadata": model.get("metadata", {}),
                "matched_keywords": model.get("matched_keywords", []),
                "categorization_reason": model.get("categorization_reason", ""),
                "discovered_at": model.get("discovered_at").isoformat() if model.get("discovered_at") else None,
                "last_seen": model.get("last_seen").isoformat() if model.get("last_seen") else None,
                "discovery_method": model.get("discovery_method", "unknown"),
                "tags": model.get("tags", [])
            }
            result.append(model_dict)
        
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
                "models": result,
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
        raise HTTPException(status_code=500, detail=f"Error retrieving models: {str(e)}")

@router.get("/{model_id}", response_model=Dict[str, Any])
async def get_model(model_id: str):
    """Get a specific model by ID"""
    try:
        from bson import ObjectId
        collection = await get_models_collection()
        
        # Try to find by MongoDB _id first (since that's what we use in the list)
        try:
            model = await collection.find_one({"_id": ObjectId(model_id)})
        except:
            # If ObjectId conversion fails, try by model_id field
            model = await collection.find_one({"model_id": model_id})
        
        if not model:
            raise HTTPException(status_code=404, detail="Model not found")
        
        return {
            "model_id": str(model.get("_id")),
            "name": model.get("name", "Unknown"),
            "type": model.get("type", "unknown"),
            "status": model.get("status", "unknown"),
            "provider": model.get("provider", "unknown"),
            "description": model.get("description", ""),
            "version": model.get("version", ""),
            "endpoint": model.get("endpoint", ""),
            "path": model.get("path", ""),  # Add file path information
            "metadata": model.get("metadata", {}),
            "matched_keywords": model.get("matched_keywords", []),
            "categorization_reason": model.get("categorization_reason", ""),
            "discovered_at": model.get("discovered_at").isoformat() if model.get("discovered_at") else None,
            "last_seen": model.get("last_seen").isoformat() if model.get("last_seen") else None,
            "discovery_method": model.get("discovery_method", "unknown"),
            "tags": model.get("tags", [])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving model: {str(e)}")

@router.get("/stats/summary")
async def get_model_stats():
    """Get model statistics summary"""
    try:
        collection = await get_models_collection()
        
        # Get total count
        total_models = await collection.count_documents({})
        
        # Get counts by status
        status_counts = {}
        status_pipeline = [
            {"$group": {"_id": "$status", "count": {"$sum": 1}}}
        ]
        async for doc in collection.aggregate(status_pipeline):
            status_counts[doc["_id"]] = doc["count"]
        
        # Get counts by provider
        provider_counts = {}
        provider_pipeline = [
            {"$group": {"_id": "$provider", "count": {"$sum": 1}}}
        ]
        async for doc in collection.aggregate(provider_pipeline):
            provider_counts[doc["_id"]] = doc["count"]
        
        return {
            "total_models": total_models,
            "status_breakdown": status_counts,
            "provider_breakdown": provider_counts,
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving model stats: {str(e)}")

@router.post("/scan")
async def trigger_model_scan():
    """Trigger a manual model discovery scan"""
    try:
        # This would trigger the discovery scan
        # For now, return a success message
        return {
            "message": "Model discovery scan triggered",
            "scan_id": str(uuid.uuid4()),
            "status": "started",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error triggering scan: {str(e)}")

@router.delete("/{model_id}")
async def delete_model(model_id: str):
    """Delete a model by ID"""
    try:
        collection = await get_models_collection()
        result = await collection.delete_one({"model_id": model_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Model not found")
        
        return {"message": f"Model {model_id} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting model: {str(e)}")

@router.get("/stats/usage")
async def get_model_usage(hours: int = 24):
    """Get model usage statistics over time"""
    try:
        # Return empty data - no mock data
        usage_data = []
        
        from datetime import timedelta
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        return {
            "time_range": {
                "start": start_time.isoformat(),
                "end": end_time.isoformat(),
                "hours": hours
            },
            "usage": usage_data,
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving model usage: {str(e)}")

@router.get("/providers")
async def get_model_providers():
    """Get list of model providers"""
    try:
        collection = await get_models_collection()
        
        # Get unique providers
        providers = await collection.distinct("provider")
        
        return {
            "providers": providers,
            "count": len(providers),
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving model providers: {str(e)}")

@router.get("/types")
async def get_model_types():
    """Get list of model types"""
    try:
        collection = await get_models_collection()
        
        # Get unique types
        types = await collection.distinct("type")
        
        return {
            "types": types,
            "count": len(types),
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving model types: {str(e)}")

@router.put("/{model_id}/usage")
async def update_model_usage(model_id: str, usage_stats: dict):
    """Update model usage statistics"""
    try:
        collection = await get_models_collection()
        
        result = await collection.update_one(
            {"model_id": model_id},
            {"$set": {"usage_stats": usage_stats, "updated_at": datetime.utcnow()}}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Model not found")
        
        return {"message": "Model usage updated successfully", "model_id": model_id}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating model usage: {str(e)}")
