import subprocess
import sys
import time
import signal
import os


def run_fastapi_server():
    """Run the FastAPI server"""
    print("Starting FastAPI server on port 8000...")
    import uvicorn
    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )


def main():
    print("Starting the application with MCP server...")

    # Set up signal handling for graceful shutdown
    def signal_handler(sig, frame):
        print('\nShutting down servers...')
        if 'mcp_process' in locals():
            mcp_process.terminate()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Start MCP server as a background process
    print("Starting MCP server...")
    mcp_process = subprocess.Popen([
        sys.executable, "-c",
        "import sys; sys.path.insert(0, '.'); from src.mcp_server import mcp; mcp.run(transport='stdio')"
    ], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=os.environ.copy())

    # Give the MCP server a moment to start
    time.sleep(2)

    try:
        # Run FastAPI server in the foreground
        run_fastapi_server()
    finally:
        # Clean up MCP server process when done
        print("Shutting down MCP server...")
        mcp_process.terminate()
        try:
            mcp_process.wait(timeout=5)  # Wait up to 5 seconds for graceful shutdown
        except subprocess.TimeoutExpired:
            mcp_process.kill()  # Force kill if it doesn't shut down gracefully


if __name__ == "__main__":
    main()