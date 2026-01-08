# Running the Todo Application with MCP Server

This application uses an MCP (Model Context Protocol) server to provide AI-powered tool access for todo management.

## Running the Application

### Method 1: Run Both Servers Together

To run both the FastAPI backend and MCP server together:

```bash
cd backend
python start_servers.py
```

This will start:
- MCP server (stdio transport, managed internally)
- FastAPI server on port 8000

### Method 2: Run Servers Separately

If you prefer to run the servers separately:

1. In one terminal, start the MCP server:
```bash
cd backend
python run_mcp_server.py
```

2. In another terminal, start the FastAPI server:
```bash
cd backend
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- FastAPI Documentation: http://localhost:8000/docs
- Chat Endpoint: http://localhost:8000/api/v1/chat

## Troubleshooting

If you encounter connection issues:
1. Make sure the MCP server is running and accessible
2. Check that the database connection is properly configured in your `.env` file
3. Verify that the OpenAI/OpenRouter API keys are properly set in your `.env` file
4. The application has a fallback mechanism that will work even if MCP is not available