# API Contracts: Conversational Todo AI

**Feature**: 003-conversational-todo-ai
**Date**: 2026-01-02
**Input**: Feature specification from `/specs/003-conversational-todo-ai/spec.md`

## Overview

This document defines the API contracts for the conversational todo AI interface. The API follows REST principles with stateless endpoints that integrate with the authentication system from Phase II.

## Authentication

All endpoints require authentication using the Better Auth system from Phase II. Authentication is performed via JWT tokens in the Authorization header:

```
Authorization: Bearer <jwt_token>
```

## Endpoints

### Chat Endpoint

**POST** `/api/v1/chat`

**Description**: Process a user's natural language message and return an AI-generated response related to todo management.

**Request**:
```json
{
  "message": "Create a todo to buy groceries tomorrow",
  "conversation_id": "optional-conversation-uuid"
}
```

**Response (Success)** - `200 OK`:
```json
{
  "response": "I've created a todo 'buy groceries' with due date set to tomorrow.",
  "conversation_id": "conversation-uuid",
  "todo_id": "optional-todo-uuid-if-created"
}
```

**Response (Validation Error)** - `400 Bad Request`:
```json
{
  "error": "Invalid input",
  "details": "Message field is required"
}
```

**Response (Authentication Error)** - `401 Unauthorized`:
```json
{
  "error": "Authentication required"
}
```

**Response (Processing Error)** - `500 Internal Server Error`:
```json
{
  "error": "Failed to process request"
}
```

### Get Conversation History

**GET** `/api/v1/chat/conversations/{conversation_id}/history`

**Description**: Retrieve the message history for a specific conversation.

**Path Parameters**:
- `conversation_id`: UUID of the conversation

**Response (Success)** - `200 OK`:
```json
{
  "conversation_id": "conversation-uuid",
  "messages": [
    {
      "id": "message-uuid",
      "role": "user",
      "content": "Create a todo to buy groceries",
      "timestamp": "2023-10-01T10:00:00Z"
    },
    {
      "id": "message-uuid",
      "role": "assistant",
      "content": "I've created the todo 'buy groceries'.",
      "timestamp": "2023-10-01T10:00:05Z"
    }
  ]
}
```

**Response (Authentication Error)** - `401 Unauthorized`:
```json
{
  "error": "Authentication required"
}
```

**Response (Not Found)** - `404 Not Found`:
```json
{
  "error": "Conversation not found"
}
```

### List User Conversations

**GET** `/api/v1/chat/conversations`

**Description**: Retrieve a list of conversations for the authenticated user.

**Response (Success)** - `200 OK`:
```json
{
  "conversations": [
    {
      "id": "conversation-uuid",
      "title": "Grocery list",
      "created_at": "2023-10-01T10:00:00Z",
      "updated_at": "2023-10-01T10:00:00Z"
    }
  ]
}
```

**Response (Authentication Error)** - `401 Unauthorized`:
```json
{
  "error": "Authentication required"
}
```

## Error Handling

All API endpoints follow a consistent error response format:

```json
{
  "error": "Descriptive error message",
  "details": "Optional additional details"
}
```

## Security Considerations

- All endpoints require authentication
- Users can only access their own conversations
- Input is validated to prevent injection attacks
- Rate limiting should be implemented at the infrastructure level