"""
Authentication and Security Module for API Gateway
Service ID: API-01
Service Name: API Gateway

Implements OAuth2 authentication and security measures as specified
in the design document.
"""

from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from datetime import datetime, timedelta
import logging
from typing import Optional, Dict, Any
import hashlib
import secrets

logger = logging.getLogger(__name__)

# OAuth2 scheme for token extraction
oauth2_scheme = HTTPBearer()

# TODO: In production, these should be loaded from environment variables or secure configuration
SECRET_KEY = "your-secret-key-here"  # TODO: Replace with actual secret key
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class AuthenticationError(Exception):
    """Custom exception for authentication errors"""
    pass

class TokenManager:
    """Manages JWT token creation and validation"""
    
    def __init__(self, secret_key: str = SECRET_KEY, algorithm: str = ALGORITHM):
        self.secret_key = secret_key
        self.algorithm = algorithm
    
    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """
        Create a new JWT access token.
        
        Args:
            data: Data to encode in the token
            expires_delta: Token expiration time
            
        Returns:
            str: Encoded JWT token
        """
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """
        Verify and decode a JWT token.
        
        Args:
            token: JWT token to verify
            
        Returns:
            Dict containing token payload
            
        Raises:
            AuthenticationError: If token is invalid or expired
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("Token has expired")
        except jwt.JWTError:
            raise AuthenticationError("Invalid token")

# Global token manager instance
token_manager = TokenManager()

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme)) -> Dict[str, Any]:
    """
    Verify the provided authentication token.
    
    Args:
        credentials: HTTP authorization credentials containing the bearer token
        
    Returns:
        Dict containing user information from the token
        
    Raises:
        HTTPException: If authentication fails
    """
    try:
        # Extract token from credentials
        token = credentials.credentials
        
        # Verify and decode the token
        payload = token_manager.verify_token(token)
        
        # Extract user information
        user_id = payload.get("sub")
        if user_id is None:
            raise AuthenticationError("Token missing user ID")
        
        # TODO: In production, you might want to validate the user against a database
        user_info = {
            "user_id": user_id,
            "scopes": payload.get("scopes", []),
            "org_id": payload.get("org_id"),
            "project_id": payload.get("project_id"),
            "exp": payload.get("exp")
        }
        
        logger.info(f"Successfully authenticated user: {user_id}")
        return user_info
        
    except AuthenticationError as e:
        logger.warning(f"Authentication failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        logger.error(f"Unexpected authentication error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
            headers={"WWW-Authenticate": "Bearer"},
        )

def generate_api_key() -> str:
    """
    Generate a secure API key for service-to-service authentication.
    
    Returns:
        str: Generated API key
    """
    return secrets.token_urlsafe(32)

def hash_api_key(api_key: str) -> str:
    """
    Hash an API key for secure storage.
    
    Args:
        api_key: The API key to hash
        
    Returns:
        str: Hashed API key
    """
    return hashlib.sha256(api_key.encode()).hexdigest()

def verify_api_key(api_key: str, hashed_key: str) -> bool:
    """
    Verify an API key against its hash.
    
    Args:
        api_key: The API key to verify
        hashed_key: The stored hash to verify against
        
    Returns:
        bool: True if the API key is valid
    """
    return hash_api_key(api_key) == hashed_key

class SecurityMiddleware:
    """Security middleware for additional protection"""
    
    @staticmethod
    def validate_request_headers(headers: Dict[str, str]) -> bool:
        """
        Validate security-related request headers.
        
        Args:
            headers: Request headers to validate
            
        Returns:
            bool: True if headers are valid
        """
        # TODO: Implement header validation logic
        # Check for required security headers, validate content types, etc.
        return True
    
    @staticmethod
    def rate_limit_check(client_ip: str) -> bool:
        """
        Check if the client has exceeded rate limits.
        
        Args:
            client_ip: Client IP address
            
        Returns:
            bool: True if request is within rate limits
        """
        # TODO: Implement rate limiting logic
        # This could use Redis or in-memory storage to track request counts
        return True

# Example function to create a test token (for development/testing only)
def create_test_token(user_id: str = "test-user", org_id: str = "95bd4e80-e002-4fe5-ab71-fa85aad9fec8", 
                     project_id: str = "c146ce5e-9e07-49d9-8d30-a184f2c17e32") -> str:
    """
    Create a test token for development purposes.
    
    Args:
        user_id: User identifier
        org_id: Organization identifier
        project_id: Project identifier
        
    Returns:
        str: Test JWT token
    """
    token_data = {
        "sub": user_id,
        "org_id": org_id,
        "project_id": project_id,
        "scopes": ["read", "write"],
        "iat": datetime.utcnow()
    }
    return token_manager.create_access_token(token_data)