using APIGateway.Models;

namespace APIGateway.Services
{
    /// <summary>
    /// Request validation service implementation
    /// </summary>
    public class RequestValidationService : IRequestValidationService
    {
        private readonly ILogger<RequestValidationService> _logger;

        public RequestValidationService(ILogger<RequestValidationService> logger)
        {
            _logger = logger;
        }

        /// <summary>
        /// Validates the incoming request
        /// </summary>
        /// <param name="request">The request to validate</param>
        /// <returns>Validation result</returns>
        public async Task<ValidationResult> ValidateRequestAsync(RequestModel request)
        {
            _logger.LogInformation("Validating request with ID: {RequestId}", request.Id);

            // Basic validation
            if (string.IsNullOrWhiteSpace(request.Id))
            {
                return new ValidationResult
                {
                    IsValid = false,
                    ErrorMessage = "Request ID is required"
                };
            }

            if (request.Data == null)
            {
                return new ValidationResult
                {
                    IsValid = false,
                    ErrorMessage = "Request data is required"
                };
            }

            // Additional validation logic can be added here
            // For example: schema validation, business rules, etc.

            _logger.LogInformation("Request validation successful for ID: {RequestId}", request.Id);
            
            return new ValidationResult
            {
                IsValid = true,
                ErrorMessage = string.Empty
            };
        }
    }
}