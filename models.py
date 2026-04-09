"""
Data Models for API Gateway
Service ID: API-01
Service Name: API Gateway

Defines the request and response models used by the API Gateway
as specified in the OpenSpec specification.
"""

from pydantic import BaseModel, Field, validator
from typing import Any, Dict, Optional
from datetime import datetime

class RequestModel(BaseModel):
    """
    Request model for incoming API Gateway requests.
    
    Fields:
        id: Unique identifier for the request
        data: Request payload data (can be any valid JSON object)
    """
    id: str = Field(..., description="Unique identifier for the request", min_length=1)
    data: Dict[str, Any] = Field(..., description="Request payload data")
    
    @validator('id')
    def validate_id(cls, v):
        if not v or not v.strip():
            raise ValueError('Request ID cannot be empty')
        return v.strip()
    
    @validator('data')
    def validate_data(cls, v):
        if not isinstance(v, dict):
            raise ValueError('Data must be a valid JSON object')
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "id": "req-12345",
                "data": {
                    "action": "process",
                    "payload": {
                        "user_id": "user-123",
                        "operation": "create_resource"
                    }
                }
            }
        }

class ResponseModel(BaseModel):
    """
    Response model for API Gateway responses.
    
    Fields:
        status: Status of the request processing (success, error, pending)
        message: Human-readable message describing the result
        data: Optional response data
        timestamp: When the response was generated
    """
    status: str = Field(..., description="Status of the request processing")
    message: str = Field(..., description="Human-readable message describing the result")
    data: Optional[Dict[str, Any]] = Field(None, description="Optional response data")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    
    @validator('status')
    def validate_status(cls, v):
        allowed_statuses = ['success', 'error', 'pending', 'failed']
        if v not in allowed_statuses:
            raise ValueError(f'Status must be one of: {allowed_statuses}')
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "status": "success",
                "message": "Request processed successfully",
                "data": {
                    "result_id": "result-67890",
                    "processed_items": 5
                },
                "timestamp": "2024-01-01T12:00:00Z"
            }
        }

class ErrorResponseModel(BaseModel):
    """
    Error response model for API Gateway error responses.
    
    Fields:
        status: Always 'error' for error responses
        message: Error message
        error_code: Optional error code for programmatic handling
        details: Optional additional error details
    """
    status: str = Field(default="error", description="Always 'error' for error responses")
    message: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Optional error code")
    details: Optional[Dict[str, Any]] = Field(None, description="Optional additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    
    class Config:
        schema_extra = {
            "example": {
                "status": "error",
                "message": "Invalid request format",
                "error_code": "INVALID_REQUEST",
                "details": {
                    "field": "data",
                    "reason": "Missing required field"
                },
                "timestamp": "2024-01-01T12:00:00Z"
            }
        }

class HealthCheckModel(BaseModel):
    """
    Health check response model.
    
    Fields:
        status: Health status (healthy, unhealthy, degraded)
        service_id: Service identifier
        service_name: Service name
        org_id: Organization identifier
        project_id: Project identifier
        uptime: Service uptime in seconds
        version: Service version
    """
    status: str = Field(..., description="Health status")
    service_id: str = Field(..., description="Service identifier")
    service_name: str = Field(..., description="Service name")
    org_id: str = Field(..., description="Organization identifier")
    project_id: str = Field(..., description="Project identifier")
    uptime: Optional[float] = Field(None, description="Service uptime in seconds")
    version: str = Field(default="1.0.0", description="Service version")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Health check timestamp")
    
    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "service_id": "API-01",
                "service_name": "API Gateway",
                "org_id": "95bd4e80-e002-4fe5-ab71-fa85aad9fec8",
                "project_id": "c146ce5e-9e07-49d9-8d30-a184f2c17e32",
                "uptime": 3600.5,
                "version": "1.0.0",
                "timestamp": "2024-01-01T12:00:00Z"
            }
        }