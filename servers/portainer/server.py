#!/usr/bin/env python3
"""
FastMCP Server for Portainer API integration
Provides tools to manage Docker services through Portainer's API
"""

import json
import os
from typing import Optional
import requests
from loguru import logger
from fastmcp import FastMCP
from pydantic import BaseModel


class PortainerMCPServer:
    def __init__(self):
        """
        Initialize the Portainer MCP Server.
        Configuration is loaded from Docker secrets or environment variables.
        """
        self.url = self._get_secret_or_env("PORTAINER_URL", "portainer_url")
        self.token = self._get_secret_or_env("PORTAINER_TOKEN", "portainer_token")
        
        if not self.url or not self.token:
            raise ValueError("PORTAINER_URL and PORTAINER_TOKEN must be provided via Docker secrets or environment variables")
        
        self.headers = {"X-API-Key": self.token, "Accept": "application/json"}
        logger.info(f"Initialized Portainer MCP Server with URL: {self.url}")

    def _get_secret_or_env(self, env_var: str, secret_name: str) -> str:
        """
        Get configuration from MCP secret file, Docker secret file, or environment variable.
        
        Priority order:
        1. MCP secret file (via {ENV_VAR}_FILE environment variable)
        2. Docker secret file (/run/secrets/{secret_name})
        3. Environment variable directly
        
        Args:
            env_var: Environment variable name (e.g., "PORTAINER_URL")
            secret_name: Docker secret name (e.g., "portainer_url")
        
        Returns:
            Configuration value
        """
        # 1. Try MCP secret file first (highest priority)
        file_env_var = f"{env_var}_FILE"
        secret_file_path = os.getenv(file_env_var)
        if secret_file_path and os.path.exists(secret_file_path):
            try:
                with open(secret_file_path, 'r') as f:
                    value = f.read().strip()
                    logger.info(f"Loaded {env_var} from MCP secret file: {secret_file_path}")
                    return value
            except Exception as e:
                logger.warning(f"Failed to read MCP secret file {secret_file_path}: {e}")
        
        # 2. Try Docker secret file (fallback)
        docker_secret_path = f"/run/secrets/{secret_name}"
        if os.path.exists(docker_secret_path):
            try:
                with open(docker_secret_path, 'r') as f:
                    value = f.read().strip()
                    logger.info(f"Loaded {env_var} from Docker secret: {docker_secret_path}")
                    return value
            except Exception as e:
                logger.warning(f"Failed to read Docker secret {docker_secret_path}: {e}")
        
        # 3. Fallback to environment variable
        value = os.getenv(env_var)
        if value:
            logger.info(f"Loaded {env_var} from environment variable")
            return value
        
        logger.error(f"Could not find {env_var} in MCP secrets ({file_env_var}), Docker secrets ({docker_secret_path}), or environment variables")
        return ""

    def _get_services_raw(self) -> list:
        """Internal method to fetch raw services data"""
        response = requests.get(f"{self.url}/services", headers=self.headers)
        response.raise_for_status()
        return response.json()

    def get_services(self, summarized: bool = True) -> dict:
        """Fetch all services from the Portainer API."""
        try:
            logger.debug(f"Sending GET request to {self.url}/services")
            services = self._get_services_raw()

            if not services:
                logger.info("No services found in Portainer.")
                return {"services": []}

            logger.info(f"Retrieved {len(services)} services from Portainer.")

            if summarized:
                logger.debug("Summarizing service details for output.")
                summarized_services = []
                for s in services:
                    summarized_services.append(
                        {
                            "name": s.get("Spec", {}).get("Name"),
                            "created_at": s.get("CreatedAt"),
                            "image": s.get("Spec", {})
                            .get("TaskTemplate", {})
                            .get("ContainerSpec", {})
                            .get("Image", "")
                            .split("@")[0],
                            "update_status": s.get("UpdateStatus", {}).get("State", "N/A"),
                            "completed_at": s.get("UpdateStatus", {}).get("CompletedAt", "N/A"),
                        }
                    )
                return {"services": summarized_services}
            else:
                return {"services": services}

        except requests.HTTPError as e:
            logger.error(f"HTTP error while fetching services: {e}")
            raise
        except Exception as e:
            logger.exception(f"Unexpected error while fetching services: {e}")
            raise

    def update_service(self, service_name: str) -> str:
        """Update (restart) a specific service in Portainer."""
        try:
            logger.info(f"Attempting to update service matching: '{service_name}'")
            services = self._get_services_raw()
            
            service = next(
                (
                    s for s in services
                    if service_name.lower() in s.get("Spec", {}).get("Name", "").lower()
                ),
                None,
            )

            if not service:
                msg = f"Service '{service_name}' not found."
                logger.warning(msg)
                return msg

            service_id = service["ID"]
            version = service["Version"]["Index"]
            update_url = f"{self.url}/services/{service_id}/update?version={version}"

            spec = service["Spec"]
            old_force_update = spec["TaskTemplate"].get("ForceUpdate", 0)
            spec["TaskTemplate"]["ForceUpdate"] = old_force_update + 1

            logger.debug(
                f"Sending POST request to {update_url} with ForceUpdate {old_force_update} -> {spec['TaskTemplate']['ForceUpdate']}"
            )
            resp = requests.post(update_url, headers=self.headers, json=spec)

            if resp.status_code == 200:
                msg = f"Service '{service['Spec']['Name']}' updated successfully."
                logger.info(msg)
                return msg
            else:
                try:
                    error = resp.json()
                except Exception:
                    error = resp.text
                msg = f"Failed to update service '{service['Spec']['Name']}': {error}"
                logger.error(msg)
                return msg

        except Exception as e:
            logger.exception(f"Unexpected error while updating service '{service_name}': {e}")
            raise


# Initialize FastMCP server
mcp = FastMCP("Portainer MCP Server")
portainer = PortainerMCPServer()


@mcp.tool()
def get_services(summarized: bool = True) -> dict:
    """
    Get all Docker services from Portainer.
    
    Args:
        summarized: Whether to return summarized service information (default: True)
    
    Returns:
        Dictionary containing list of services
    """
    return portainer.get_services(summarized=summarized)


@mcp.tool()
def update_service(service_name: str) -> str:
    """
    Update (restart) a Docker service in Portainer.
    
    Args:
        service_name: Name or partial name of the service to update
    
    Returns:
        Success or failure message
    """
    return portainer.update_service(service_name)


if __name__ == "__main__":
    mcp.run()