"""
Payment Views Module

REST API endpoints for payment processing.
Following Clean Architecture - presentation layer.
"""

from rest_framework.views import APIView
from rest_framework import status

from api.exceptions import APIResponse
from application.services.payment_service import PaymentService


class CreatePaymentView(APIView):
    """
    Endpoint for creating a new payment.
    
    POST /api/v1/payments/
    
    Request body:
    {
        "token": "tkn_live_xxxxx",  // Culqi token from frontend
        "amount": 5000,             // Amount in cents (5000 = 50.00 PEN)
        "email": "cliente@email.com",
        "currency": "PEN",          // Optional, default: PEN
        "description": "Compra de producto",
        "product_id": "abc123",     // Optional
        "user_id": "user123",       // Optional
        "metadata": {}              // Optional
    }
    """
    
    def post(self, request):
        """Process a new payment."""
        # Extract data from request
        token = request.data.get('token')
        amount = request.data.get('amount')
        email = request.data.get('email')
        currency = request.data.get('currency', 'PEN')
        description = request.data.get('description', '')
        product_id = request.data.get('product_id')
        user_id = request.data.get('user_id')
        metadata = request.data.get('metadata', {})
        
        # Validate required fields
        if not token:
            return APIResponse.error(
                message="El token de pago es requerido",
                errors=["token: Este campo es requerido"],
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        
        if not amount:
            return APIResponse.error(
                message="El monto es requerido",
                errors=["amount: Este campo es requerido"],
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        
        if not email:
            return APIResponse.error(
                message="El email es requerido",
                errors=["email: Este campo es requerido"],
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        
        try:
            amount = int(amount)
        except (ValueError, TypeError):
            return APIResponse.error(
                message="El monto debe ser un número entero en centavos",
                errors=["amount: Debe ser un número entero"],
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        
        # Process payment
        try:
            payment_service = PaymentService()
            result = payment_service.process_payment(
                token=token,
                amount=amount,
                email=email,
                currency=currency,
                description=description,
                user_id=user_id,
                product_id=product_id,
                metadata=metadata,
            )
            
            if result.success:
                return APIResponse.success(
                    data={
                        'payment_id': result.payment.id,
                        'culqi_charge_id': result.payment.culqi_charge_id,
                        'amount': result.payment.amount,
                        'amount_decimal': result.payment.amount_decimal,
                        'currency': result.payment.currency,
                        'status': result.payment.status.value,
                        'email': result.payment.email,
                    },
                    message=result.message,
                    status_code=status.HTTP_201_CREATED,
                )
            else:
                return APIResponse.error(
                    message=result.message,
                    errors=[result.error_code] if result.error_code else [],
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
                
        except ValueError as e:
            # Configuration error (missing Culqi keys, etc.)
            return APIResponse.error(
                message="Error de configuración del servicio de pagos",
                errors=[str(e)],
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        except Exception as e:
            return APIResponse.error(
                message="Error interno al procesar el pago",
                errors=[str(e)],
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class PaymentDetailView(APIView):
    """
    Endpoint for getting payment details.
    
    GET /api/v1/payments/<payment_id>/
    """
    
    def get(self, request, payment_id):
        """Get payment details."""
        try:
            payment_service = PaymentService()
            payment = payment_service.get_payment(payment_id)
            
            if not payment:
                return APIResponse.error(
                    message="Pago no encontrado",
                    errors=["payment_id: No existe un pago con este ID"],
                    status_code=status.HTTP_404_NOT_FOUND,
                )
            
            return APIResponse.success(
                data={
                    'id': payment.id,
                    'culqi_charge_id': payment.culqi_charge_id,
                    'amount': payment.amount,
                    'amount_decimal': payment.amount_decimal,
                    'currency': payment.currency,
                    'email': payment.email,
                    'description': payment.description,
                    'status': payment.status.value,
                    'product_id': payment.product_id,
                    'user_id': payment.user_id,
                    'created_at': payment.created_at.isoformat() if payment.created_at else None,
                    'error_message': payment.error_message,
                },
                message="Pago encontrado",
            )
            
        except Exception as e:
            return APIResponse.error(
                message="Error al obtener el pago",
                errors=[str(e)],
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class RefundPaymentView(APIView):
    """
    Endpoint for refunding a payment.
    
    POST /api/v1/payments/<payment_id>/refund/
    
    Request body:
    {
        "reason": "solicitud_comprador"  // Optional
    }
    """
    
    def post(self, request, payment_id):
        """Process a refund."""
        reason = request.data.get('reason', 'solicitud_comprador')
        
        try:
            payment_service = PaymentService()
            result = payment_service.refund_payment(
                payment_id=payment_id,
                reason=reason,
            )
            
            if result.success:
                return APIResponse.success(
                    data={
                        'payment_id': result.payment.id,
                        'status': result.payment.status.value,
                        'amount_refunded': result.payment.amount,
                    },
                    message=result.message,
                )
            else:
                return APIResponse.error(
                    message=result.message,
                    errors=[result.error_code] if result.error_code else [],
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
                
        except Exception as e:
            return APIResponse.error(
                message="Error al procesar el reembolso",
                errors=[str(e)],
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class UserPaymentsView(APIView):
    """
    Endpoint for getting user's payment history.
    
    GET /api/v1/payments/user/<user_id>/
    """
    
    def get(self, request, user_id):
        """Get all payments for a user."""
        try:
            payment_service = PaymentService()
            payments = payment_service.get_user_payments(user_id)
            
            payments_data = [
                {
                    'id': p.id,
                    'amount': p.amount,
                    'amount_decimal': p.amount_decimal,
                    'currency': p.currency,
                    'status': p.status.value,
                    'description': p.description,
                    'product_id': p.product_id,
                    'created_at': p.created_at.isoformat() if p.created_at else None,
                }
                for p in payments
            ]
            
            return APIResponse.success(
                data={
                    'user_id': user_id,
                    'total_payments': len(payments_data),
                    'payments': payments_data,
                },
                message=f"Se encontraron {len(payments_data)} pagos",
            )
            
        except Exception as e:
            return APIResponse.error(
                message="Error al obtener los pagos del usuario",
                errors=[str(e)],
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


