namespace APIGateway.Models
{
    /// <summary>
    /// Response model for API Gateway responses
    /// </summary>
    public class ResponseModel
    {
        /// <summary>
        /// Status of the request processing
        /// </summary>
        public string Status { get; set; } = string.Empty;

        /// <summary>
        /// Message describing the result
        /// </summary>
        public string Message { get; set; } = string.Empty;

        /// <summary>
        /// Optional data payload in the response
        /// </summary>
        public object? Data { get; set; }

        /// <summary>
        /// Timestamp of the response
        /// </summary>
        public DateTime Timestamp { get; set; } = DateTime.UtcNow;
    }
}