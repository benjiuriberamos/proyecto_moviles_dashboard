"""
Product Entity Module

Defines the Product domain entity matching the Flutter app model.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from domain.entities.base_entity import BaseEntity


@dataclass
class Product(BaseEntity):
    """
    Product entity representing a product in the system.
    
    This entity matches the Flutter Product model structure.
    
    Attributes:
        id: Unique identifier for the product
        name: Product name
        description: Product description
        image_url: URL of the product image
        price: Product price
        category: Product category
        active: Whether the product is active/available
        created_at: Timestamp when created
        updated_at: Timestamp when last updated
    """
    
    name: str = ""
    description: str = ""
    image_url: str = ""
    price: float = 0.0
    category: str = ""
    active: bool = True
    
    def to_dict(self) -> dict:
        """
        Convert product to dictionary for Firestore.
        
        Returns:
            dict: Dictionary representation of the product
        """
        data = {
            'name': self.name,
            'description': self.description,
            'imageUrl': self.image_url,  # camelCase for Flutter compatibility
            'price': self.price,
            'category': self.category,
            'active': self.active,
        }
        
        if self.id:
            data['id'] = self.id
        if self.created_at:
            data['createdAt'] = self.created_at.isoformat()
        if self.updated_at:
            data['updatedAt'] = self.updated_at.isoformat()
            
        return data
    
    @classmethod
    def from_dict(cls, data: dict, doc_id: str = None) -> 'Product':
        """
        Create Product from Firestore document data.
        
        Args:
            data: Dictionary with product data from Firestore
            doc_id: Document ID from Firestore
            
        Returns:
            Product: Product instance
        """
        created_at = None
        updated_at = None
        
        if 'createdAt' in data and data['createdAt']:
            if isinstance(data['createdAt'], str):
                created_at = datetime.fromisoformat(data['createdAt'])
            else:
                created_at = data['createdAt']
                
        if 'updatedAt' in data and data['updatedAt']:
            if isinstance(data['updatedAt'], str):
                updated_at = datetime.fromisoformat(data['updatedAt'])
            else:
                updated_at = data['updatedAt']
        
        return cls(
            id=doc_id or data.get('id'),
            name=data.get('name', ''),
            description=data.get('description', ''),
            image_url=data.get('imageUrl', ''),
            price=float(data.get('price', 0.0)),
            category=data.get('category', ''),
            active=data.get('active', True),
            created_at=created_at,
            updated_at=updated_at,
        )
    
    def __str__(self) -> str:
        return f"{self.name} - ${self.price}"

