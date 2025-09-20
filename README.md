# Docker MCP with Portainer Integration

This repository contains a Docker MCP (Model Context Protocol) setup with Portainer integration for managing Docker services through VS Code.

## 🔒 Security Setup

Before using this setup, you must configure your credentials. This repository does NOT contain any hardcoded secrets.

### 1. Portainer MCP Server Setup

```bash
# Navigate to the Portainer server directory
cd servers/portainer

# Copy the example environment file
cp .env.example .env

# Edit .env with your actual Portainer credentials
# PORTAINER_URL=https://your-portainer-host.example.com/api/endpoints/1/docker
# PORTAINER_TOKEN=ptr_your_actual_portainer_api_token_here
```

### 2. Gateway Setup (Manual Approach - Recommended)

```bash
# Navigate to the gateway directory
cd gateway

# Copy the example startup script
cp start-gateway.sh.example start-gateway.sh

# Edit start-gateway.sh with your actual credentials
# Update PORTAINER_URL and PORTAINER_TOKEN variables
```

### 3. Gateway Setup (Docker Compose - Not Working)

Note: Docker Compose approach has issues with CLI configuration. Use manual approach instead.

```bash
# Navigate to the gateway directory
cd gateway

# Copy the example environment file
cp .env.example .env

# Edit .env with your actual credentials
# Then try: docker-compose up -d
```

## 🚀 Getting Started

### Prerequisites

- Docker installed and running
- Docker MCP toolkit installed
- Portainer instance with API access
- VS Code with MCP extension

### Installation Steps

1. **Extract Docker MCP Toolkit** (if not done already):
   ```bash
   tar -xzf docker-mcp-linux-amd64.tar.gz
   cd mcp
   ```

2. **Set up Portainer credentials** (see Security Setup above)

3. **Build the Portainer MCP server**:
   ```bash
   cd servers/portainer
   docker build -t portainer-mcp-server .
   ```

4. **Start the MCP Gateway**:
   ```bash
   cd gateway
   chmod +x start-gateway.sh
   ./start-gateway.sh
   ```

5. **Configure VS Code MCP Client**:
   - Install MCP extension in VS Code
   - Configure connection to `http://localhost:8811/sse`

## 🛠 Usage

Once set up, you can use MCP tools in VS Code:

- `mcp_mcpgateway_get_services` - List all Docker services
- `mcp_mcpgateway_update_service` - Restart/update a service

## 📁 Repository Structure

```
├── .gitignore                          # Excludes sensitive files
├── README.md                           # This file
├── gateway/
│   ├── docker-compose.yml              # Compose config (uses .env)
│   ├── .env.example                    # Environment template
│   └── start-gateway.sh.example        # Manual startup template
└── servers/
    └── portainer/
        ├── server.py                   # MCP server implementation
        ├── Dockerfile                  # Container without hardcoded secrets
        ├── .env.example                # Environment template
        ├── catalog-entry.yml           # Catalog definition
        └── README.md                   # Server-specific docs
```

## 🔐 Security Best Practices

1. **Never commit actual credentials** - Use the `.example` files as templates
2. **Use environment variables** - All secrets are loaded from environment
3. **Rotate API tokens regularly** - Update Portainer tokens periodically
4. **Limit token permissions** - Use Portainer tokens with minimal required permissions

## 🐛 Troubleshooting

### Gateway won't start with docker-compose
- Use the manual startup script instead: `./start-gateway.sh`
- The Docker MCP CLI has issues with compose configuration

### MCP tools not available in VS Code
- Check gateway is running: `docker logs -f mcp-gateway`
- Verify SSE endpoint: `curl http://localhost:8811/sse`
- Check VS Code MCP extension configuration

### Permission denied errors
- Ensure Docker socket is accessible: `/var/run/docker.sock`
- Check container has proper volume mounts

## 📝 Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `PORTAINER_URL` | Portainer API endpoint | `https://portainer.example.com/api/endpoints/1/docker` |
| `PORTAINER_TOKEN` | Portainer API token | `ptr_abc123...` |

## 🤝 Contributing

When contributing:
1. Never commit actual secrets or credentials
2. Use placeholder values in examples
3. Update documentation for any new configuration options
4. Test with fresh credentials to ensure no hardcoded values

## 📄 License

[Add your license here]