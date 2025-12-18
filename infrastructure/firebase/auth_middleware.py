"""
Firebase Authentication Middleware

Provides utilities for validating Firebase Authentication tokens.
"""

from typing import Dict, Optional
from firebase_admin import auth
from rest_framework.request import Request
from api.exceptions import APIResponse
from rest_framework import status


class FirebaseAuthMiddleware:
    """
    Middleware for validating Firebase Authentication tokens.
    
    This class provides methods to extract and validate Firebase ID tokens
    from request headers.
    """
    
    @staticmethod
    def get_token_from_header(request: Request) -> Optional[str]:
        """
        Extract the Firebase ID token from the Authorization header.
        
        Args:
            request: The HTTP request object
            
        Returns:
            The token string if found, None otherwise
        """
        auth_header = request.headers.get('Authorization', '')
        
        if auth_header.startswith('Bearer '):
            return auth_header.split('Bearer ')[1]
        
        return None
    
    @staticmethod
    def verify_token(token: str) -> tuple[bool, Optional[Dict], Optional[str]]:
        """
        Verify a Firebase ID token.
        
        Args:
            token: The Firebase ID token to verify
            
        Returns:
            A tuple of (is_valid, decoded_token, error_message)
        """
        try:
            decoded_token = auth.verify_id_token(token)
            return True, decoded_token, None
        except auth.InvalidIdTokenError:
            return False, None, "Token inválido"
        except auth.ExpiredIdTokenError:
            return False, None, "Token expirado"
        except auth.RevokedIdTokenError:
            return False, None, "Token revocado"
        except Exception as e:
            return False, None, f"Error al verificar token: {str(e)}"
    
    @staticmethod
    def authenticate_request(request: Request) -> tuple[bool, Optional[Dict], Optional[APIResponse]]:
        """
        Authenticate a request using Firebase ID token.
        
        Args:
            request: The HTTP request object
            
        Returns:
            A tuple of (is_authenticated, decoded_token, error_response)
            If authentication fails, error_response will contain the appropriate error response
        """
        token = FirebaseAuthMiddleware.get_token_from_header(request)
        
        if not token:
            error_response = APIResponse.error(
                message="Token de autenticación no proporcionado",
                errors=["El header Authorization con formato 'Bearer <token>' es requerido"],
                status_code=status.HTTP_401_UNAUTHORIZED
            )
            return False, None, error_response
        
        is_valid, decoded_token, error_message = FirebaseAuthMiddleware.verify_token(token)
        
        if not is_valid:
            error_response = APIResponse.error(
                message="Autenticación fallida",
                errors=[error_message],
                status_code=status.HTTP_401_UNAUTHORIZED
            )
            return False, None, error_response
        
        return True, decoded_token, None
