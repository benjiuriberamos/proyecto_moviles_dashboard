"""
Payment Service Module

Application layer service for handling payment operations.
Orchestrates between Culqi client and Payment repository.
"""

import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass

from domain.entities.payment import Payment, PaymentStatus
from domain.repositories.payment_repository import PaymentRepository
from infrastructure.culqi.culqi_client import CulqiClient, CulqiChargeResponse
from infrastructure.repositories.firestore_payment_repository import FirestorePaymentRepository

logger = logging.getLogger(__name__)


@dataclass
class PaymentResult:
    """
    Result of a payment operation.
    
    Attributes:
        success: Whether the operation was successful
        payment: The payment entity if successful
        message: Human-readable message
        error_code: Error code if failed
    """
    success: bool
    payment: Optional[Payment] = None
    message: str = ""
    error_code: Optional[str] = None


class PaymentService:
    """
    Service for processing payments.
    
    This service:
    - Validates payment requests
    - Processes payments through Culqi
    - Stores payment records in Firestore
    - Handles refunds
    
    Following Single Responsibility: only handles payment logic.
    """
    
    def __init__(
        self,
        culqi_client: CulqiClient = None,
        payment_repository: PaymentRepository = None,
    ):
        """
        Initialize payment service with dependencies.
        
        Args:
            culqi_client: Culqi client for payment processing
            payment_repository: Repository for storing payments
        """
        self._culqi_client = culqi_client
        self._payment_repository = payment_repository
    
    @property
    def culqi_client(self) -> CulqiClient:
        """Lazy initialization of Culqi client."""
        if self._culqi_client is None:
            self._culqi_client = CulqiClient()
        return self._culqi_client
    
    @property
    def payment_repository(self) -> PaymentRepository:
        """Lazy initialization of payment repository."""
        if self._payment_repository is None:
            self._payment_repository = FirestorePaymentRepository()
        return self._payment_repository
    
    def process_payment(
        self,
        token: str,
        amount: int,
        email: str,
        currency: str = "PEN",
        description: str = "",
        user_id: Optional[str] = None,
        product_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> PaymentResult:
        """
        Process a payment through Culqi.
        
        Args:
            token: Culqi token from frontend
            amount: Amount in cents (e.g., 5000 = 50.00)
            email: Customer's email
            currency: Currency code ('PEN', 'USD')
            description: Payment description
            user_id: Optional user ID
            product_id: Optional product ID
            metadata: Additional metadata
            
        Returns:
            PaymentResult: Result of the payment operation
        """
        # Validate inputs
        if not token:
            return PaymentResult(
                success=False,
                message="El token de pago es requerido",
                error_code="missing_token",
            )
        
        if amount < 300:  # Culqi minimum is 3.00 PEN
            return PaymentResult(
                success=False,
                message="El monto mínimo es 3.00 PEN",
                error_code="invalid_amount",
            )
        
        if not email:
            return PaymentResult(
                success=False,
                message="El email es requerido",
                error_code="missing_email",
            )
        
        # Create pending payment record
        payment = Payment(
            amount=amount,
            currency=currency,
            email=email,
            description=description,
            status=PaymentStatus.PENDING,
            source_id=token,
            user_id=user_id,
            product_id=product_id,
            metadata=metadata,
        )
        
        try:
            # Save pending payment first
            payment = self.payment_repository.create(payment)
            logger.info(f"Created pending payment: {payment.id}")
            
            # Process with Culqi
            culqi_response = self.culqi_client.create_charge(
                amount=amount,
                currency_code=currency,
                email=email,
                source_id=token,
                description=description,
                metadata=metadata,
            )
            
            if culqi_response.success:
                # Update payment with Culqi response
                payment.culqi_charge_id = culqi_response.charge_id
                payment.status = PaymentStatus.CAPTURED
                self.payment_repository.update(payment)
                
                logger.info(f"Payment captured: {payment.id}, Culqi: {culqi_response.charge_id}")
                
                return PaymentResult(
                    success=True,
                    payment=payment,
                    message="Pago procesado exitosamente",
                )
            else:
                # Update payment with error
                payment.status = PaymentStatus.DECLINED
                payment.error_message = culqi_response.error_message
                self.payment_repository.update(payment)
                
                logger.warning(f"Payment declined: {payment.id}, Error: {culqi_response.error_message}")
                
                return PaymentResult(
                    success=False,
                    payment=payment,
                    message=culqi_response.error_message or "Pago rechazado",
                    error_code=culqi_response.error_code,
                )
                
        except Exception as e:
            logger.error(f"Payment processing error: {str(e)}")
            
            # Try to update payment status if we have an ID
            if payment.id:
                try:
                    payment.status = PaymentStatus.DECLINED
                    payment.error_message = str(e)
                    self.payment_repository.update(payment)
                except Exception:
                    pass
            
            return PaymentResult(
                success=False,
                message=f"Error al procesar el pago: {str(e)}",
                error_code="processing_error",
            )
    
    def refund_payment(self, payment_id: str, reason: str = "") -> PaymentResult:
        """
        Refund a payment.
        
        Args:
            payment_id: ID of the payment to refund
            reason: Reason for the refund
            
        Returns:
            PaymentResult: Result of the refund operation
        """
        try:
            # Get the payment
            payment = self.payment_repository.get_by_id(payment_id)
            
            if not payment:
                return PaymentResult(
                    success=False,
                    message="Pago no encontrado",
                    error_code="payment_not_found",
                )
            
            if payment.status != PaymentStatus.CAPTURED:
                return PaymentResult(
                    success=False,
                    message="Solo se pueden reembolsar pagos capturados",
                    error_code="invalid_status",
                )
            
            if not payment.culqi_charge_id:
                return PaymentResult(
                    success=False,
                    message="El pago no tiene ID de Culqi",
                    error_code="missing_charge_id",
                )
            
            # Process refund with Culqi
            refund_response = self.culqi_client.refund_charge(
                charge_id=payment.culqi_charge_id,
                amount=payment.amount,
                reason=reason or "solicitud_comprador",
            )
            
            if refund_response.success:
                payment.status = PaymentStatus.REFUNDED
                self.payment_repository.update(payment)
                
                return PaymentResult(
                    success=True,
                    payment=payment,
                    message="Reembolso procesado exitosamente",
                )
            else:
                return PaymentResult(
                    success=False,
                    payment=payment,
                    message=refund_response.error_message or "Error al procesar reembolso",
                    error_code=refund_response.error_code,
                )
                
        except Exception as e:
            logger.error(f"Refund error: {str(e)}")
            return PaymentResult(
                success=False,
                message=f"Error al procesar reembolso: {str(e)}",
                error_code="refund_error",
            )
    
    def get_payment(self, payment_id: str) -> Optional[Payment]:
        """
        Get a payment by ID.
        
        Args:
            payment_id: Payment ID
            
        Returns:
            Optional[Payment]: The payment if found
        """
        return self.payment_repository.get_by_id(payment_id)
    
    def get_user_payments(self, user_id: str) -> list:
        """
        Get all payments for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            list: List of user's payments
        """
        return self.payment_repository.get_by_user_id(user_id)


