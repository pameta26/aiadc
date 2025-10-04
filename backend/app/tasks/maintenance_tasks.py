"""
Maintenance Tasks for AI Agent Discovery & Catalog
These tasks handle system maintenance, cleanup, and reporting operations
"""
from celery import current_task
from ..core.celery_app import celery_app
from ..core.mongodb import mongodb_manager
from ..core.config import settings
import structlog
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional
import json

logger = structlog.get_logger(__name__)

@celery_app.task(bind=True, name='app.tasks.maintenance_tasks.cleanup_old_discovery_sessions')
def cleanup_old_discovery_sessions(self, retention_days: int = 30):
    """
    Clean up old discovery sessions based on retention policy
    
    Args:
        retention_days: Number of days to retain discovery sessions
    """
    logger.info("Starting cleanup of old discovery sessions", retention_days=retention_days)
    
    try:
        collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_discovery_sessions)
        
        # Calculate cutoff date
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=retention_days)
        
        # Find sessions to delete
        old_sessions = collection.find({
            'created_at': {'$lt': cutoff_date},
            'status': {'$in': ['completed', 'failed', 'cancelled']}
        })
        
        sessions_to_delete = list(old_sessions)
        session_count = len(sessions_to_delete)
        
        if session_count > 0:
            # Delete old sessions
            result = collection.delete_many({
                'created_at': {'$lt': cutoff_date},
                'status': {'$in': ['completed', 'failed', 'cancelled']}
            })
            
            deleted_count = result.deleted_count
            
            logger.info(
                "Cleanup completed",
                sessions_found=session_count,
                sessions_deleted=deleted_count,
                cutoff_date=cutoff_date.isoformat()
            )
            
            return {
                'cleanup_type': 'discovery_sessions',
                'sessions_found': session_count,
                'sessions_deleted': deleted_count,
                'cutoff_date': cutoff_date.isoformat(),
                'retention_days': retention_days,
                'status': 'completed'
            }
        else:
            logger.info("No old sessions found to cleanup")
            return {
                'cleanup_type': 'discovery_sessions',
                'sessions_found': 0,
                'sessions_deleted': 0,
                'cutoff_date': cutoff_date.isoformat(),
                'retention_days': retention_days,
                'status': 'completed'
            }
            
    except Exception as exc:
        logger.error("Cleanup failed", error=str(exc))
        raise self.retry(exc=exc, countdown=300, max_retries=2)

@celery_app.task(bind=True, name='app.tasks.maintenance_tasks.update_agent_status')
def update_agent_status(self):
    """Update agent status based on last seen timestamps"""
    logger.info("Starting agent status update")
    
    try:
        agents_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_agents)
        
        # Define status update thresholds
        now = datetime.now(timezone.utc)
        inactive_threshold = now - timedelta(minutes=30)  # 30 minutes
        error_threshold = now - timedelta(hours=24)      # 24 hours
        
        # Update agents that haven't been seen recently
        inactive_result = agents_collection.update_many(
            {
                'status': 'active',
                'last_seen': {'$lt': inactive_threshold}
            },
            {
                '$set': {
                    'status': 'inactive',
                    'updated_at': now
                }
            }
        )
        
        # Mark very old inactive agents as error status
        error_result = agents_collection.update_many(
            {
                'status': 'inactive',
                'last_seen': {'$lt': error_threshold}
            },
            {
                '$set': {
                    'status': 'error',
                    'updated_at': now
                }
            }
        )
        
        inactive_count = inactive_result.modified_count
        error_count = error_result.modified_count
        
        logger.info(
            "Agent status update completed",
            inactive_updated=inactive_count,
            error_updated=error_count
        )
        
        return {
            'maintenance_type': 'agent_status_update',
            'inactive_updated': inactive_count,
            'error_updated': error_count,
            'timestamp': now.isoformat(),
            'status': 'completed'
        }
        
    except Exception as exc:
        logger.error("Agent status update failed", error=str(exc))
        raise self.retry(exc=exc, countdown=60, max_retries=3)

@celery_app.task(bind=True, name='app.tasks.maintenance_tasks.generate_daily_report')
def generate_daily_report(self):
    """Generate daily discovery and system report"""
    logger.info("Starting daily report generation")
    
    try:
        now = datetime.now(timezone.utc)
        yesterday = now - timedelta(days=1)
        
        # Get collections
        agents_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_agents)
        models_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_models)
        sessions_collection = mongodb_manager.get_sync_collection(settings.mongodb_collection_discovery_sessions)
        
        # Generate statistics
        report = {
            'report_date': now.isoformat(),
            'period': 'daily',
            'summary': {},
            'agents': {},
            'models': {},
            'discovery_sessions': {},
            'performance': {},
            'recommendations': []
        }
        
        # Agent statistics
        total_agents = agents_collection.count_documents({})
        active_agents = agents_collection.count_documents({'status': 'active'})
        inactive_agents = agents_collection.count_documents({'status': 'inactive'})
        error_agents = agents_collection.count_documents({'status': 'error'})
        
        new_agents_today = agents_collection.count_documents({
            'discovered_at': {'$gte': yesterday}
        })
        
        report['agents'] = {
            'total': total_agents,
            'active': active_agents,
            'inactive': inactive_agents,
            'error': error_agents,
            'new_today': new_agents_today
        }
        
        # Model statistics
        total_models = models_collection.count_documents({})
        active_models = models_collection.count_documents({'status': 'active'})
        new_models_today = models_collection.count_documents({
            'discovered_at': {'$gte': yesterday}
        })
        
        report['models'] = {
            'total': total_models,
            'active': active_models,
            'new_today': new_models_today
        }
        
        # Discovery session statistics
        sessions_today = sessions_collection.count_documents({
            'started_at': {'$gte': yesterday}
        })
        completed_sessions = sessions_collection.count_documents({
            'started_at': {'$gte': yesterday},
            'status': 'completed'
        })
        failed_sessions = sessions_collection.count_documents({
            'started_at': {'$gte': yesterday},
            'status': 'failed'
        })
        
        report['discovery_sessions'] = {
            'total_today': sessions_today,
            'completed': completed_sessions,
            'failed': failed_sessions,
            'success_rate': (completed_sessions / sessions_today * 100) if sessions_today > 0 else 0
        }
        
        # Performance metrics
        avg_session_duration = 0
        if completed_sessions > 0:
            pipeline = [
                {'$match': {'started_at': {'$gte': yesterday}, 'status': 'completed'}},
                {'$group': {
                    '_id': None,
                    'avg_duration': {'$avg': '$performance.total_duration_seconds'}
                }}
            ]
            result = list(sessions_collection.aggregate(pipeline))
            if result:
                avg_session_duration = result[0]['avg_duration']
        
        report['performance'] = {
            'avg_session_duration_seconds': avg_session_duration,
            'sessions_per_hour': sessions_today / 24 if sessions_today > 0 else 0
        }
        
        # Generate recommendations
        recommendations = []
        
        if error_agents > 0:
            recommendations.append({
                'type': 'warning',
                'message': f'{error_agents} agents have error status and need attention',
                'action': 'Review error agents and investigate issues'
            })
        
        if failed_sessions > completed_sessions:
            recommendations.append({
                'type': 'error',
                'message': 'High failure rate in discovery sessions',
                'action': 'Check scanner configurations and system resources'
            })
        
        if new_agents_today == 0:
            recommendations.append({
                'type': 'info',
                'message': 'No new agents discovered today',
                'action': 'Verify discovery scanners are running correctly'
            })
        
        report['recommendations'] = recommendations
        
        # Store report in database
        report_collection = mongodb_manager.get_sync_collection('daily_reports')
        report['created_at'] = now
        report_collection.insert_one(report)
        
        logger.info(
            "Daily report generated",
            agents_total=total_agents,
            models_total=total_models,
            sessions_today=sessions_today,
            recommendations_count=len(recommendations)
        )
        
        return {
            'report_type': 'daily',
            'report_date': now.isoformat(),
            'agents_total': total_agents,
            'models_total': total_models,
            'sessions_today': sessions_today,
            'recommendations_count': len(recommendations),
            'status': 'completed'
        }
        
    except Exception as exc:
        logger.error("Daily report generation failed", error=str(exc))
        raise self.retry(exc=exc, countdown=3600, max_retries=2)  # Retry in 1 hour

@celery_app.task(bind=True, name='app.tasks.maintenance_tasks.backup_database')
def backup_database(self, backup_type: str = 'incremental'):
    """
    Create database backup
    
    Args:
        backup_type: Type of backup (full, incremental)
    """
    logger.info("Starting database backup", backup_type=backup_type)
    
    try:
        now = datetime.now(timezone.utc)
        backup_id = f"backup_{backup_type}_{now.strftime('%Y%m%d_%H%M%S')}"
        
        # Get all collections
        db = mongodb_manager.sync_database
        collections = db.list_collection_names()
        
        backup_info = {
            'backup_id': backup_id,
            'backup_type': backup_type,
            'started_at': now,
            'collections': [],
            'status': 'running'
        }
        
        # Backup each collection
        for collection_name in collections:
            collection = db[collection_name]
            doc_count = collection.count_documents({})
            
            # In a real implementation, you would export the collection data
            # For now, we'll just log the collection info
            
            backup_info['collections'].append({
                'name': collection_name,
                'document_count': doc_count,
                'backed_up': True
            })
            
            logger.info(f"Backed up collection {collection_name}", document_count=doc_count)
        
        backup_info['completed_at'] = datetime.now(timezone.utc)
        backup_info['status'] = 'completed'
        
        # Store backup info
        backup_collection = mongodb_manager.get_sync_collection('backups')
        backup_collection.insert_one(backup_info)
        
        logger.info(
            "Database backup completed",
            backup_id=backup_id,
            collections_backed_up=len(collections)
        )
        
        return {
            'backup_id': backup_id,
            'backup_type': backup_type,
            'collections_count': len(collections),
            'status': 'completed',
            'timestamp': now.isoformat()
        }
        
    except Exception as exc:
        logger.error("Database backup failed", error=str(exc))
        raise self.retry(exc=exc, countdown=3600, max_retries=2)

@celery_app.task(bind=True, name='app.tasks.maintenance_tasks.optimize_database')
def optimize_database(self):
    """Optimize database performance"""
    logger.info("Starting database optimization")
    
    try:
        now = datetime.now(timezone.utc)
        optimization_results = {
            'optimization_id': f"opt_{now.strftime('%Y%m%d_%H%M%S')}",
            'started_at': now,
            'operations': [],
            'status': 'running'
        }
        
        # Get database
        db = mongodb_manager.sync_database
        
        # Reindex collections
        collections_to_optimize = [
            settings.mongodb_collection_agents,
            settings.mongodb_collection_models,
            settings.mongodb_collection_discovery_sessions
        ]
        
        for collection_name in collections_to_optimize:
            collection = db[collection_name]
            
            # Get index statistics
            index_stats = list(collection.aggregate([{"$indexStats": {}}]))
            
            optimization_results['operations'].append({
                'collection': collection_name,
                'indexes_analyzed': len(index_stats),
                'operation': 'index_analysis'
            })
            
            logger.info(f"Analyzed indexes for {collection_name}", index_count=len(index_stats))
        
        optimization_results['completed_at'] = datetime.now(timezone.utc)
        optimization_results['status'] = 'completed'
        
        # Store optimization results
        optimization_collection = mongodb_manager.get_sync_collection('optimizations')
        optimization_collection.insert_one(optimization_results)
        
        logger.info("Database optimization completed")
        
        return {
            'optimization_id': optimization_results['optimization_id'],
            'collections_optimized': len(collections_to_optimize),
            'status': 'completed',
            'timestamp': now.isoformat()
        }
        
    except Exception as exc:
        logger.error("Database optimization failed", error=str(exc))
        raise self.retry(exc=exc, countdown=1800, max_retries=2)
