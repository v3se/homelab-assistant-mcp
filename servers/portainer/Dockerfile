FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY server.py .

# Create a non-root user
RUN useradd --create-home --shell /bin/bash mcp
USER mcp

# Expose port (if needed for future HTTP endpoint)
EXPOSE 8000

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app
# Environment variables should be provided at runtime:
# -e PORTAINER_URL="https://your-portainer-host.example.com/api/endpoints/1/docker"
# -e PORTAINER_TOKEN="ptr_your_portainer_api_token_here"

# Run the MCP server
CMD ["python", "server.py"]