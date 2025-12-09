"""
Firestore Payment Repository Implementation

Implements the PaymentRepository interface using Firebase Firestore.
"""

from datetime import datetime
from typing import List, Optional

from domain.entities.payment import Payment, PaymentStatus
from domain.repositories.payment_repository import PaymentRepository
from infrastructure.firebase import FirebaseClient


class FirestorePaymentRepository(PaymentRepository):
    """
    Firestore implementation of PaymentRepository.
    
    Handles all CRUD operations for payments in Firestore.
    """
    
    COLLECTION_NAME = 'payments'
    
    def __init__(self, firebase_client: FirebaseClient = None):
        """
        Initialize the repository with Firebase client.
        
        Args:
            firebase_client: Optional Firebase client instance
        """
        self._firebase_client = firebase_client or FirebaseClient()
        self._collection = self._firebase_client.get_collection(self.COLLECTION_NAME)
    
    def get_by_id(self, entity_id: str) -> Optional[Payment]:
        """
        Get a payment by its ID.
        
        Args:
            entity_id: The payment document ID
            
        Returns:
            Optional[Payment]: The payment if found, None otherwise
        """
        doc = self._collection.document(entity_id).get()
        
        if doc.exists:
            return Payment.from_dict(doc.to_dict(), doc.id)
        return None
    
    def get_all(self) -> List[Payment]:
        """
        Get all payments from Firestore.
        
        Returns:
            List[Payment]: List of all payments
        """
        payments = []
        docs = self._collection.order_by('createdAt', direction='DESCENDING').stream()
        
        for doc in docs:
            payments.append(Payment.from_dict(doc.to_dict(), doc.id))
        
        return payments
    
    def create(self, entity: Payment) -> Payment:
        """
        Create a new payment in Firestore.
        
        Args:
            entity: The payment to create
            
        Returns:
            Payment: The created payment with its ID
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
    
    def update(self, entity: Payment) -> Payment:
        """
        Update an existing payment in Firestore.
        
        Args:
            entity: The payment to update
            
        Returns:
            Payment: The updated payment
        """
        if not entity.id:
            raise ValueError("Cannot update payment without ID")
        
        entity.updated_at = datetime.now()
        
        data = entity.to_dict()
        
        # Remove id from data for update
        if 'id' in data:
            del data['id']
        
        self._collection.document(entity.id).update(data)
        
        return entity
    
    def delete(self, entity_id: str) -> bool:
        """
        Delete a payment from Firestore.
        
        Args:
            entity_id: The ID of the payment to delete
            
        Returns:
            bool: True if deletion was successful
        """
        try:
            self._collection.document(entity_id).delete()
            return True
        except Exception:
            return False
    
    def get_by_user_id(self, user_id: str) -> List[Payment]:
        """
        Get all payments for a specific user.
        
        Args:
            user_id: The user ID to filter by
            
        Returns:
            List[Payment]: List of user's payments
        """
        payments = []
        docs = self._collection.where('userId', '==', user_id).order_by(
            'createdAt', direction='DESCENDING'
        ).stream()
        
        for doc in docs:
            payments.append(Payment.from_dict(doc.to_dict(), doc.id))
        
        return payments
    
    def get_by_status(self, status: PaymentStatus) -> List[Payment]:
        """
        Get all payments with a specific status.
        
        Args:
            status: The status to filter by
            
        Returns:
            List[Payment]: List of payments with the status
        """
        payments = []
        status_value = status.value if isinstance(status, PaymentStatus) else status
        docs = self._collection.where('status', '==', status_value).stream()
        
        for doc in docs:
            payments.append(Payment.from_dict(doc.to_dict(), doc.id))
        
        return payments
    
    def get_by_culqi_charge_id(self, charge_id: str) -> Optional[Payment]:
        """
        Get a payment by its Culqi charge ID.
        
        Args:
            charge_id: The Culqi charge ID
            
        Returns:
            Optional[Payment]: The payment if found
        """
        docs = self._collection.where('culqiChargeId', '==', charge_id).limit(1).stream()
        
        for doc in docs:
            return Payment.from_dict(doc.to_dict(), doc.id)
        
        return None


