"""
Payment Entity Module

Defines the Payment domain entity for transaction records.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from enum import Enum

from domain.entities.base_entity import BaseEntity


class PaymentStatus(str, Enum):
    """Enumeration of possible payment statuses."""
    PENDING = "pending"
    AUTHORIZED = "authorized"
    CAPTURED = "captured"
    DECLINED = "declined"
    VOIDED = "voided"
    REFUNDED = "refunded"
    EXPIRED = "expired"


@dataclass
class Payment(BaseEntity):
    """
    Payment entity representing a transaction in the system.
    
    Attributes:
        id: Unique identifier (Firestore document ID)
        culqi_charge_id: Culqi's charge ID
        amount: Amount in cents (e.g., 5000 = 50.00)
        currency: Currency code (e.g., 'PEN', 'USD')
        email: Customer's email
        description: Payment description
        status: Payment status
        source_id: Culqi token or source ID
        user_id: Optional user ID if authenticated
        product_id: Optional product ID being purchased
        metadata: Additional metadata
        error_message: Error message if payment failed
        created_at: Timestamp when created
        updated_at: Timestamp when last updated
    """
    
    culqi_charge_id: Optional[str] = None
    amount: int = 0  # Amount in cents
    currency: str = "PEN"
    email: str = ""
    description: str = ""
    status: PaymentStatus = PaymentStatus.PENDING
    source_id: str = ""  # Culqi token
    user_id: Optional[str] = None
    product_id: Optional[str] = None
    metadata: Optional[dict] = None
    error_message: Optional[str] = None
    
    def to_dict(self) -> dict:
        """
        Convert payment to dictionary for Firestore.
        
        Returns:
            dict: Dictionary representation of the payment
        """
        data = {
            'culqiChargeId': self.culqi_charge_id,
            'amount': self.amount,
            'currency': self.currency,
            'email': self.email,
            'description': self.description,
            'status': self.status.value if isinstance(self.status, PaymentStatus) else self.status,
            'sourceId': self.source_id,
            'userId': self.user_id,
            'productId': self.product_id,
            'metadata': self.metadata or {},
            'errorMessage': self.error_message,
        }
        
        if self.id:
            data['id'] = self.id
        if self.created_at:
            data['createdAt'] = self.created_at.isoformat()
        if self.updated_at:
            data['updatedAt'] = self.updated_at.isoformat()
            
        return data
    
    @classmethod
    def from_dict(cls, data: dict, doc_id: str = None) -> 'Payment':
        """
        Create Payment from Firestore document data.
        
        Args:
            data: Dictionary with payment data from Firestore
            doc_id: Document ID from Firestore
            
        Returns:
            Payment: Payment instance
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
        
        status_value = data.get('status', 'pending')
        try:
            status = PaymentStatus(status_value)
        except ValueError:
            status = PaymentStatus.PENDING
        
        return cls(
            id=doc_id or data.get('id'),
            culqi_charge_id=data.get('culqiChargeId'),
            amount=int(data.get('amount', 0)),
            currency=data.get('currency', 'PEN'),
            email=data.get('email', ''),
            description=data.get('description', ''),
            status=status,
            source_id=data.get('sourceId', ''),
            user_id=data.get('userId'),
            product_id=data.get('productId'),
            metadata=data.get('metadata'),
            error_message=data.get('errorMessage'),
            created_at=created_at,
            updated_at=updated_at,
        )
    
    @property
    def amount_decimal(self) -> float:
        """Get amount as decimal (e.g., 5000 cents = 50.00)."""
        return self.amount / 100
    
    def __str__(self) -> str:
        return f"Payment {self.id} - {self.amount_decimal} {self.currency} ({self.status.value})"


