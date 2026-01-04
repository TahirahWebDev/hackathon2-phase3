# Quickstart: Conversational Todo AI

**Feature**: 003-conversational-todo-ai
**Date**: 2026-01-02
**Input**: Feature specification from `/specs/003-conversational-todo-ai/spec.md`

## Overview

This guide provides instructions for setting up and running the conversational todo AI interface. The system enables users to manage todos using natural language through an AI-powered chat interface.

## Prerequisites

- Python 3.11+
- Poetry (dependency management)
- Access to OpenAI API
- Access to MCP server
- PostgreSQL database (Neon Serverless)
- Better Auth credentials

## Setup

### 1. Environment Configuration

Create a `.env` file in the backend directory with the following variables:

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key
ASSISTANT_ID=your_assistant_id  # Optional, will be created if not provided

# Database Configuration
DATABASE_URL=postgresql://username:password@host:port/database_name

# Better Auth Configuration
AUTH_SECRET=your_auth_secret

# MCP Server Configuration
MCP_SERVER_URL=your_mcp_server_url
```

### 2. Install Dependencies

```bash
cd backend
poetry install
```

### 3. Database Setup

Run the database migrations:

```bash
poetry run python -m src.database.migrate
```

### 4. Start the Services

Start the backend API server:

```bash
cd backend
poetry run uvicorn src.main:app --reload --port 8000
```

## Usage

### 1. Authentication

Users must authenticate using the Better Auth system before accessing the chat API. Obtain an authentication token through the standard auth flow.

### 2. Interacting with the Chat API

Send a POST request to `/api/v1/chat` with an authenticated user token:

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Authorization: Bearer <auth_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Create a todo to buy groceries tomorrow",
    "conversation_id": "optional-conversation-id"
  }'
```

### 3. Example Conversations

#### Creating a Todo
```
User: "Add a todo to finish the report by Friday"
AI: "I've created a todo 'finish the report' with due date set to this Friday."
```

#### Viewing Todos
```
User: "Show me my todos"
AI: "Here are your active todos: 1. finish the report (due: Friday) 2. buy groceries (due: tomorrow)"
```

#### Updating a Todo
```
User: "Mark buy groceries as complete"
AI: "I've marked 'buy groceries' as complete."
```

## Architecture Components

### 1. Chat API
- Stateless endpoint at `/api/v1/chat`
- Handles authentication and request/response formatting
- Manages conversation context retrieval and persistence

### 2. AI Agent Service
- Uses OpenAI Assistants API
- Interprets natural language requests
- Invokes appropriate MCP tools based on intent

### 3. MCP Tools
- Stateless tools for todo operations (create, read, update, delete, mark complete)
- Interact with database through service layer
- Return structured responses to the AI agent

### 4. Data Layer
- SQLModel ORM with Neon Serverless PostgreSQL
- Models for users, todos, conversations, and messages
- Proper relationships and validation rules

## Testing

Run the test suite:

```bash
cd backend
poetry run pytest
```

Run specific test categories:

```bash
# Unit tests
poetry run pytest tests/unit/

# Integration tests
poetry run pytest tests/integration/

# Contract tests
poetry run pytest tests/contract/
```

## Troubleshooting

### Common Issues

1. **Authentication failures**: Verify your auth token is valid and hasn't expired
2. **AI not understanding requests**: Ensure your OpenAI assistant is properly configured with the right instructions
3. **Database connection errors**: Check your DATABASE_URL configuration
4. **MCP tool failures**: Verify the MCP server is running and accessible

### Logs

Check the application logs for detailed error information:

```bash
# View logs in real-time
tail -f logs/app.log
```

## Next Steps

1. Explore the API documentation at `/docs` when running the server
2. Review the data models in `src/models/`
3. Examine the service implementations in `src/services/`
4. Check the MCP tools in `src/tools/`