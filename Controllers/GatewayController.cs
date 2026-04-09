using APIGateway.Models;
using APIGateway.Services;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace APIGateway.Controllers
{
    /// <summary>
    /// API Gateway Controller for handling incoming requests
    /// </summary>
    [ApiController]
    [Route("api/[controller]")]
    [Authorize]
    public class GatewayController : ControllerBase
    {
        private readonly ILogger<GatewayController> _logger;
        private readonly IRequestValidationService _validationService;
        private readonly IRoutingService _routingService;

        public GatewayController(
            ILogger<GatewayController> logger,
            IRequestValidationService validationService,
            IRoutingService routingService)
        {
            _logger = logger;
            _validationService = validationService;
            _routingService = routingService;
        }

        /// <summary>
        /// Handles POST requests to the API Gateway
        /// </summary>
        /// <param name="request">The request payload</param>
        /// <returns>Response with processing result</returns>
        [HttpPost]
        [ProducesResponseType(typeof(ResponseModel), 200)]
        [ProducesResponseType(typeof(ResponseModel), 400)]
        [ProducesResponseType(typeof(ResponseModel), 500)]
        public async Task<ActionResult<ResponseModel>> ProcessRequest([FromBody] RequestModel request)
        {
            _logger.LogInformation("Received POST request to API Gateway with ID: {RequestId}", request?.Id);

            try
            {
                // Validate the request
                var validationResult = await _validationService.ValidateRequestAsync(request);
                if (!validationResult.IsValid)
                {
                    _logger.LogWarning("Request validation failed for ID: {RequestId}. Error: {Error}", 
                        request?.Id, validationResult.ErrorMessage);
                    
                    return BadRequest(new ResponseModel
                    {
                        Status = "Error",
                        Message = validationResult.ErrorMessage
                    });
                }

                // Route the request
                var routingResult = await _routingService.RouteRequestAsync(request);
                
                if (routingResult.Success)
                {
                    _logger.LogInformation("Request processed successfully for ID: {RequestId}", request.Id);
                    
                    return Ok(new ResponseModel
                    {
                        Status = "Success",
                        Message = routingResult.Message,
                        Data = routingResult.Data
                    });
                }
                else
                {
                    _logger.LogError("Request processing failed for ID: {RequestId}. Message: {Message}", 
                        request.Id, routingResult.Message);
                    
                    return StatusCode(500, new ResponseModel
                    {
                        Status = "Error",
                        Message = routingResult.Message
                    });
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Unexpected error processing request with ID: {RequestId}", request?.Id);
                
                return StatusCode(500, new ResponseModel
                {
                    Status = "Error",
                    Message = "An unexpected error occurred while processing the request"
                });
            }
        }

        /// <summary>
        /// Health check endpoint
        /// </summary>
        /// <returns>Health status</returns>
        [HttpGet("health")]
        [AllowAnonymous]
        [ProducesResponseType(typeof(ResponseModel), 200)]
        public ActionResult<ResponseModel> HealthCheck()
        {
            return Ok(new ResponseModel
            {
                Status = "Healthy",
                Message = "API Gateway is running"
            });
        }
    }
}