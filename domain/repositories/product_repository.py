"""
Product Repository Interface

Defines the contract for product data access.
"""

from abc import abstractmethod
from typing import List, Optional

from domain.entities.product import Product
from domain.repositories.base_repository import BaseRepository


class ProductRepository(BaseRepository[Product]):
    """
    Abstract repository interface for Product entity.
    
    Extends BaseRepository with Product-specific operations.
    """
    
    @abstractmethod
    def get_by_category(self, category: str) -> List[Product]:
        """
        Get all products in a specific category.
        
        Args:
            category: The category to filter by
            
        Returns:
            List[Product]: List of products in the category
        """
        pass
    
    @abstractmethod
    def search_by_name(self, name: str) -> List[Product]:
        """
        Search products by name.
        
        Args:
            name: The name to search for
            
        Returns:
            List[Product]: List of matching products
        """
        pass

