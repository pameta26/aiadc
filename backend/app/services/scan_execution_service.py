"""
Scan Execution Service
Handles storage and retrieval of detailed scan execution logs and results
"""

from datetime import datetime, timezone
from typing import Dict, List, Any, Optional
from bson import ObjectId
import structlog

from ..core.mongodb import mongodb_manager
from ..core.config import settings

logger = structlog.get_logger(__name__)

class ScanExecutionService:
    """Service for managing scan execution details and logs"""
    
    def __init__(self):
        self.collection_name = settings.mongodb_collection_scan_execution_logs
    
    async def store_scan_execution_log(self, session_id: str, execution_data: Dict[str, Any]) -> str:
        """
        Store detailed scan execution log
        
        Args:
            session_id: Discovery session ID
            execution_data: Detailed execution data
            
        Returns:
            Execution log ID
        """
        try:
            collection = mongodb_manager.get_sync_collection(self.collection_name)
            
            # Prepare execution log document
            execution_log = {
                'session_id': session_id,
                'execution_id': str(ObjectId()),
                'timestamp': datetime.now(timezone.utc),
                'status': execution_data.get('status', 'unknown'),
                'scanner_type': execution_data.get('scanner_type'),
                'execution_details': execution_data,
                'step_type': 'execution_log',  # Mark as execution log
                'created_at': datetime.now(timezone.utc),
                'updated_at': datetime.now(timezone.utc)
            }
            
            # Insert into MongoDB
            result = collection.insert_one(execution_log)
            
            logger.info(
                "Stored scan execution log",
                session_id=session_id,
                execution_id=execution_log['execution_id'],
                scanner_type=execution_data.get('scanner_type')
            )
            
            return execution_log['execution_id']
            
        except Exception as e:
            logger.error(
                "Failed to store scan execution log",
                session_id=session_id,
                error=str(e)
            )
            raise
    
    async def get_execution_logs_by_session(self, session_id: str) -> List[Dict[str, Any]]:
        """
        Get all execution logs for a session
        
        Args:
            session_id: Discovery session ID
            
        Returns:
            List of execution logs
        """
        try:
            collection = mongodb_manager.get_sync_collection(self.collection_name)
            
            # Query execution logs for session (exclude scanner steps)
            cursor = collection.find(
                {
                    'session_id': session_id,
                    '$or': [
                        {'step_type': 'execution_log'},  # New format
                        {'step_type': {'$exists': False}},  # Old format without step_type
                        {'step_type': {'$ne': 'scanner_step'}}  # Any non-scanner-step
                    ]
                }
            ).sort('timestamp', 1)
            
            execution_logs = []
            for log in cursor:
                # Convert ObjectId to string
                log['_id'] = str(log['_id'])
                execution_logs.append(log)
            
            logger.info(
                "Retrieved execution logs",
                session_id=session_id,
                log_count=len(execution_logs)
            )
            
            return execution_logs
            
        except Exception as e:
            logger.error(
                "Failed to retrieve execution logs",
                session_id=session_id,
                error=str(e)
            )
            return []
    
    async def store_scanner_step(self, session_id: str, step_data: Dict[str, Any]) -> bool:
        """
        Store individual scanner step
        
        Args:
            session_id: Discovery session ID
            step_data: Step execution data
            
        Returns:
            Success status
        """
        try:
            collection = mongodb_manager.get_sync_collection(self.collection_name)
            
            # Prepare step document
            step_document = {
                'session_id': session_id,
                'step_id': str(ObjectId()),
                'timestamp': datetime.now(timezone.utc),
                'step_type': 'scanner_step',
                'step_data': step_data,
                'created_at': datetime.now(timezone.utc)
            }
            
            # Insert step
            collection.insert_one(step_document)
            
            logger.debug(
                "Stored scanner step",
                session_id=session_id,
                step=step_data.get('step'),
                status=step_data.get('status')
            )
            
            return True
            
        except Exception as e:
            logger.error(
                "Failed to store scanner step",
                session_id=session_id,
                error=str(e)
            )
            return False
    
    async def get_session_summary(self, session_id: str) -> Dict[str, Any]:
        """
        Get execution summary for a session
        
        Args:
            session_id: Discovery session ID
            
        Returns:
            Session execution summary
        """
        try:
            collection = mongodb_manager.get_sync_collection(self.collection_name)
            
            # Aggregate execution statistics (exclude scanner steps)
            pipeline = [
                {'$match': {
                    'session_id': session_id,
                    '$or': [
                        {'step_type': 'execution_log'},  # New format
                        {'step_type': {'$exists': False}},  # Old format without step_type
                        {'step_type': {'$ne': 'scanner_step'}}  # Any non-scanner-step
                    ]
                }},
                {'$group': {
                    '_id': '$scanner_type',
                    'total_steps': {'$sum': 1},
                    'completed_steps': {
                        '$sum': {'$cond': [{'$eq': ['$status', 'completed']}, 1, 0]}
                    },
                    'failed_steps': {
                        '$sum': {'$cond': [{'$eq': ['$status', 'failed']}, 1, 0]}
                    },
                    'total_duration': {'$sum': '$execution_details.execution_duration'},
                    'items_found': {'$sum': '$execution_details.items_found'},
                    'agents_found': {'$sum': '$execution_details.agents_found'},
                    'models_found': {'$sum': '$execution_details.models_found'}
                }}
            ]
            
            results = list(collection.aggregate(pipeline))
            
            # Calculate overall summary - check actual scanner status
            completed_scanners = 0
            failed_scanners = 0
            running_scanners = 0
            
            for r in results:
                if r['failed_steps'] > 0:
                    failed_scanners += 1
                elif r['completed_steps'] > 0 and r['completed_steps'] == r['total_steps']:
                    completed_scanners += 1
                else:
                    running_scanners += 1
            
            summary = {
                'session_id': session_id,
                'total_scanners': len(results),
                'completed_scanners': completed_scanners,
                'failed_scanners': failed_scanners,
                'running_scanners': running_scanners,
                'total_duration': sum(r['total_duration'] for r in results),
                'total_items_found': sum(r['items_found'] for r in results),
                'total_agents_found': sum(r['agents_found'] for r in results),
                'total_models_found': sum(r['models_found'] for r in results),
                'scanner_details': results,
                'generated_at': datetime.now(timezone.utc).isoformat()
            }
            
            return summary
            
        except Exception as e:
            logger.error(
                "Failed to generate session summary",
                session_id=session_id,
                error=str(e)
            )
            return {}
    
    async def cleanup_old_logs(self, days_to_keep: int = 30) -> int:
        """
        Clean up old execution logs
        
        Args:
            days_to_keep: Number of days to keep logs
            
        Returns:
            Number of logs deleted
        """
        try:
            collection = mongodb_manager.get_sync_collection(self.collection_name)
            
            # Calculate cutoff date
            from datetime import timedelta
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_to_keep)
            
            # Delete old logs
            result = collection.delete_many({
                'created_at': {'$lt': cutoff_date}
            })
            
            logger.info(
                "Cleaned up old execution logs",
                deleted_count=result.deleted_count,
                cutoff_date=cutoff_date.isoformat()
            )
            
            return result.deleted_count
            
        except Exception as e:
            logger.error(
                "Failed to cleanup old logs",
                error=str(e)
            )
            return 0

# Global service instance
scan_execution_service = ScanExecutionService()
