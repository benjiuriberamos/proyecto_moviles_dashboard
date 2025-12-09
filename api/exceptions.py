"""
Custom Exception Handler Module

Provides a standardized API response format for all exceptions.
Following Clean Architecture, this handles presentation layer errors.
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Custom exception handler for Django REST Framework.
    
    Wraps all API responses in a standardized format:
    {
        "success": false,
        "message": "Error message",
        "data": null,
        "errors": ["detailed error info"]
    }
    
    Args:
        exc: The exception that was raised
        context: The context in which the exception occurred
        
    Returns:
        Response: Standardized error response
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    if response is not None:
        custom_response_data = {
            'success': False,
            'message': get_error_message(exc),
            'data': None,
            'errors': get_error_details(response.data)
        }
        response.data = custom_response_data
    
    return response


def get_error_message(exc) -> str:
    """
    Extract a human-readable error message from an exception.
    
    Args:
        exc: The exception
        
    Returns:
        str: Human-readable error message
    """
    if hasattr(exc, 'detail'):
        if isinstance(exc.detail, str):
            return exc.detail
        elif isinstance(exc.detail, list):
            return str(exc.detail[0]) if exc.detail else "Error de validación"
        elif isinstance(exc.detail, dict):
            return "Error de validación en los datos proporcionados"
    return str(exc)


def get_error_details(data) -> list:
    """
    Extract detailed error information from response data.
    
    Args:
        data: The response data from the exception handler
        
    Returns:
        list: List of detailed error messages
    """
    errors = []
    
    if isinstance(data, dict):
        for field, messages in data.items():
            if isinstance(messages, list):
                for msg in messages:
                    errors.append(f"{field}: {msg}")
            else:
                errors.append(f"{field}: {messages}")
    elif isinstance(data, list):
        errors = [str(item) for item in data]
    else:
        errors = [str(data)]
    
    return errors


class APIResponse:
    """
    Utility class for creating standardized API responses.
    
    Follows the Single Responsibility Principle by handling only
    response formatting.
    """
    
    @staticmethod
    def success(data=None, message: str = "Operación exitosa", 
                status_code: int = status.HTTP_200_OK) -> Response:
        """
        Create a successful API response.
        
        Args:
            data: The response data
            message: Success message
            status_code: HTTP status code
            
        Returns:
            Response: Formatted success response
        """
        return Response({
            'success': True,
            'message': message,
            'data': data,
            'errors': None
        }, status=status_code)
    
    @staticmethod
    def error(message: str = "Error en la operación", 
              errors: list = None,
              status_code: int = status.HTTP_400_BAD_REQUEST) -> Response:
        """
        Create an error API response.
        
        Args:
            message: Error message
            errors: List of detailed errors
            status_code: HTTP status code
            
        Returns:
            Response: Formatted error response
        """
        return Response({
            'success': False,
            'message': message,
            'data': None,
            'errors': errors or []
        }, status=status_code)

