using APIGateway.Models;

namespace APIGateway.Services
{
    /// <summary>
    /// Interface for routing service
    /// </summary>
    public interface IRoutingService
    {
        /// <summary>
        /// Routes the request to appropriate service
        /// </summary>
        /// <param name="request">The request to route</param>
        /// <returns>Processing result</returns>
        Task<RoutingResult> RouteRequestAsync(RequestModel request);
    }

    /// <summary>
    /// Routing result model
    /// </summary>
    public class RoutingResult
    {
        public bool Success { get; set; }
        public string Message { get; set; } = string.Empty;
        public object? Data { get; set; }
    }
}