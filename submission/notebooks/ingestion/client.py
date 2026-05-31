import requests
import time
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class APIClient:
    """Handles API authentication and requests with retry logic"""
    
    def __init__(self, base_url: str, username: str, password: str):
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.password = password
        self.token = None
        self.token_expires_at = None
        self.session = requests.Session()
        
    def _authenticate(self) -> None:
        """Authenticate and get a new token"""
        auth_url = f"{self.base_url}/api/v1/auth/token"
        payload = {"username": self.username, "password": self.password}
        
        try:
            response = self.session.post(auth_url, json=payload, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            self.token = data["access_token"]
            # Assume token expires in 14 minutes (1 minute buffer)
            self.token_expires_at = datetime.now() + timedelta(minutes=14)
            
            logger.info("Successfully authenticated")
            
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            raise
    
    def _is_token_valid(self) -> bool:
        """Check if current token is still valid"""
        if not self.token or not self.token_expires_at:
            return False
        return datetime.now() < self.token_expires_at
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers with valid token"""
        if not self._is_token_valid():
            self._authenticate()
        return {"Authorization": f"Bearer {self.token}"}
    
    def _retry_request(self, method: str, url: str, **kwargs) -> requests.Response:
        """Make request with retry logic for 500 and 429 errors"""
        max_retries = 5
        base_delay = 1
        
        for attempt in range(max_retries):
            try:
                response = self.session.request(method, url, **kwargs)
                
                if response.status_code == 401:
                    # Token expired, re-authenticate and retry once
                    logger.warning("Token expired, re-authenticating")
                    self._authenticate()
                    kwargs['headers'] = self._get_headers()
                    response = self.session.request(method, url, **kwargs)
                
                if response.status_code == 429:
                    # Rate limited
                    retry_after = int(response.headers.get('Retry-After', base_delay * (2 ** attempt)))
                    logger.warning(f"Rate limited, waiting {retry_after} seconds")
                    time.sleep(retry_after)
                    continue
                
                if response.status_code >= 500:
                    # Server error
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Server error {response.status_code}, retrying in {delay} seconds")
                    time.sleep(delay)
                    continue
                
                response.raise_for_status()
                return response
                
            except requests.exceptions.RequestException as e:
                if attempt == max_retries - 1:
                    logger.error(f"Request failed after {max_retries} attempts: {e}")
                    raise
                
                delay = base_delay * (2 ** attempt)
                logger.warning(f"Request failed, retrying in {delay} seconds: {e}")
                time.sleep(delay)
        
        raise Exception(f"Request failed after {max_retries} attempts")
    
    def get(self, endpoint: str, params: Optional[Dict] = None) -> requests.Response:
        """Make authenticated GET request"""
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        return self._retry_request('GET', url, headers=headers, params=params, timeout=30)
    
    def get_schema(self, endpoint: str) -> Dict[str, Any]:
        """Get schema for an endpoint (no auth required)"""
        url = f"{self.base_url}/api/v1/data/schema/{endpoint}"
        response = self._retry_request('GET', url, timeout=30)
        return response.json()