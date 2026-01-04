"""
MCP (Model Context Protocol) Server Configuration
This module sets up the MCP server for the conversational todo AI system.
"""
import os
from typing import Optional
from pydantic import BaseModel


class MCPConfig(BaseModel):
    """
    Configuration for the Model Context Protocol (MCP) server.
    """
    # Server settings
    mcp_host: str = os.getenv("MCP_HOST", "localhost")
    mcp_port: int = int(os.getenv("MCP_PORT", "8080"))
    mcp_enabled: bool = os.getenv("MCP_ENABLED", "true").lower() == "true"
    
    # Authentication settings for MCP
    mcp_auth_token: Optional[str] = os.getenv("MCP_AUTH_TOKEN")
    
    # Timeout settings
    mcp_request_timeout: int = int(os.getenv("MCP_REQUEST_TIMEOUT", "30"))
    mcp_connection_timeout: int = int(os.getenv("MCP_CONNECTION_TIMEOUT", "10"))
    
    # Tool settings
    mcp_max_concurrent_requests: int = int(os.getenv("MCP_MAX_CONCURRENT_REQUESTS", "10"))
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create a single instance of MCP configuration
mcp_config = MCPConfig()


def get_mcp_config() -> MCPConfig:
    """
    Get the MCP configuration.
    """
    return mcp_config


# For now, we're just setting up the configuration structure.
# The actual MCP server implementation would go here in a real application.
# For this project, we're using the OpenAI Assistants API with tools instead of a separate MCP server.