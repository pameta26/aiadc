from sqlalchemy import Column, String, DateTime, JSON, Integer, Float, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import uuid
from datetime import datetime
from typing import Dict, Any, Optional

Base = declarative_base()

class Model(Base):
    __tablename__ = "models"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    name = Column(String(255), nullable=False, index=True)
    type = Column(String(100), nullable=False, index=True)  # llm, embedding, classification, generation
    provider = Column(String(100), index=True)  # openai, anthropic, huggingface, custom
    version = Column(String(100), index=True)
    size = Column(Integer)  # Model size in MB
    parameters = Column(Integer)  # Number of parameters
    endpoints = Column(JSON)  # List of endpoints
    usage_stats = Column(JSON)  # Usage statistics
    metadata = Column(JSON)  # Additional metadata
    last_seen = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Add indexes for better query performance
    __table_args__ = (
        Index('idx_model_provider_type', 'provider', 'type'),
        Index('idx_model_last_seen', 'last_seen'),
    )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        return {
            "id": str(self.id),
            "name": self.name,
            "type": self.type,
            "provider": self.provider,
            "version": self.version,
            "size": self.size,
            "parameters": self.parameters,
            "endpoints": self.endpoints or [],
            "usage_stats": self.usage_stats or {},
            "metadata": self.metadata or {},
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
    
    def update_from_discovery(self, discovery_data: Dict[str, Any]) -> None:
        """Update model data from discovery results"""
        self.last_seen = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        
        if discovery_data.get('endpoints'):
            self.endpoints = discovery_data['endpoints']
        
        if discovery_data.get('usage_stats'):
            current_stats = self.usage_stats or {}
            current_stats.update(discovery_data['usage_stats'])
            self.usage_stats = current_stats
        
        if discovery_data.get('metadata'):
            current_metadata = self.metadata or {}
            current_metadata.update(discovery_data['metadata'])
            self.metadata = current_metadata
    
    @classmethod
    def create_from_discovery(cls, discovery_data: Dict[str, Any]) -> 'Model':
        """Create new model from discovery data"""
        return cls(
            name=discovery_data.get('name', 'Unknown Model'),
            type=discovery_data.get('type', 'unknown'),
            provider=discovery_data.get('provider'),
            version=discovery_data.get('version'),
            size=discovery_data.get('size'),
            parameters=discovery_data.get('parameters'),
            endpoints=discovery_data.get('endpoints', []),
            usage_stats=discovery_data.get('usage_stats', {}),
            metadata=discovery_data.get('metadata', {})
        )
