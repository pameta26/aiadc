from sqlalchemy import Column, String, DateTime, JSON, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import uuid
from datetime import datetime
from typing import Dict, Any, Optional

Base = declarative_base()

class Agent(Base):
    __tablename__ = "agents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    name = Column(String(255), nullable=False, index=True)
    type = Column(String(100), nullable=False, index=True)  # chatbot, recommender, classifier, generator
    framework = Column(String(100), index=True)  # langchain, transformers, custom
    status = Column(String(50), default="active", index=True)  # active, inactive, error
    endpoints = Column(JSON)  # List of endpoints
    models = Column(JSON)  # List of associated model IDs
    metadata = Column(JSON)  # Additional metadata
    last_seen = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Add indexes for better query performance
    __table_args__ = (
        Index('idx_agent_status_framework', 'status', 'framework'),
        Index('idx_agent_last_seen', 'last_seen'),
    )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        return {
            "id": str(self.id),
            "name": self.name,
            "type": self.type,
            "framework": self.framework,
            "status": self.status,
            "endpoints": self.endpoints or [],
            "models": self.models or [],
            "metadata": self.metadata or {},
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
    
    def update_from_discovery(self, discovery_data: Dict[str, Any]) -> None:
        """Update agent data from discovery results"""
        self.last_seen = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        
        if discovery_data.get('endpoints'):
            self.endpoints = discovery_data['endpoints']
        
        if discovery_data.get('metadata'):
            current_metadata = self.metadata or {}
            current_metadata.update(discovery_data['metadata'])
            self.metadata = current_metadata
    
    @classmethod
    def create_from_discovery(cls, discovery_data: Dict[str, Any]) -> 'Agent':
        """Create new agent from discovery data"""
        return cls(
            name=discovery_data.get('name', 'Unknown Agent'),
            type=discovery_data.get('type', 'unknown'),
            framework=discovery_data.get('framework'),
            endpoints=discovery_data.get('endpoints', []),
            models=discovery_data.get('models', []),
            metadata=discovery_data.get('metadata', {}),
            status='active'
        )
