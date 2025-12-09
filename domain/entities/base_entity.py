"""
Base Entity Module

Provides the abstract base class for all domain entities.
Following Clean Architecture principles, entities are at the core
of the business logic and have no external dependencies.
"""

from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class BaseEntity(ABC):
    """
    Abstract base class for all domain entities.
    
    Provides common fields and methods that all entities should have.
    Following the Single Responsibility Principle, this class only handles
    common entity behavior.
    
    Attributes:
        id: Unique identifier for the entity
        created_at: Timestamp when the entity was created
        updated_at: Timestamp when the entity was last updated
    """
    
    id: Optional[str] = None
    created_at: Optional[datetime] = field(default=None)
    updated_at: Optional[datetime] = field(default=None)
    
    def to_dict(self) -> dict:
        """
        Convert entity to dictionary representation.
        
        Returns:
            dict: Dictionary representation of the entity
        """
        return {
            'id': self.id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'BaseEntity':
        """
        Create entity from dictionary.
        
        Args:
            data: Dictionary with entity data
            
        Returns:
            BaseEntity: Instance of the entity
        """
        raise NotImplementedError("Subclasses must implement from_dict method")

