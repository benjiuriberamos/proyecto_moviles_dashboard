"""
Chat Views Module

Contains the chat endpoint that validates Firebase tokens and forwards
requests to the external chat API.
"""

from rest_framework.views import APIView
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response

from api.exceptions import APIResponse
from infrastructure.firebase.auth_middleware import FirebaseAuthMiddleware
from infrastructure.chat_api_client import ChatAPIClient

import httpx


class ChatView(APIView):
    """
    Chat Endpoint.
    
    Receives chat messages, validates Firebase authentication,
    and forwards requests to the external chat API.
    
    POST /api/chat/
    Headers:
        Authorization: Bearer <firebase_id_token>
    Body:
        {
            "sessionId": "string",
            "message": "string"
        }
    
    Response:
        {
            "success": true,
            "data": {
                "output": "string"
            },
            "message": "Mensaje procesado exitosamente"
        }
    """
    
    def post(self, request: Request) -> Response:
        """
        Handle POST request for chat messages.
        
        Args:
            request: The HTTP request containing sessionId and message
            
        Returns:
            Response: The chat API response or error
        """
        # Authenticate the request using Firebase token
        # is_authenticated, decoded_token, error_response = (
        #     FirebaseAuthMiddleware.authenticate_request(request)
        # )
        
        # if not is_authenticated:
        #     return error_response
        
        # Validate request body
        session_id = request.data.get('sessionId')
        message = request.data.get('message')
        
        if not session_id:
            return APIResponse.error(
                message="Datos inválidos",
                errors=["El campo 'sessionId' es requerido"],
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        if not message:
            return APIResponse.error(
                message="Datos inválidos",
                errors=["El campo 'message' es requerido"],
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        # Forward request to chat API
        try:
            chat_client = ChatAPIClient()
            response_data = chat_client.send_message_sync(
                session_id=session_id,
                message=message
            )
            
            print(response_data)
            # Validate that the response contains 'output'
            if response_data and 'output' not in response_data[0]:
                return APIResponse.error(
                    message="Respuesta inválida del servicio de chat",
                    errors=["La respuesta no contiene el campo 'output'"],
                    status_code=status.HTTP_502_BAD_GATEWAY
                )
            
            # Return the response from the chat API
            return APIResponse.success(
                data=response_data,
                message="Mensaje procesado exitosamente",
                status_code=status.HTTP_200_OK
            )
            
        except ValueError as e:
            # Configuration error
            return APIResponse.error(
                message="Error de configuración del servicio de chat",
                errors=[str(e)],
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        except httpx.HTTPStatusError as e:
            # HTTP error from chat API
            error_detail = f"Error del servicio de chat: {e.response.status_code}"
            try:
                error_body = e.response.json()
                error_detail += f" - {error_body}"
            except:
                error_detail += f" - {e.response.text}"
            
            return APIResponse.error(
                message="Error al comunicarse con el servicio de chat",
                errors=[error_detail],
                status_code=status.HTTP_502_BAD_GATEWAY
            )
        
        except httpx.TimeoutException:
            # Timeout error
            return APIResponse.error(
                message="Tiempo de espera agotado",
                errors=["El servicio de chat no respondió a tiempo"],
                status_code=status.HTTP_504_GATEWAY_TIMEOUT
            )
        
        except httpx.RequestError as e:
            # Network or connection error
            return APIResponse.error(
                message="Error de conexión con el servicio de chat",
                errors=[str(e)],
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        
        except Exception as e:
            # Unexpected error
            return APIResponse.error(
                message="Error inesperado al procesar el mensaje",
                errors=[str(e)],
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
