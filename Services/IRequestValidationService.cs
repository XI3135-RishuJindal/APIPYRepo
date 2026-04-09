using APIGateway.Models;

namespace APIGateway.Services
{
    /// <summary>
    /// Interface for request validation service
    /// </summary>
    public interface IRequestValidationService
    {
        /// <summary>
        /// Validates the incoming request
        /// </summary>
        /// <param name="request">The request to validate</param>
        /// <returns>Validation result</returns>
        Task<ValidationResult> ValidateRequestAsync(RequestModel request);
    }

    /// <summary>
    /// Validation result model
    /// </summary>
    public class ValidationResult
    {
        public bool IsValid { get; set; }
        public string ErrorMessage { get; set; } = string.Empty;
    }
}