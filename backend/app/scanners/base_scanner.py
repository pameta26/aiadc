from abc import ABC, abstractmethod
import logging
from typing import List, Dict, Any
import asyncio
from datetime import datetime
import structlog

class BaseScanner(ABC):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = structlog.get_logger(self.__class__.__name__)
        self.scan_interval = config.get('scan_interval', 300)  # 5 minutes default
        self.is_running = False
        
    @abstractmethod
    async def scan(self) -> List[Dict[str, Any]]:
        """Perform the scan and return discovered items"""
        pass
    
    @abstractmethod
    def get_scanner_type(self) -> str:
        """Return the type of scanner"""
        pass
    
    async def run_continuous(self):
        """Run scanner continuously at specified intervals"""
        # Check if auto-scan is enabled
        auto_scan_enabled = self.config.get('auto_scan_enabled', False)
        if not auto_scan_enabled:
            self.logger.info(f"Auto-scan is disabled for {self.get_scanner_type()} - skipping continuous mode")
            return
            
        self.is_running = True
        self.logger.info(f"Starting continuous scanning for {self.get_scanner_type()}")
        
        while self.is_running:
            try:
                start_time = datetime.utcnow()
                self.logger.info(f"Starting {self.get_scanner_type()} scan")
                
                results = await self.scan()
                
                end_time = datetime.utcnow()
                duration = (end_time - start_time).total_seconds()
                
                self.logger.info(
                    f"Completed {self.get_scanner_type()} scan",
                    items_found=len(results),
                    duration_seconds=duration
                )
                
                # Process results here
                await self.process_results(results)
                
            except Exception as e:
                self.logger.error(
                    f"Error in {self.get_scanner_type()} scan",
                    error=str(e),
                    exc_info=True
                )
            
            await asyncio.sleep(self.scan_interval)
    
    async def process_results(self, results: List[Dict[str, Any]]):
        """Process scan results - to be implemented by subclasses"""
        if not results:
            return
            
        self.logger.info(
            f"Processing {len(results)} results from {self.get_scanner_type()}"
        )
        
        # Add scanner metadata to each result
        for result in results:
            result['scanner_type'] = self.get_scanner_type()
            result['discovered_at'] = datetime.utcnow().isoformat()
    
    def stop(self):
        """Stop the continuous scanning"""
        self.is_running = False
        self.logger.info(f"Stopping {self.get_scanner_type()} scanner")
    
    def get_config(self) -> Dict[str, Any]:
        """Get scanner configuration"""
        return self.config.copy()
    
    def update_config(self, new_config: Dict[str, Any]):
        """Update scanner configuration"""
        self.config.update(new_config)
        self.logger.info(f"Updated configuration for {self.get_scanner_type()}")
