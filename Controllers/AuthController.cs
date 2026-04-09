using Microsoft.AspNetCore.Mvc;
using Microsoft.IdentityModel.Tokens;
using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Text;
using APIGateway.Models;

namespace APIGateway.Controllers
{
    /// <summary>
    /// Authentication controller for JWT token generation
    /// </summary>
    [ApiController]
    [Route("api/[controller]")]
    public class AuthController : ControllerBase
    {
        private readonly IConfiguration _configuration;
        private readonly ILogger<AuthController> _logger;

        public AuthController(IConfiguration configuration, ILogger<AuthController> logger)
        {
            _configuration = configuration;
            _logger = logger;
        }

        /// <summary>
        /// Login model for authentication
        /// </summary>
        public class LoginModel
        {
            public string Username { get; set; } = string.Empty;
            public string Password { get; set; } = string.Empty;
        }

        /// <summary>
        /// Token response model
        /// </summary>
        public class TokenResponse
        {
            public string Token { get; set; } = string.Empty;
            public DateTime Expires { get; set; }
        }

        /// <summary>
        /// Authenticates user and returns JWT token
        /// </summary>
        /// <param name="login">Login credentials</param>
        /// <returns>JWT token</returns>
        [HttpPost("login")]
        [ProducesResponseType(typeof(TokenResponse), 200)]
        [ProducesResponseType(typeof(ResponseModel), 401)]
        public ActionResult<TokenResponse> Login([FromBody] LoginModel login)
        {
            _logger.LogInformation("Login attempt for username: {Username}", login.Username);

            // Simple authentication - in production, validate against a proper user store
            if (login.Username == "admin" && login.Password == "password")
            {
                var token = GenerateJwtToken(login.Username);
                var expires = DateTime.UtcNow.AddHours(1);

                _logger.LogInformation("Login successful for username: {Username}", login.Username);

                return Ok(new TokenResponse
                {
                    Token = token,
                    Expires = expires
                });
            }

            _logger.LogWarning("Login failed for username: {Username}", login.Username);
            
            return Unauthorized(new ResponseModel
            {
                Status = "Error",
                Message = "Invalid credentials"
            });
        }

        private string GenerateJwtToken(string username)
        {
            var key = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(_configuration["Jwt:Key"] ?? "default-secret-key"));
            var credentials = new SigningCredentials(key, SecurityAlgorithms.HmacSha256);

            var claims = new[]
            {
                new Claim(ClaimTypes.Name, username),
                new Claim(ClaimTypes.NameIdentifier, Guid.NewGuid().ToString()),
                new Claim(JwtRegisteredClaimNames.Jti, Guid.NewGuid().ToString())
            };

            var token = new JwtSecurityToken(
                issuer: _configuration["Jwt:Issuer"],
                audience: _configuration["Jwt:Audience"],
                claims: claims,
                expires: DateTime.UtcNow.AddHours(1),
                signingCredentials: credentials
            );

            return new JwtSecurityTokenHandler().WriteToken(token);
        }
    }
}