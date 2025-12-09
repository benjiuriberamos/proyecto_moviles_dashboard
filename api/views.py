"""
API Views Module

Contains the REST API endpoints following Clean Architecture principles.
Views act as controllers in the presentation layer.
"""

from rest_framework.views import APIView
from rest_framework import status
from django.utils import timezone

from api.exceptions import APIResponse


class HealthCheckView(APIView):
    """
    Health Check Endpoint.
    
    Provides a simple GET endpoint to verify the API is running correctly.
    This follows the Single Responsibility Principle - only handles health checks.
    """
    
    def get(self, request):
        """
        Handle GET request for health check.
        
        Returns:
            Response: API status information
        """
        data = {
            'status': 'healthy',
            'service': 'proyecto-moviles-dashboard-api',
            'version': '1.0.0',
            'timestamp': timezone.now().isoformat(),
            'environment': 'development'
        }
        
        return APIResponse.success(
            data=data,
            message="API funcionando correctamente",
            status_code=status.HTTP_200_OK
        )


class TestFirestoreView(APIView):
    """
    Test Firestore Connection Endpoint.
    
    Provides a GET endpoint to verify the Firestore connection is working.
    """
    
    def get(self, request):
        """
        Handle GET request to test Firestore connection.
        
        Returns:
            Response: Firestore connection status
        """
        try:
            from infrastructure.firebase import FirebaseClient
            
            # Initialize Firebase client
            firebase_client = FirebaseClient()
            
            # Test connection by accessing the database
            db = firebase_client.db
            
            # Get a simple test - list collections (limited)
            collections = []
            for collection in db.collections():
                collections.append(collection.id)
                if len(collections) >= 5:  # Limit to 5 collections
                    break
            
            data = {
                'firestore_connected': True,
                'collections_found': len(collections),
                'collections': collections,
                'timestamp': timezone.now().isoformat()
            }
            
            return APIResponse.success(
                data=data,
                message="Conexión a Firestore exitosa",
                status_code=status.HTTP_200_OK
            )
            
        except ValueError as e:
            return APIResponse.error(
                message="Error de configuración de Firebase",
                errors=[str(e)],
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except FileNotFoundError as e:
            return APIResponse.error(
                message="Archivo de credenciales no encontrado",
                errors=[str(e)],
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            return APIResponse.error(
                message="Error al conectar con Firestore",
                errors=[str(e)],
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
