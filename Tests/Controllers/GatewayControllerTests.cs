using APIGateway.Controllers;
using APIGateway.Models;
using APIGateway.Services;
using Microsoft.AspNetCore.Mvc;
using Microsoft.Extensions.Logging;
using Moq;
using Xunit;

namespace APIGateway.Tests.Controllers
{
    public class GatewayControllerTests
    {
        private readonly Mock<ILogger<GatewayController>> _mockLogger;
        private readonly Mock<IRequestValidationService> _mockValidationService;
        private readonly Mock<IRoutingService> _mockRoutingService;
        private readonly GatewayController _controller;

        public GatewayControllerTests()
        {
            _mockLogger = new Mock<ILogger<GatewayController>>();
            _mockValidationService = new Mock<IRequestValidationService>();
            _mockRoutingService = new Mock<IRoutingService>();
            _controller = new GatewayController(_mockLogger.Object, _mockValidationService.Object, _mockRoutingService.Object);
        }

        [Fact]
        public async Task ProcessRequest_ValidRequest_ReturnsOkResult()
        {
            // Arrange
            var request = new RequestModel
            {
                Id = "test-id-123",
                Data = new { message = "test data" }
            };

            _mockValidationService.Setup(x => x.ValidateRequestAsync(It.IsAny<RequestModel>()))
                .ReturnsAsync(new ValidationResult { IsValid = true });

            _mockRoutingService.Setup(x => x.RouteRequestAsync(It.IsAny<RequestModel>()))
                .ReturnsAsync(new RoutingResult { Success = true, Message = "Success" });

            // Act
            var result = await _controller.ProcessRequest(request);

            // Assert
            var okResult = Assert.IsType<OkObjectResult>(result.Result);
            var response = Assert.IsType<ResponseModel>(okResult.Value);
            Assert.Equal("Success", response.Status);
        }

        [Fact]
        public async Task ProcessRequest_InvalidRequest_ReturnsBadRequest()
        {
            // Arrange
            var request = new RequestModel
            {
                Id = "",
                Data = new { message = "test data" }
            };

            _mockValidationService.Setup(x => x.ValidateRequestAsync(It.IsAny<RequestModel>()))
                .ReturnsAsync(new ValidationResult { IsValid = false, ErrorMessage = "Invalid request" });

            // Act
            var result = await _controller.ProcessRequest(request);

            // Assert
            var badRequestResult = Assert.IsType<BadRequestObjectResult>(result.Result);
            var response = Assert.IsType<ResponseModel>(badRequestResult.Value);
            Assert.Equal("Error", response.Status);
            Assert.Equal("Invalid request", response.Message);
        }

        [Fact]
        public void HealthCheck_ReturnsHealthyStatus()
        {
            // Act
            var result = _controller.HealthCheck();

            // Assert
            var okResult = Assert.IsType<OkObjectResult>(result.Result);
            var response = Assert.IsType<ResponseModel>(okResult.Value);
            Assert.Equal("Healthy", response.Status);
            Assert.Equal("API Gateway is running", response.Message);
        }
    }
}