"""
Firestore Product Repository Implementation

Implements the ProductRepository interface using Firebase Firestore.
"""

from datetime import datetime
from typing import List, Optional

from domain.entities.product import Product
from domain.repositories.product_repository import ProductRepository
from infrastructure.firebase import FirebaseClient


class FirestoreProductRepository(ProductRepository):
    """
    Firestore implementation of ProductRepository.
    
    Handles all CRUD operations for products in Firestore.
    """
    
    COLLECTION_NAME = 'products'
    
    def __init__(self, firebase_client: FirebaseClient = None):
        """
        Initialize the repository with Firebase client.
        
        Args:
            firebase_client: Optional Firebase client instance
        """
        self._firebase_client = firebase_client or FirebaseClient()
        self._collection = self._firebase_client.get_collection(self.COLLECTION_NAME)
    
    def get_by_id(self, entity_id: str) -> Optional[Product]:
        """
        Get a product by its ID.
        
        Args:
            entity_id: The product document ID
            
        Returns:
            Optional[Product]: The product if found, None otherwise
        """
        doc = self._collection.document(entity_id).get()
        
        if doc.exists:
            return Product.from_dict(doc.to_dict(), doc.id)
        return None
    
    def get_all(self) -> List[Product]:
        """
        Get all products from Firestore.
        
        Returns:
            List[Product]: List of all products
        """
        products = []
        docs = self._collection.stream()
        
        for doc in docs:
            products.append(Product.from_dict(doc.to_dict(), doc.id))
        
        return products
    
    def create(self, entity: Product) -> Product:
        """
        Create a new product in Firestore.
        
        Args:
            entity: The product to create
            
        Returns:
            Product: The created product with its ID
        """
        entity.created_at = datetime.now()
        entity.updated_at = datetime.now()
        
        data = entity.to_dict()
        
        # Remove id from data as Firestore will generate it
        if 'id' in data:
            del data['id']
        
        doc_ref = self._collection.add(data)
        entity.id = doc_ref[1].id
        
        return entity
    
    def update(self, entity: Product) -> Product:
        """
        Update an existing product in Firestore.
        
        Args:
            entity: The product to update
            
        Returns:
            Product: The updated product
        """
        if not entity.id:
            raise ValueError("Cannot update product without ID")
        
        entity.updated_at = datetime.now()
        
        data = entity.to_dict()
        
        # Remove id from data for update
        if 'id' in data:
            del data['id']
        
        self._collection.document(entity.id).update(data)
        
        return entity
    
    def delete(self, entity_id: str) -> bool:
        """
        Delete a product from Firestore.
        
        Args:
            entity_id: The ID of the product to delete
            
        Returns:
            bool: True if deletion was successful
        """
        try:
            self._collection.document(entity_id).delete()
            return True
        except Exception:
            return False
    
    def get_by_category(self, category: str) -> List[Product]:
        """
        Get all products in a specific category.
        
        Args:
            category: The category to filter by
            
        Returns:
            List[Product]: List of products in the category
        """
        products = []
        docs = self._collection.where('category', '==', category).stream()
        
        for doc in docs:
            products.append(Product.from_dict(doc.to_dict(), doc.id))
        
        return products
    
    def search_by_name(self, name: str) -> List[Product]:
        """
        Search products by name (case-insensitive partial match).
        
        Note: Firestore doesn't support native text search,
        so this fetches all and filters in memory.
        For production, consider using Algolia or ElasticSearch.
        
        Args:
            name: The name to search for
            
        Returns:
            List[Product]: List of matching products
        """
        products = self.get_all()
        search_term = name.lower()
        
        return [p for p in products if search_term in p.name.lower()]
    
    def get_categories(self) -> List[str]:
        """
        Get all unique categories.
        
        Returns:
            List[str]: List of unique category names
        """
        products = self.get_all()
        categories = set(p.category for p in products if p.category)
        return sorted(list(categories))

