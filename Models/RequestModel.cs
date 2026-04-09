using System.ComponentModel.DataAnnotations;

namespace APIGateway.Models
{
    /// <summary>
    /// Request model for API Gateway requests
    /// </summary>
    public class RequestModel
    {
        /// <summary>
        /// Unique identifier for the request
        /// </summary>
        [Required]
        public string Id { get; set; } = string.Empty;

        /// <summary>
        /// Request data payload
        /// </summary>
        [Required]
        public object Data { get; set; } = new();
    }
}