"""
API Gateway - Main Application
Service ID: API-01
Service Name: API Gateway
Organization ID: 95bd4e80-e002-4fe5-ab71-fa85aad9fec8
Project ID: c146ce5e-9e07-49d9-8d30-a184f2c17e32

Main entry point for the API Gateway service that handles incoming requests
and routes them to appropriate services.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
import logging
import uvicorn
from typing import Dict, Any

from models import RequestModel, ResponseModel
from auth import verify_token, oauth2_scheme
from logger_config import setup_logging

# Initialize logging
setup_logging()
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="API Gateway",
    description="API Gateway for managing and routing API requests",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security scheme
security = HTTPBearer()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "API Gateway is running", "service_id": "API-01"}

@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "service_id": "API-01",
        "service_name": "API Gateway",
        "org_id": "95bd4e80-e002-4fe5-ab71-fa85aad9fec8",
        "project_id": "c146ce5e-9e07-49d9-8d30-a184f2c17e32"
    }

@app.post("/api/gateway", response_model=ResponseModel)
async def handle_gateway_request(
    request: RequestModel,
    token: str = Depends(oauth2_scheme)
) -> ResponseModel:
    """
    Main API Gateway endpoint for handling incoming requests.
    
    Args:
        request: The incoming request payload
        token: OAuth2 bearer token for authentication
        
    Returns:
        ResponseModel: Processed response
        
    Raises:
        HTTPException: If request validation fails or authentication is invalid
    """
    try:
        # Log incoming request
        logger.info(f"Received request with ID: {request.id}")
        
        # Verify authentication token
        user_info = await verify_token(token)
        if not user_info:
            logger.warning(f"Invalid token for request ID: {request.id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token"
            )
        
        # Validate request data
        if not request.id or not request.data:
            logger.error(f"Invalid request data for ID: {request.id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Request must contain valid id and data fields"
            )
        
        # TODO: Route request to appropriate service based on request data
        # For now, we'll simulate processing
        processed_data = await process_request(request)
        
        # Create response
        response = ResponseModel(
            status="success",
            message=f"Request {request.id} processed successfully",
            data=processed_data
        )
        
        logger.info(f"Successfully processed request ID: {request.id}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing request {request.id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error occurred"
        )

async def process_request(request: RequestModel) -> Dict[str, Any]:
    """
    Process the incoming request and route to appropriate service.
    
    Args:
        request: The validated request model
        
    Returns:
        Dict containing processed data
    """
    # TODO: Implement actual service routing logic
    # This is a placeholder for the actual business logic
    
    processed_data = {
        "original_id": request.id,
        "processed_at": "2024-01-01T00:00:00Z",  # TODO: Use actual timestamp
        "service_response": "Request processed by API Gateway",
        "data_summary": f"Processed {len(str(request.data))} bytes of data"
    }
    
    return processed_data

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )