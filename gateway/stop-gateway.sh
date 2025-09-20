#!/bin/bash

# MCP Gateway Stop Script

echo "Stopping MCP Gateway..."

docker stop mcp-gateway 2>/dev/null && echo "Gateway stopped."
docker rm mcp-gateway 2>/dev/null && echo "Gateway container removed."

echo "MCP Gateway stopped and cleaned up."