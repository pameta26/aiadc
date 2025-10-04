"""
Monitoring Dashboard API endpoints
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List
import structlog
from ..core.mongodb import mongodb_manager
from ..core.config import settings

logger = structlog.get_logger(__name__)
router = APIRouter()

@router.get("/monitoring/dashboard")
async def get_monitoring_dashboard():
    """Get monitoring dashboard data with task statistics"""
    try:
        # Get monitoring collection
        monitoring_collection = mongodb_manager.get_collection(settings.mongodb_collection_monitoring)
        
        # Get the latest monitoring data from the last 24 hours
        since = datetime.now(timezone.utc) - timedelta(hours=24)
        
        # Get latest scan trigger and completion data
        latest_trigger = await monitoring_collection.find_one(
            {"data_source": "scan_trigger"},
            sort=[("timestamp", -1)]
        )
        
        latest_completion = await monitoring_collection.find_one(
            {"data_source": "scan_completion"},
            sort=[("timestamp", -1)]
        )
        
        # Get all monitoring data (we will sort/filter in Python to support multiple timestamp fields)
        all_data = list(await monitoring_collection.find({}).to_list(length=200))
        
        # Filter for recent data (last 7 days) in Python to handle timezone issues
        recent_data = []
        cutoff_time = datetime.now(timezone.utc) - timedelta(days=7)
        
        def _get_doc_time(d):
            t = d.get('timestamp') or d.get('collection_timestamp') or d.get('created_at')
            return t

        # Prefer newest first
        all_data.sort(key=lambda d: _get_doc_time(d) or datetime.min.replace(tzinfo=timezone.utc), reverse=True)

        for doc in all_data:
            doc_time = _get_doc_time(doc)
            if not doc_time:
                continue
            # Handle both timezone-aware and timezone-naive timestamps
            if getattr(doc_time, 'tzinfo', None) is None:
                doc_time = doc_time.replace(tzinfo=timezone.utc)
            if doc_time >= cutoff_time:
                recent_data.append(doc)
        
        # If no recent data, use all data (for debugging)
        if not recent_data:
            recent_data = all_data
            logger.info(f"Using all data as fallback: {len(recent_data)} documents")
        
        # Debug logging
        logger.info(f"Found {len(recent_data)} recent monitoring documents")
        for i, doc in enumerate(recent_data[:3]):  # Log first 3 docs
            logger.info(f"Doc {i+1}: update_type={doc.get('update_type')}, keys={list(doc.keys())}")
        
        # Calculate statistics
        total_scans = len([doc for doc in recent_data if doc.get("data_source") == "scan_trigger"])
        total_completed_scans = len([doc for doc in recent_data if doc.get("data_source") == "scan_completion"])
        
        # Calculate task statistics
        total_tasks = 0
        total_completed_tasks = 0
        total_failed_tasks = 0
        total_discoveries = 0
        
        # Process task_success events (these contain the actual completion data)
        for doc in recent_data:
            if doc.get("event_type") == "task_success":
                # Extract task completion data from task_success events
                if "result" in doc:
                    result = doc["result"]
                    if "agents_found" in result:
                        total_discoveries += result["agents_found"]
                    if "models_found" in result:
                        total_discoveries += result["models_found"]
                
                # Extract task counts from counters
                if "counters" in doc:
                    counters = doc["counters"]
                    total_completed_tasks += counters.get("total_successful", 0)
                    total_failed_tasks += counters.get("total_failed", 0)
                
                # Extract from summary if available
                if "summary" in doc:
                    summary = doc["summary"]
                    total_completed_tasks += summary.get("total_successful", 0)
                    total_failed_tasks += summary.get("total_failed", 0)
            
            elif doc.get("data_source") == "scan_trigger":
                # Count scan triggers as tasks
                if "task_details" in doc:
                    total_tasks += doc["task_details"].get("total_tasks", 0)
                elif "scan_details" in doc:
                    total_tasks += doc["scan_details"].get("total_tasks", 0)
                elif "summary" in doc:
                    total_tasks += doc["summary"].get("total_tasks_queued", 0)
                # Also check direct fields
                total_tasks += doc.get("total_tasks", 0)
            
            elif doc.get("data_source") == "scan_completion":
                # Look for completion details in different possible locations
                if "completion_details" in doc:
                    total_completed_tasks += doc["completion_details"].get("completed_tasks", 0)
                    total_failed_tasks += doc["completion_details"].get("failed_tasks", 0)
                    total_discoveries += doc["completion_details"].get("discoveries_found", 0)
                elif "summary" in doc:
                    total_completed_tasks += doc["summary"].get("tasks_completed", 0)
                    total_failed_tasks += doc["summary"].get("tasks_failed", 0)
                    total_discoveries += doc["summary"].get("discoveries_found", 0)
                # Also check direct fields
                total_completed_tasks += doc.get("completed_tasks", 0)
                total_failed_tasks += doc.get("failed_tasks", 0)
                total_discoveries += doc.get("discoveries_found", 0)
        
        # Debug logging for calculated values
        logger.info(f"Calculated totals: total_tasks={total_tasks}, completed={total_completed_tasks}, failed={total_failed_tasks}, discoveries={total_discoveries}")
        
        # Get worker statistics from monitoring data
        total_workers = 0
        active_workers = 0
        workers_data = []
        
        # Extract worker totals from monitoring data (various shapes)
        for doc in recent_data:
            # task_monitoring events shape
            if isinstance(doc.get("worker_stats"), dict):
                ws = doc["worker_stats"]
                total_workers = max(total_workers, ws.get("total_workers", 0))
                active_workers = max(active_workers, ws.get("active_workers", 0))
            # collect_monitoring_data shape
            if isinstance(doc.get("celery_workers"), dict):
                cw = doc["celery_workers"]
                total_workers = max(total_workers, cw.get("total_workers", 0))
                active_workers = max(active_workers, cw.get("active_workers", 0))
            # summary fallback
            if isinstance(doc.get("summary"), dict):
                sm = doc["summary"]
                total_workers = max(total_workers, sm.get("total_workers", 0))
                active_workers = max(active_workers, sm.get("active_workers", 0))
        
        # Get real worker data from workers collection
        try:
            workers_collection = mongodb_manager.get_collection(settings.mongodb_collection_workers)
            real_workers = list(await workers_collection.find().to_list(length=10))
            if real_workers:
                # Use real worker data
                for worker in real_workers:
                    workers_data.append({
                        "worker_id": str(worker.get("_id", f"worker_{len(workers_data)+1}")),
                        "name": worker.get("name", f"Worker {len(workers_data)+1}"),
                        "status": worker.get("status", "unknown"),
                        "active_tasks": worker.get("active_tasks", 0),
                        "total_tasks": worker.get("total_tasks", 0),
                        "last_seen": worker.get("last_seen").isoformat() if worker.get("last_seen") else datetime.now(timezone.utc).isoformat()
                    })
                total_workers = len(workers_data)
                active_workers = len([w for w in workers_data if w.get("status") == "online"])
            else:
                # Fallback: build workers list from latest monitoring document
                latest_doc = None
                for d in recent_data:
                    if isinstance(d.get("worker_stats"), dict) and isinstance(d["worker_stats"].get("worker_details"), dict):
                        latest_doc = d
                        break
                    if isinstance(d.get("celery_workers"), dict) and isinstance(d["celery_workers"].get("worker_details"), dict):
                        latest_doc = d
                        break
                details_map = None
                if latest_doc is not None:
                    if isinstance(latest_doc.get("worker_stats"), dict):
                        details_map = latest_doc["worker_stats"].get("worker_details")
                    if details_map is None and isinstance(latest_doc.get("celery_workers"), dict):
                        details_map = latest_doc["celery_workers"].get("worker_details")
                if isinstance(details_map, dict):
                    for name, data in details_map.items():
                        workers_data.append({
                            "worker_id": name,
                            "name": data.get("name", name),
                            "status": data.get("status", "unknown"),
                            "active_tasks": data.get("active_tasks", 0),
                            "total_tasks": data.get("total_tasks", 0),
                            "last_seen": (data.get("last_seen").isoformat() if hasattr(data.get("last_seen"), 'isoformat') else datetime.now(timezone.utc).isoformat())
                        })
                    total_workers = max(total_workers, len(workers_data))
                    active_workers = max(active_workers, len([w for w in workers_data if w.get("status") == "online"]))
                else:
                    total_workers = 0
                    active_workers = 0
        except Exception as e:
            logger.warning(f"Could not fetch workers from collection: {e}")
            # No workers available
            total_workers = 0
            active_workers = 0
        
        # Calculate success rate
        success_rate = 0
        if total_completed_tasks + total_failed_tasks > 0:
            success_rate = (total_completed_tasks / (total_completed_tasks + total_failed_tasks)) * 100
        
        # Convert ObjectId to string for JSON serialization
        def convert_objectid(obj):
            from bson import ObjectId
            if isinstance(obj, ObjectId):
                return str(obj)
            elif isinstance(obj, dict):
                return {k: convert_objectid(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_objectid(item) for item in obj]
            elif hasattr(obj, '__dict__'):
                # Handle objects with __dict__ attribute
                return {k: convert_objectid(v) for k, v in obj.__dict__.items()}
            else:
                return obj
        
        # Convert data to JSON-serializable format
        recent_activity_clean = [convert_objectid(doc) for doc in recent_data[:10]]
        workers_data_clean = [convert_objectid(worker) for worker in workers_data] if 'workers_data' in locals() else []
        latest_trigger_clean = convert_objectid(latest_trigger) if latest_trigger else None
        latest_completion_clean = convert_objectid(latest_completion) if latest_completion else None
        
        # Prepare data for UI tabs
        active_tasks = []
        discovery_sessions = []
        task_logs = []
        
        # Process recent_activity to create tab-specific data
        for activity in recent_activity_clean:
            # Active Tasks - show running/completed tasks
            if activity.get("event_type") == "task_success" or activity.get("status") in ["running", "success", "failed"]:
                task_duration = "N/A"
                if activity.get("timestamp"):
                    try:
                        # Calculate duration if we have start/end times
                        task_time = activity["timestamp"]
                        if isinstance(task_time, str):
                            task_time = datetime.fromisoformat(task_time.replace('Z', '+00:00'))
                        duration = datetime.now(timezone.utc) - task_time
                        task_duration = f"{duration.total_seconds():.0f}s"
                    except:
                        task_duration = "N/A"
                
                # Generate a proper task ID
                task_id = activity.get("task_id") or activity.get("_id") or f"task_{len(active_tasks)+1}"
                if hasattr(task_id, '__class__') and task_id.__class__.__name__ == 'ObjectId':
                    task_id = str(task_id)
                elif task_id is None:
                    task_id = f"task_{len(active_tasks)+1}"
                
                active_tasks.append({
                    "task_id": str(task_id),
                    "type": activity.get("task_name", "discovery_scan").split(".")[-1] if activity.get("task_name") else "discovery_scan",
                    "status": activity.get("status", "unknown"),
                    "progress": "100%" if activity.get("status") == "success" else "50%" if activity.get("status") == "running" else "0%",
                    "started": activity.get("timestamp", "N/A"),
                    "duration": task_duration,
                    "actions": ["view", "stop"] if activity.get("status") == "running" else ["view"]
                })
            
            # Discovery Sessions are now handled separately from the discovery_sessions collection
            # This prevents duplication and ensures we use the authoritative source
            
            # Task Logs - all activities as logs
            log_task_id = activity.get("task_id") or activity.get("_id") or f"log_{len(task_logs)+1}"
            if hasattr(log_task_id, '__class__') and log_task_id.__class__.__name__ == 'ObjectId':
                log_task_id = str(log_task_id)
            elif log_task_id is None:
                log_task_id = f"log_{len(task_logs)+1}"
            
            task_logs.append({
                "timestamp": activity.get("timestamp", "N/A"),
                "level": "INFO" if activity.get("status") == "success" else "ERROR" if activity.get("status") == "failed" else "INFO",
                "message": f"Task {activity.get('task_name', 'unknown').split('.')[-1] if activity.get('task_name') else 'unknown'} {activity.get('status', 'unknown')}",
                "details": activity.get("result", {}),
                "task_id": str(log_task_id)
            })
        
        # Get discovery sessions from the discovery_sessions collection
        try:
            sessions_collection = mongodb_manager.get_collection(settings.mongodb_collection_discovery_sessions)
            db_sessions = list(await sessions_collection.find(
                {},
                sort=[("created_at", -1)]
            ).to_list(length=100))  # Increased limit to 100 sessions
            
            # Convert ObjectId to string and merge with monitoring data
            for session in db_sessions:
                if '_id' in session:
                    session['_id'] = str(session['_id'])
                
                # Build a UI-friendly session object preserving progress/config/performance
                session_id = session.get("session_id") or str(session.get("_id", "N/A"))
                ui_session = {
                    "session_id": session_id,
                    "status": session.get("status", "unknown"),
                    # Preserve both started_at (preferred by UI) and legacy 'started'
                    "started_at": session.get("started_at", session.get("created_at")),
                    "started": session.get("created_at", session.get("started_at", "N/A")),
                    "results": session.get("results", {}),
                    "progress": session.get("progress", {}),
                    "config": session.get("config", {}),
                    "performance": session.get("performance", {}),
                }

                # Derive convenience fields for table fallback
                ui_session["agents_found"] = ui_session["results"].get("agents_found", 0)
                ui_session["models_found"] = ui_session["results"].get("models_found", 0)

                # Insert if not already present
                existing = next((s for s in discovery_sessions if s.get("session_id") == session_id), None)
                if not existing:
                    discovery_sessions.append(ui_session)
        except Exception as e:
            logger.warning(f"Could not fetch discovery sessions from collection: {e}")
        
        # Build dashboard response
        dashboard_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "summary": {
                "total_scans": total_scans,
                "completed_scans": total_completed_scans,
                "total_tasks": total_tasks,
                "completed_tasks": total_completed_tasks,
                "failed_tasks": total_failed_tasks,
                "success_rate": round(success_rate, 2),
                "total_discoveries": total_discoveries,
                "total_workers": total_workers,
                "active_workers": active_workers
            },
            "top_cards": {
                "total_tasks": {
                    "title": "Total Tasks",
                    "value": total_tasks,
                    "icon": "tasks",
                    "color": "blue"
                },
                "completed_tasks": {
                    "title": "Completed Tasks",
                    "value": total_completed_tasks,
                    "icon": "check-circle",
                    "color": "green"
                },
                "failed_tasks": {
                    "title": "Failed Tasks",
                    "value": total_failed_tasks,
                    "icon": "times-circle",
                    "color": "red"
                },
                "success_rate": {
                    "title": "Success Rate",
                    "value": f"{success_rate:.1f}%",
                    "icon": "percent",
                    "color": "purple"
                },
                "total_workers": {
                    "title": "Total Workers",
                    "value": total_workers,
                    "icon": "users",
                    "color": "orange"
                },
                "active_workers": {
                    "title": "Active Workers",
                    "value": active_workers,
                    "icon": "user-check",
                    "color": "teal"
                },
                "total_discoveries": {
                    "title": "Discoveries Found",
                    "value": total_discoveries,
                    "icon": "search",
                    "color": "indigo"
                },
                "total_scans": {
                    "title": "Total Scans",
                    "value": total_scans,
                    "icon": "play",
                    "color": "cyan"
                }
            },
            # Tab-specific data for UI
            "active_tasks": active_tasks[:10],  # Last 10 active tasks
            "discovery_sessions": discovery_sessions,  # All discovery sessions (no limit)
            "workers": workers_data_clean,  # Worker details
            "task_logs": task_logs[:20],  # Last 20 task logs
            # Legacy fields for backward compatibility
            "recent_activity": recent_activity_clean,  # Last 10 activities
            "latest_scan": {
                "trigger": latest_trigger_clean,
                "completion": latest_completion_clean
            }
        }
        
        # Ensure all data is JSON serializable
        try:
            import json
            json.dumps(dashboard_data, default=str)
        except Exception as json_error:
            logger.error(f"JSON serialization test failed: {json_error}")
            # Fallback: convert all data to strings
            dashboard_data = json.loads(json.dumps(dashboard_data, default=str))
        
        return dashboard_data
        
    except Exception as e:
        logger.error(f"Error getting monitoring dashboard: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get monitoring dashboard: {str(e)}")

@router.get("/monitoring/stats")
async def get_monitoring_stats():
    """Get basic monitoring statistics"""
    try:
        monitoring_collection = mongodb_manager.get_collection(settings.mongodb_collection_monitoring)
        
        # Get counts by data source
        pipeline = [
            {
                "$match": {
                    "timestamp": {"$gte": datetime.now(timezone.utc) - timedelta(hours=24)}
                }
            },
            {
                "$group": {
                    "_id": "$data_source",
                    "count": {"$sum": 1},
                    "latest": {"$max": "$timestamp"}
                }
            }
        ]
        
        stats = list(await monitoring_collection.aggregate(pipeline).to_list(length=10))
        
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "stats": stats,
            "total_documents": sum(stat["count"] for stat in stats)
        }
        
    except Exception as e:
        logger.error(f"Error getting monitoring stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get monitoring stats: {str(e)}")
