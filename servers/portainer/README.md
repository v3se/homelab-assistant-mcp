# Portainer MCP Server

A Model Context Protocol (MCP) server that provides tools to interact with Portainer's API for managing Docker services.

## Features

- **Get Services**: Retrieve all Docker services with optional summarized view
- **Update Service**: Restart/update a specific Docker service by name
- **🔐 Security**: Supports Docker secrets for production deployments

## Setup

### 🔐 Configuration (MCP Secrets - Recommended)

**Quick Setup:**
```bash
# Set MCP secrets
docker mcp secret set PORTAINER_URL=http://your-portainer:9000/api
docker mcp secret set PORTAINER_TOKEN=your-token-here

# Run the server
docker-compose up --build
```

**Or use the interactive script:**
```bash
./setup-mcp-secrets.sh
```

### How MCP Secrets Work

MCP secrets use Docker labels to mount secrets as files:

```yaml
labels:
  - "x-secret:PORTAINER_URL=/run/secrets/portainer_url"
  - "x-secret:PORTAINER_TOKEN=/run/secrets/portainer_token"
environment:
  - PORTAINER_URL_FILE=/run/secrets/portainer_url
  - PORTAINER_TOKEN_FILE=/run/secrets/portainer_token
```

The application reads secrets in this priority order:
1. **MCP secret files** (via `*_FILE` environment variables)
2. **Docker secret files** (fallback)
3. **Environment variables** (development fallback)

### Environment Variables (Alternative)

For development, you can use environment variables directly:

```bash
export PORTAINER_URL="http://your-portainer-instance.com/api"
export PORTAINER_TOKEN="your-api-token-here"
docker-compose up --build
```

### Docker Setup

**With MCP secrets (recommended):**
```bash
# Set secrets first
docker mcp secret set PORTAINER_URL=http://your-portainer:9000/api
docker mcp secret set PORTAINER_TOKEN=your-token-here

# Run the server
docker-compose up --build
```

**With environment variables (development):**
```bash
export PORTAINER_URL="http://your-portainer:9000/api" 
export PORTAINER_TOKEN="your-token-here"
docker-compose up --build
```

### Local Development

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables:**
   ```bash
   export PORTAINER_URL="http://your-portainer-instance.com/api"
   export PORTAINER_TOKEN="your-api-token-here"
   ```

3. **Run the server:**
   ```bash
   python server.py
   ```

## Usage

The MCP server provides two tools:

### 1. get_services

Retrieves all Docker services from Portainer.

**Parameters:**
- `summarized` (boolean, optional): Whether to return summarized service information (default: true)

**Example:**
```json
{
  "name": "get_services",
  "arguments": {
    "summarized": true
  }
}
```

### 2. update_service

Updates (restarts) a specific Docker service by incrementing its ForceUpdate field.

**Parameters:**
- `service_name` (string, required): Name or partial name of the service to update

**Example:**
```json
{
  "name": "update_service",
  "arguments": {
    "service_name": "my-web-service"
  }
}
```

## API Token Setup

To get a Portainer API token:

1. Log into your Portainer instance
2. Go to "My account" (user icon in top right)
3. Scroll down to "Access tokens"
4. Click "Add access token"
5. Give it a description and click "Create access token"
6. Copy the token immediately (it won't be shown again)

## Development Notes

- The server uses the `requests` library for HTTP calls. For production use, consider switching to `aiohttp` for proper async HTTP handling.
- Logging is handled by `loguru` with structured logging output.
- The server follows MCP specification for tool definitions and responses.

## Docker Considerations

- The container runs as a non-root user for security
- Environment variables are passed through docker-compose
- The server communicates via stdin/stdout as per MCP specification
- Logs can be mounted to a volume for persistence

## 🔐 Security Best Practices

### Docker Secrets vs Environment Variables

| Method | Security | Visibility | Use Case |
|--------|----------|------------|----------|
| **Docker Secrets** ✅ | Encrypted at rest & in transit | Hidden from process lists | **Production** |
| **Environment Variables** ⚠️ | Plain text | Visible in `docker ps`, logs | **Development only** |

### Recommendations

1. **Always use Docker secrets in production**
2. **Rotate API tokens regularly**
3. **Use least-privilege Portainer API tokens**
4. **Never commit secret files to version control**
5. **Set proper file permissions** (`chmod 600` for secret files)
6. **Use Docker Swarm for production deployments**

### Secret File Structure
```
secrets/
├── portainer_url.txt.example     # Template file
├── portainer_token.txt.example   # Template file
├── portainer_url.txt             # Your actual URL (gitignored)
└── portainer_token.txt           # Your actual token (gitignored)
```