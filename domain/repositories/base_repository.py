"""
Base Repository Module

Defines the abstract repository interface following the Repository Pattern.
This follows the Dependency Inversion Principle (DIP) - high-level modules
should not depend on low-level modules, both should depend on abstractions.
"""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional

from domain.entities.base_entity import BaseEntity

T = TypeVar('T', bound=BaseEntity)


class BaseRepository(ABC, Generic[T]):
    """
    Abstract base repository defining the contract for data access.
    
    This interface follows the Interface Segregation Principle (ISP)
    by providing only the essential CRUD operations.
    
    Generic type T must be a subclass of BaseEntity.
    """
    
    @abstractmethod
    def get_by_id(self, entity_id: str) -> Optional[T]:
        """
        Retrieve an entity by its unique identifier.
        
        Args:
            entity_id: The unique identifier of the entity
            
        Returns:
            Optional[T]: The entity if found, None otherwise
        """
        pass
    
    @abstractmethod
    def get_all(self) -> List[T]:
        """
        Retrieve all entities.
        
        Returns:
            List[T]: List of all entities
        """
        pass
    
    @abstractmethod
    def create(self, entity: T) -> T:
        """
        Create a new entity.
        
        Args:
            entity: The entity to create
            
        Returns:
            T: The created entity with its assigned ID
        """
        pass
    
    @abstractmethod
    def update(self, entity: T) -> T:
        """
        Update an existing entity.
        
        Args:
            entity: The entity to update
            
        Returns:
            T: The updated entity
        """
        pass
    
    @abstractmethod
    def delete(self, entity_id: str) -> bool:
        """
        Delete an entity by its unique identifier.
        
        Args:
            entity_id: The unique identifier of the entity to delete
            
        Returns:
            bool: True if deletion was successful, False otherwise
        """
        pass

