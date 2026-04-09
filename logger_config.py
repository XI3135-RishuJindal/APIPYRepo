"""
Logging and Monitoring Configuration for API Gateway
Service ID: API-01
Service Name: API Gateway

Provides comprehensive logging and monitoring capabilities as specified
in the design document for observability and debugging.
"""

import logging
import logging.config
import sys
import json
from datetime import datetime
from typing import Dict, Any, Optional
import traceback
from functools import wraps
import time

# Service metadata
SERVICE_METADATA = {
    "service_id": "API-01",
    "service_name": "API Gateway",
    "org_id": "95bd4e80-e002-4fe5-ab71-fa85aad9fec8",
    "project_id": "c146ce5e-9e07-49d9-8d30-a184f2c17e32"
}

class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def format(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            **SERVICE_METADATA
        }
        
        # Add exception information if present
        if record.exc_info:
            log_entry["exception"] = {
                "type": record.exc_info[0].__name__,
                "message": str(record.exc_info[1]),
                "traceback": traceback.format_exception(*record.exc_info)
            }
        
        # Add extra fields if present
        if hasattr(record, 'extra_fields'):
            log_entry.update(record.extra_fields)
        
        return json.dumps(log_entry)

def setup_logging(log_level: str = "INFO", log_format: str = "json") -> None:
    """
    Set up logging configuration for the API Gateway.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_format: Log format ('json' or 'text')
    """
    
    if log_format == "json":
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    
    # File handler for persistent logging
    file_handler = logging.FileHandler('api_gateway.log')
    file_handler.setFormatter(formatter)
    
    # Root logger configuration
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        handlers=[console_handler, file_handler],
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Set specific logger levels
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("fastapi").setLevel(logging.INFO)
    
    logger = logging.getLogger(__name__)
    logger.info("Logging configuration initialized", extra={
        'extra_fields': {
            'log_level': log_level,
            'log_format': log_format
        }
    })

class RequestLogger:
    """Logger for API requests and responses"""
    
    def __init__(self):
        self.logger = logging.getLogger("api_gateway.requests")
    
    def log_request(self, request_id: str, method: str, path: str, 
                   client_ip: str, user_agent: str = None) -> None:
        """
        Log incoming API request.
        
        Args:
            request_id: Unique request identifier
            method: HTTP method
            path: Request path
            client_ip: Client IP address
            user_agent: User agent string
        """
        self.logger.info("Incoming request", extra={
            'extra_fields': {
                'request_id': request_id,
                'method': method,
                'path': path,
                'client_ip': client_ip,
                'user_agent': user_agent,
                'event_type': 'request_received'
            }
        })
    
    def log_response(self, request_id: str, status_code: int, 
                    response_time_ms: float, response_size: int = None) -> None:
        """
        Log API response.
        
        Args:
            request_id: Unique request identifier
            status_code: HTTP status code
            response_time_ms: Response time in milliseconds
            response_size: Response size in bytes
        """
        self.logger.info("Request completed", extra={
            'extra_fields': {
                'request_id': request_id,
                'status_code': status_code,
                'response_time_ms': response_time_ms,
                'response_size': response_size,
                'event_type': 'request_completed'
            }
        })
    
    def log_error(self, request_id: str, error_type: str, error_message: str, 
                 stack_trace: str = None) -> None:
        """
        Log request error.
        
        Args:
            request_id: Unique request identifier
            error_type: Type of error
            error_message: Error message
            stack_trace: Stack trace if available
        """
        self.logger.error("Request error", extra={
            'extra_fields': {
                'request_id': request_id,
                'error_type': error_type,
                'error_message': error_message,
                'stack_trace': stack_trace,
                'event_type': 'request_error'
            }
        })

class MetricsCollector:
    """Collects and logs application metrics"""
    
    def __init__(self):
        self.logger = logging.getLogger("api_gateway.metrics")
        self.start_time = time.time()
    
    def log_metric(self, metric_name: str, value: float, unit: str = None, 
                  tags: Dict[str, str] = None) -> None:
        """
        Log a custom metric.
        
        Args:
            metric_name: Name of the metric
            value: Metric value
            unit: Unit of measurement
            tags: Additional tags for the metric
        """
        self.logger.info("Metric recorded", extra={
            'extra_fields': {
                'metric_name': metric_name,
                'value': value,
                'unit': unit,
                'tags': tags or {},
                'event_type': 'metric'
            }
        })
    
    def get_uptime(self) -> float:
        """Get service uptime in seconds"""
        return time.time() - self.start_time
    
    def log_health_metrics(self) -> None:
        """Log health and performance metrics"""
        uptime = self.get_uptime()
        self.log_metric("service_uptime_seconds", uptime, "seconds")
        
        # TODO: Add more metrics like memory usage, CPU usage, etc.
        # These would typically come from system monitoring libraries

def log_execution_time(func):
    """Decorator to log function execution time"""
    @wraps(func)
    async def async_wrapper(*args, **kwargs):
        start_time = time.time()
        logger = logging.getLogger(f"api_gateway.performance.{func.__name__}")
        
        try:
            result = await func(*args, **kwargs)
            execution_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            
            logger.info("Function executed", extra={
                'extra_fields': {
                    'function_name': func.__name__,
                    'execution_time_ms': execution_time,
                    'event_type': 'function_performance'
                }
            })
            
            return result
        except Exception as e:
            execution_time = (time.time() - start_time) * 1000
            logger.error("Function failed", extra={
                'extra_fields': {
                    'function_name': func.__name__,
                    'execution_time_ms': execution_time,
                    'error': str(e),
                    'event_type': 'function_error'
                }
            })
            raise
    
    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        start_time = time.time()
        logger = logging.getLogger(f"api_gateway.performance.{func.__name__}")
        
        try:
            result = func(*args, **kwargs)
            execution_time = (time.time() - start_time) * 1000
            
            logger.info("Function executed", extra={
                'extra_fields': {
                    'function_name': func.__name__,
                    'execution_time_ms': execution_time,
                    'event_type': 'function_performance'
                }
            })
            
            return result
        except Exception as e:
            execution_time = (time.time() - start_time) * 1000
            logger.error("Function failed", extra={
                'extra_fields': {
                    'function_name': func.__name__,
                    'execution_time_ms': execution_time,
                    'error': str(e),
                    'event_type': 'function_error'
                }
            })
            raise
    
    # Return appropriate wrapper based on whether function is async
    if hasattr(func, '__code__') and func.__code__.co_flags & 0x80:  # CO_COROUTINE
        return async_wrapper
    else:
        return sync_wrapper

# Global instances
request_logger = RequestLogger()
metrics_collector = MetricsCollector()

# Security event logger
class SecurityLogger:
    """Logger for security-related events"""
    
    def __init__(self):
        self.logger = logging.getLogger("api_gateway.security")
    
    def log_authentication_failure(self, client_ip: str, reason: str, 
                                 user_id: str = None) -> None:
        """Log authentication failure"""
        self.logger.warning("Authentication failed", extra={
            'extra_fields': {
                'client_ip': client_ip,
                'reason': reason,
                'user_id': user_id,
                'event_type': 'auth_failure'
            }
        })
    
    def log_authorization_failure(self, user_id: str, resource: str, 
                                action: str) -> None:
        """Log authorization failure"""
        self.logger.warning("Authorization failed", extra={
            'extra_fields': {
                'user_id': user_id,
                'resource': resource,
                'action': action,
                'event_type': 'authz_failure'
            }
        })
    
    def log_suspicious_activity(self, client_ip: str, activity: str, 
                              details: Dict[str, Any] = None) -> None:
        """Log suspicious activity"""
        self.logger.warning("Suspicious activity detected", extra={
            'extra_fields': {
                'client_ip': client_ip,
                'activity': activity,
                'details': details or {},
                'event_type': 'suspicious_activity'
            }
        })

security_logger = SecurityLogger()