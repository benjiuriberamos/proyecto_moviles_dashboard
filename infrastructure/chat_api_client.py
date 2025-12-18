"""
Chat API Client

Handles communication with the external chat API.
"""

import os
import httpx
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class ChatAPIClient:
    """
    Client for interacting with the external chat API.
    
    This class handles HTTP requests to the chat API endpoint,
    including proper authentication and error handling.
    """
    
    def __init__(self):
        """Initialize the chat API client with configuration from environment."""
        self.api_url = os.getenv('CHAT_API_URL')
        self.api_key = os.getenv('CHAT_API_KEY')
        
        if not self.api_url:
            raise ValueError(
                "CHAT_API_URL environment variable is not set. "
                "Please configure it in your .env file."
            )
        
        if not self.api_key:
            raise ValueError(
                "CHAT_API_KEY environment variable is not set. "
                "Please configure it in your .env file."
            )
    
    async def send_message(
        self,
        session_id: str,
        message: str,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """
        Send a message to the chat API.
        
        Args:
            session_id: The session identifier
            message: The message content
            timeout: Request timeout in seconds (default: 30)
            
        Returns:
            The API response as a dictionary
            
        Raises:
            httpx.HTTPError: If the request fails
            ValueError: If the response format is invalid
        """
        headers = {
            'X-API-KEY': self.api_key,
            'Content-Type': 'application/json'
        }
        
        payload = {
            'sessionId': session_id,
            'message': message
        }
        
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                self.api_url,
                json=payload,
                headers=headers
            )
            
            # Raise exception for HTTP errors
            response.raise_for_status()
            
            # Parse and return JSON response
            return response.json()
    
    def send_message_sync(
        self,
        session_id: str,
        message: str,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """
        Send a message to the chat API (synchronous version).
        
        Args:
            session_id: The session identifier
            message: The message content
            timeout: Request timeout in seconds (default: 30)
            
        Returns:
            The API response as a dictionary
            
        Raises:
            httpx.HTTPError: If the request fails
            ValueError: If the response format is invalid
        """
        headers = {
            'X-API-KEY': self.api_key,
            'Content-Type': 'application/json'
        }
        
        payload = {
            'sessionId': session_id,
            'message': message
        }
        
        with httpx.Client(timeout=timeout) as client:
            response = client.post(
                self.api_url,
                json=payload,
                headers=headers
            )
            
            # Raise exception for HTTP errors
            response.raise_for_status()
            
            # Parse and return JSON response
            return response.json()
