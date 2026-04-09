using APIGateway.Models;
using APIGateway.Services;
using Microsoft.Extensions.Logging;
using Moq;
using Xunit;

namespace APIGateway.Tests.Services
{
    public class RequestValidationServiceTests
    {
        private readonly Mock<ILogger<RequestValidationService>> _mockLogger;
        private readonly RequestValidationService _validationService;

        public RequestValidationServiceTests()
        {
            _mockLogger = new Mock<ILogger<RequestValidationService>>();
            _validationService = new RequestValidationService(_mockLogger.Object);
        }

        [Fact]
        public async Task ValidateRequestAsync_ValidRequest_ReturnsSuccess()
        {
            // Arrange
            var request = new RequestModel
            {
                Id = "test-id-123",
                Data = new { message = "test data" }
            };

            // Act
            var result = await _validationService.ValidateRequestAsync(request);

            // Assert
            Assert.True(result.IsValid);
            Assert.Empty(result.ErrorMessage);
        }

        [Fact]
        public async Task ValidateRequestAsync_EmptyId_ReturnsError()
        {
            // Arrange
            var request = new RequestModel
            {
                Id = "",
                Data = new { message = "test data" }
            };

            // Act
            var result = await _validationService.ValidateRequestAsync(request);

            // Assert
            Assert.False(result.IsValid);
            Assert.Equal("Request ID is required", result.ErrorMessage);
        }

        [Fact]
        public async Task ValidateRequestAsync_NullData_ReturnsError()
        {
            // Arrange
            var request = new RequestModel
            {
                Id = "test-id-123",
                Data = null!
            };

            // Act
            var result = await _validationService.ValidateRequestAsync(request);

            // Assert
            Assert.False(result.IsValid);
            Assert.Equal("Request data is required", result.ErrorMessage);
        }
    }
}