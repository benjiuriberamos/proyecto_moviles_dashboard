"""
Firebase Client Module

Singleton implementation for Firebase Admin SDK initialization.
Follows the Single Responsibility Principle by handling only Firebase connection.
"""

import os
from typing import Optional

import firebase_admin
from firebase_admin import credentials, firestore
from google.cloud.firestore import Client as FirestoreClient

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class FirebaseClient:
    """
    Singleton class for managing Firebase Admin SDK connection.
    
    This class ensures only one instance of Firebase is initialized
    throughout the application lifecycle, following the Singleton pattern.
    
    Attributes:
        _instance: Class-level instance reference for singleton
        _db: Firestore database client instance
    """
    
    _instance: Optional['FirebaseClient'] = None
    _db: Optional[FirestoreClient] = None
    _initialized: bool = False
    
    def __new__(cls) -> 'FirebaseClient':
        """
        Create or return existing singleton instance.
        
        Returns:
            FirebaseClient: The singleton instance
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self) -> None:
        """Initialize Firebase connection if not already initialized."""
        if not FirebaseClient._initialized:
            self._initialize_firebase()
            FirebaseClient._initialized = True
    
    def _initialize_firebase(self) -> None:
        """
        Initialize Firebase Admin SDK with credentials.
        
        Raises:
            ValueError: If credentials path is not configured
            FileNotFoundError: If credentials file doesn't exist
        """
        credentials_path = os.getenv('FIREBASE_CREDENTIALS_PATH')
        
        if not credentials_path:
            raise ValueError(
                "FIREBASE_CREDENTIALS_PATH environment variable is not set. "
                "Please set it to the path of your Firebase service account JSON file."
            )
        
        if not os.path.exists(credentials_path):
            raise FileNotFoundError(
                f"Firebase credentials file not found at: {credentials_path}"
            )
        
        cred = credentials.Certificate(credentials_path)
        firebase_admin.initialize_app(cred)
        FirebaseClient._db = firestore.client()
    
    @property
    def db(self) -> FirestoreClient:
        """
        Get the Firestore database client.
        
        Returns:
            FirestoreClient: The Firestore client instance
            
        Raises:
            RuntimeError: If Firebase has not been initialized
        """
        if FirebaseClient._db is None:
            raise RuntimeError("Firebase has not been initialized properly")
        return FirebaseClient._db
    
    def get_collection(self, collection_name: str):
        """
        Get a reference to a Firestore collection.
        
        Args:
            collection_name: Name of the collection
            
        Returns:
            CollectionReference: Reference to the Firestore collection
        """
        return self.db.collection(collection_name)

