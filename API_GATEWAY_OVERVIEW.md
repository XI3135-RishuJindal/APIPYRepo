# API Gateway

A .NET Core Web API Gateway service for managing and routing API requests with authentication and monitoring capabilities.

## Quick Start

1. **Clone and Build**
   ```bash
   dotnet restore
   dotnet build
   ```

2. **Run the Application**
   ```bash
   dotnet run
   ```

3. **Access Swagger UI**
   Navigate to `https://localhost:7000/swagger` for interactive API documentation.

## Service Details
- **Organization ID**: 95bd4e80-e002-4fe5-ab71-fa85aad9fec8
- **Project ID**: c146ce5e-9e07-49d9-8d30-a184f2c17e32
- **Service ID**: API-01
- **Service Name**: API Gateway

## Key Features
- ✅ JWT Authentication with OAuth2 principles
- ✅ Request validation and routing
- ✅ Structured logging with Serilog
- ✅ Health check endpoints
- ✅ Comprehensive unit tests
- ✅ Swagger/OpenAPI documentation

## API Endpoints
- `POST /api/auth/login` - Authentication
- `POST /api/gateway` - Main gateway endpoint (requires auth)
- `GET /api/gateway/health` - Health check

## Testing
```bash
dotnet test Tests/APIGateway.Tests.csproj
```

For detailed documentation, see [README.md](README.md).