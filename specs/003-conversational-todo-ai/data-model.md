# Data Model: Conversational Todo AI

**Feature**: 003-conversational-todo-ai
**Date**: 2026-01-02
**Input**: Feature specification from `/specs/003-conversational-todo-ai/spec.md`

## Summary

This document defines the data models required for the conversational todo AI interface. The models extend the existing Phase II models to support conversation context and AI interactions while maintaining compatibility with the existing todo and user systems.

## Entity Models

### User Model (Extended from Phase II)

**Description**: Represents an authenticated user with access to their own todos and conversations.

**Fields**:
- `id`: UUID (Primary Key)
- `email`: String (Unique, Required)
- `name`: String (Required)
- `created_at`: DateTime (Required, Auto-generated)
- `updated_at`: DateTime (Required, Auto-generated)

**Relationships**:
- One-to-Many: User → Todos
- One-to-Many: User → Conversations

### Todo Model (Extended from Phase II)

**Description**: Represents a user's task item with properties like title, description, due date, completion status, and ownership.

**Fields**:
- `id`: UUID (Primary Key)
- `title`: String (Required)
- `description`: Text (Optional)
- `due_date`: DateTime (Optional)
- `completed`: Boolean (Default: False)
- `user_id`: UUID (Foreign Key to User)
- `created_at`: DateTime (Required, Auto-generated)
- `updated_at`: DateTime (Required, Auto-generated)

**Relationships**:
- Many-to-One: Todo → User
- Many-to-Many: Todo ↔ Conversation (through conversation_todos association table)

### Conversation Model (New for Phase III)

**Description**: Represents a user's conversation session with the AI agent, including context and history.

**Fields**:
- `id`: UUID (Primary Key)
- `user_id`: UUID (Foreign Key to User)
- `title`: String (Generated from first message or user-provided)
- `created_at`: DateTime (Required, Auto-generated)
- `updated_at`: DateTime (Required, Auto-generated)
- `metadata`: JSON (Optional, for storing conversation context)

**Relationships**:
- Many-to-One: Conversation → User
- One-to-Many: Conversation → Messages
- Many-to-Many: Conversation ↔ Todo (through conversation_todos association table)

### Message Model (New for Phase III)

**Description**: Represents individual messages within a conversation, including both user input and AI responses.

**Fields**:
- `id`: UUID (Primary Key)
- `conversation_id`: UUID (Foreign Key to Conversation)
- `role`: String (Required, Enum: "user", "assistant", "system")
- `content`: Text (Required)
- `timestamp`: DateTime (Required, Auto-generated)
- `metadata`: JSON (Optional, for storing AI-specific data)

**Relationships**:
- Many-to-One: Message → Conversation

### ConversationTodo Association Model (New for Phase III)

**Description**: Junction table to represent the many-to-many relationship between conversations and todos.

**Fields**:
- `conversation_id`: UUID (Foreign Key to Conversation, Part of Primary Key)
- `todo_id`: UUID (Foreign Key to Todo, Part of Primary Key)
- `created_at`: DateTime (Required, Auto-generated)

**Relationships**:
- Many-to-One: ConversationTodo → Conversation
- Many-to-One: ConversationTodo → Todo

## Validation Rules

### User Model
- Email must be a valid email format
- Email must be unique across all users
- Name must not be empty

### Todo Model
- Title must not be empty
- Due date must be a valid future date if provided
- User ID must reference an existing user
- Completed status must be a boolean value

### Conversation Model
- User ID must reference an existing user
- Title can be auto-generated if not provided
- Metadata must be valid JSON if provided

### Message Model
- Conversation ID must reference an existing conversation
- Role must be one of "user", "assistant", or "system"
- Content must not be empty
- Timestamp must be in the past or present

## State Transitions

### Todo Model
- `completed` field transitions from `False` to `True` when marked complete
- `completed` field transitions from `True` to `False` when marked incomplete
- `due_date` can be updated to a future date
- `title` and `description` can be updated while preserving other fields

### Conversation Model
- New conversations start with an empty message history
- Conversations are updated with each new message
- Title can be updated based on conversation content

## Database Schema

```sql
-- Users table (from Phase II)
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

-- Todos table (from Phase II with extensions)
CREATE TABLE todos (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    due_date TIMESTAMP,
    completed BOOLEAN DEFAULT FALSE,
    user_id UUID NOT NULL REFERENCES users(id),
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

-- Conversations table (new for Phase III)
CREATE TABLE conversations (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id),
    title VARCHAR(255),
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    metadata JSONB
);

-- Messages table (new for Phase III)
CREATE TABLE messages (
    id UUID PRIMARY KEY,
    conversation_id UUID NOT NULL REFERENCES conversations(id),
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    metadata JSONB
);

-- Conversation-Todos association table (new for Phase III)
CREATE TABLE conversation_todos (
    conversation_id UUID NOT NULL REFERENCES conversations(id),
    todo_id UUID NOT NULL REFERENCES todos(id),
    created_at TIMESTAMP NOT NULL,
    PRIMARY KEY (conversation_id, todo_id)
);
```

## Indexes

- Index on `todos.user_id` for efficient user todo queries
- Index on `conversations.user_id` for efficient user conversation queries
- Index on `messages.conversation_id` for efficient conversation message queries
- Index on `todos.completed` for efficient filtering of completed/incomplete todos
- Index on `todos.due_date` for efficient due date queries