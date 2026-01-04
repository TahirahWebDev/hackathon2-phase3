# Conversational Todo AI Documentation

## Overview
The Conversational Todo AI system allows users to manage their todos using natural language. The system uses OpenAI's GPT models to interpret user requests and perform todo operations via MCP tools.

## Architecture
- **Frontend**: Not implemented in this phase (reuses Phase II frontend)
- **Backend**: Python/FastAPI with SQLModel for database operations
- **AI Logic**: OpenAI Agents SDK for natural language processing
- **Tooling**: Model Context Protocol (MCP) for AI integration
- **Database**: Neon Serverless PostgreSQL with SQLModel ORM

## API Endpoints
- `POST /api/v1/chat` - Process natural language todo requests
- `GET /api/v1/chat/conversations/{conversation_id}/history` - Get conversation history
- `GET /api/v1/chat/conversations` - List user's conversations

## Data Models
- User: Represents an authenticated user
- Todo: Represents a user's task item
- Conversation: Represents a conversation session with the AI
- Message: Represents individual messages in a conversation

## Configuration
The system uses environment variables for configuration:
- OPENAI_API_KEY: API key for OpenAI services
- DATABASE_URL: Connection string for the PostgreSQL database
- SECRET_KEY: Secret key for JWT token generation

## MCP Tools
The system implements several MCP tools for todo operations:
- create_todo: Creates a new todo item
- get_todos: Retrieves all todos for a user
- get_todo: Retrieves a specific todo by ID
- update_todo: Updates a specific todo
- delete_todo: Deletes a specific todo
- toggle_todo_completion: Toggles the completion status of a todo