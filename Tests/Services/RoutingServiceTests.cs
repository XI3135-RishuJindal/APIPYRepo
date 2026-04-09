using APIGateway.Models;
using APIGateway.Services;
using Microsoft.Extensions.Logging;
using Moq;
using Xunit;

namespace APIGateway.Tests.Services
{
    public class RoutingServiceTests
    {
        private readonly Mock<ILogger<RoutingService>> _mockLogger;
        private readonly RoutingService _routingService;

        public RoutingServiceTests()
        {
            _mockLogger = new Mock<ILogger<RoutingService>>();
            _routingService = new RoutingService(_mockLogger.Object);
        }

        [Fact]
        public async Task RouteRequestAsync_ValidRequest_ReturnsSuccess()
        {
            // Arrange
            var request = new RequestModel
            {
                Id = "test-id-123",
                Data = new { message = "test data" }
            };

            // Act
            var result = await _routingService.RouteRequestAsync(request);

            // Assert
            Assert.True(result.Success);
            Assert.Equal("Request processed successfully", result.Message);
            Assert.NotNull(result.Data);
        }

        [Fact]
        public async Task RouteRequestAsync_ValidRequest_ReturnsProcessedData()
        {
            // Arrange
            var request = new RequestModel
            {
                Id = "test-id-456",
                Data = new { value = 42 }
            };

            // Act
            var result = await _routingService.RouteRequestAsync(request);

            // Assert
            Assert.True(result.Success);
            Assert.NotNull(result.Data);
            
            // Verify the data structure
            var data = result.Data as dynamic;
            Assert.NotNull(data);
        }
    }
}