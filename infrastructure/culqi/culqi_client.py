"""
Culqi Client Module

Handles all interactions with the Culqi payment gateway API.
Following Single Responsibility Principle - only handles Culqi communication.
"""

import os
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class CulqiEnvironment(str, Enum):
    """Culqi API environments."""
    SANDBOX = "https://api.culqi.com/v2"
    PRODUCTION = "https://api.culqi.com/v2"


@dataclass
class CulqiChargeResponse:
    """
    Response from Culqi charge creation.
    
    Attributes:
        success: Whether the charge was successful
        charge_id: Culqi's charge ID
        reference_code: Reference code for the transaction
        amount: Amount charged in cents
        currency: Currency code
        status: Charge status from Culqi
        error_code: Error code if failed
        error_message: Error message if failed
        raw_response: Complete raw response from Culqi
    """
    success: bool
    charge_id: Optional[str] = None
    reference_code: Optional[str] = None
    amount: int = 0
    currency: str = "PEN"
    status: Optional[str] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    raw_response: Optional[Dict[str, Any]] = None


class CulqiClient:
    """
    Client for interacting with Culqi payment gateway.
    
    This class handles:
    - Creating charges
    - Refunding charges
    - Getting charge details
    
    Important: The SECRET_KEY must NEVER be exposed in frontend apps.
    """
    
    def __init__(self, secret_key: str = None, public_key: str = None):
        """
        Initialize Culqi client.
        
        Args:
            secret_key: Culqi secret key (for server-side operations)
            public_key: Culqi public key (for reference)
        """
        self._secret_key = secret_key or os.getenv('CULQI_SECRET_KEY')
        self._public_key = public_key or os.getenv('CULQI_PUBLIC_KEY')
        self._base_url = CulqiEnvironment.PRODUCTION.value
        
        if not self._secret_key:
            raise ValueError(
                "CULQI_SECRET_KEY environment variable is not set. "
                "Please set it in your .env file."
            )
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for Culqi API requests."""
        return {
            "Authorization": f"Bearer {self._secret_key}",
            "Content-Type": "application/json",
        }
    
    def create_charge(
        self,
        amount: int,
        currency_code: str,
        email: str,
        source_id: str,
        description: str = "",
        capture: bool = True,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> CulqiChargeResponse:
        """
        Create a charge in Culqi.
        
        Args:
            amount: Amount in cents (e.g., 5000 = 50.00 PEN)
            currency_code: Currency code ('PEN', 'USD')
            email: Customer's email
            source_id: Culqi token from frontend
            description: Charge description
            capture: Whether to capture immediately (default True)
            metadata: Additional metadata
            
        Returns:
            CulqiChargeResponse: Response with charge details
        """
        payload = {
            "amount": amount,
            "currency_code": currency_code,
            "email": email,
            "source_id": source_id,
            "capture": capture,
        }
        
        if description:
            payload["description"] = description
        
        if metadata:
            payload["metadata"] = metadata
        
        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    f"{self._base_url}/charges",
                    headers=self._get_headers(),
                    json=payload,
                )
                
                data = response.json()
                
                if response.status_code in [200, 201]:
                    logger.info(f"Culqi charge created successfully: {data.get('id')}")
                    return CulqiChargeResponse(
                        success=True,
                        charge_id=data.get("id"),
                        reference_code=data.get("reference_code"),
                        amount=data.get("amount", amount),
                        currency=data.get("currency_code", currency_code),
                        status=data.get("outcome", {}).get("type", "authorized"),
                        raw_response=data,
                    )
                else:
                    error_msg = data.get("user_message", data.get("merchant_message", "Error desconocido"))
                    logger.error(f"Culqi charge failed: {error_msg}")
                    return CulqiChargeResponse(
                        success=False,
                        error_code=data.get("type"),
                        error_message=error_msg,
                        raw_response=data,
                    )
                    
        except httpx.TimeoutException:
            logger.error("Culqi request timeout")
            return CulqiChargeResponse(
                success=False,
                error_code="timeout",
                error_message="La solicitud a Culqi excedió el tiempo de espera",
            )
        except Exception as e:
            logger.error(f"Culqi request error: {str(e)}")
            return CulqiChargeResponse(
                success=False,
                error_code="connection_error",
                error_message=f"Error de conexión con Culqi: {str(e)}",
            )
    
    def get_charge(self, charge_id: str) -> Optional[Dict[str, Any]]:
        """
        Get charge details from Culqi.
        
        Args:
            charge_id: Culqi charge ID
            
        Returns:
            Optional[Dict]: Charge details or None if not found
        """
        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.get(
                    f"{self._base_url}/charges/{charge_id}",
                    headers=self._get_headers(),
                )
                
                if response.status_code == 200:
                    return response.json()
                return None
                
        except Exception as e:
            logger.error(f"Error getting Culqi charge: {str(e)}")
            return None
    
    def refund_charge(
        self,
        charge_id: str,
        amount: int,
        reason: str = "solicitud_comprador",
    ) -> CulqiChargeResponse:
        """
        Refund a charge in Culqi.
        
        Args:
            charge_id: Culqi charge ID to refund
            amount: Amount to refund in cents
            reason: Reason for refund
            
        Returns:
            CulqiChargeResponse: Response with refund details
        """
        payload = {
            "charge_id": charge_id,
            "amount": amount,
            "reason": reason,
        }
        
        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    f"{self._base_url}/refunds",
                    headers=self._get_headers(),
                    json=payload,
                )
                
                data = response.json()
                
                if response.status_code in [200, 201]:
                    logger.info(f"Culqi refund created: {data.get('id')}")
                    return CulqiChargeResponse(
                        success=True,
                        charge_id=data.get("id"),
                        amount=data.get("amount", amount),
                        status="refunded",
                        raw_response=data,
                    )
                else:
                    error_msg = data.get("user_message", "Error al procesar reembolso")
                    return CulqiChargeResponse(
                        success=False,
                        error_code=data.get("type"),
                        error_message=error_msg,
                        raw_response=data,
                    )
                    
        except Exception as e:
            logger.error(f"Culqi refund error: {str(e)}")
            return CulqiChargeResponse(
                success=False,
                error_code="connection_error",
                error_message=f"Error de conexión: {str(e)}",
            )


