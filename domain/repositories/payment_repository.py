"""
Payment Repository Interface

Defines the contract for payment data access.
"""

from abc import abstractmethod
from typing import List, Optional

from domain.entities.payment import Payment, PaymentStatus
from domain.repositories.base_repository import BaseRepository


class PaymentRepository(BaseRepository[Payment]):
    """
    Abstract repository interface for Payment entity.
    
    Extends BaseRepository with Payment-specific operations.
    """
    
    @abstractmethod
    def get_by_user_id(self, user_id: str) -> List[Payment]:
        """
        Get all payments for a specific user.
        
        Args:
            user_id: The user ID to filter by
            
        Returns:
            List[Payment]: List of user's payments
        """
        pass
    
    @abstractmethod
    def get_by_status(self, status: PaymentStatus) -> List[Payment]:
        """
        Get all payments with a specific status.
        
        Args:
            status: The status to filter by
            
        Returns:
            List[Payment]: List of payments with the status
        """
        pass
    
    @abstractmethod
    def get_by_culqi_charge_id(self, charge_id: str) -> Optional[Payment]:
        """
        Get a payment by its Culqi charge ID.
        
        Args:
            charge_id: The Culqi charge ID
            
        Returns:
            Optional[Payment]: The payment if found
        """
        pass


