#!/usr/bin/env python3
"""
Script to run the MCP server independently
"""

import sys
import os

# Add the backend/src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.mcp_server import mcp

if __name__ == "__main__":
    print("Starting MCP Server with stdio transport...")
    try:
        # Run the MCP server with stdio transport
        mcp.run(transport="stdio")
    except KeyboardInterrupt:
        print("\nMCP Server stopped.")
    except Exception as e:
        print(f"Error running MCP server: {e}")
        sys.exit(1)