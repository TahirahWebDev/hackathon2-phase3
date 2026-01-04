# Research: Conversational Todo AI

**Feature**: 003-conversational-todo-ai
**Date**: 2026-01-02
**Input**: Feature specification from `/specs/003-conversational-todo-ai/spec.md`

## Research Summary

This document consolidates research findings for implementing the conversational todo AI interface. All unknowns from the technical context have been resolved through research and analysis.

## AI & Agent Research

### OpenAI Agents SDK Implementation

**Decision**: Use OpenAI Assistants API to create and manage AI agents for processing natural language todo requests.

**Rationale**: The OpenAI Assistants API provides a managed way to create AI agents with memory and tools. It allows us to define specific instructions for the agent to interpret todo-related requests and interact with our custom MCP tools.

**Alternatives considered**:
- Custom GPT-based solution: More complex to implement and maintain
- LangChain agents: Would require more custom infrastructure
- OpenAI Functions: Less suitable for multi-step interactions

### Natural Language Processing Strategy

**Decision**: Use OpenAI Assistants with structured instructions and custom tools to process natural language input.

**Rationale**: The Assistants API can maintain conversation context and has built-in capabilities to understand natural language. By providing clear instructions and connecting to our custom tools, it can effectively interpret user intents related to todo management.

**Alternatives considered**:
- Custom NLP pipeline: Would require significant development and maintenance
- Third-party NLU services: Would add complexity and dependencies

### Tool Selection and Invocation Strategy

**Decision**: Implement MCP tools for each todo operation (create, read, update, delete, mark complete) and register them with the OpenAI Assistant.

**Rationale**: MCP tools provide a standardized way to connect AI agents to system functions. By defining specific tools for each todo operation, the agent can intelligently select and invoke the appropriate tool based on user intent.

**Alternatives considered**:
- Direct database access from agent: Violates the requirement that agents must use MCP tools
- Single generic tool: Would require more complex logic inside the tool

### Agent Lifecycle per Request

**Decision**: Create a thread per conversation and reuse it for the duration of the conversation. The agent itself is stateless but operates on the thread which maintains conversation context.

**Rationale**: OpenAI's Assistants API manages agent statelessness while threads provide a way to maintain conversation context. This approach aligns with the requirement for stateless agents while maintaining conversation context.

## MCP Server Research

### MCP Server Responsibilities

**Decision**: Implement an MCP server using the Official MCP SDK that exposes todo operations as standardized tools.

**Rationale**: MCP provides a standardized protocol for AI agents to interact with tools. Using the official SDK ensures compatibility and follows best practices for tool integration.

**Alternatives considered**:
- Custom API for tools: Would not be compatible with standard AI agent frameworks
- Direct database access: Would violate MCP compliance requirements

### Stateless MCP Tools for Todo Operations

**Decision**: Create stateless MCP tools that perform specific todo operations (create, read, update, delete, mark complete) and persist state via database operations only.

**Rationale**: This approach satisfies the constitutional requirement that MCP tools must be stateless while still providing the necessary functionality. All state is persisted in the database.

**Alternatives considered**:
- Stateful tools: Would violate constitutional requirements
- Single complex tool: Would be harder to maintain and debug

### Database Interaction via MCP Tools

**Decision**: MCP tools will interact with the database through the existing service layer using SQLModel and Neon DB.

**Rationale**: This maintains consistency with the existing architecture from Phase II while ensuring proper data access patterns. The tools act as an interface between the AI agent and the data layer.

### Error Propagation from MCP Tools to Agent

**Decision**: MCP tools will return structured error responses that the AI agent can interpret and communicate to the user appropriately.

**Rationale**: Proper error handling ensures a good user experience when operations fail. Structured error responses allow the agent to provide meaningful feedback.

## Chat API Research

### Stateless Chat Endpoint Structure

**Decision**: Implement a FastAPI endpoint that accepts user messages, authenticates the user, retrieves conversation context, invokes the AI agent, and returns the response.

**Rationale**: FastAPI provides a robust framework for building APIs with automatic validation and documentation. The stateless approach means each request contains all necessary information.

**Alternatives considered**:
- WebSocket connections: More complex than needed for this use case
- Server-sent events: Not necessary for simple request-response pattern

### Conversation Context Retrieval and Persistence

**Decision**: Store conversation context in the database, with the API endpoint retrieving and updating it as needed for each request.

**Rationale**: This approach maintains consistency with the constitutional requirement that all state must be persisted in the database. The API remains stateless while the data layer maintains state.

### Authentication Enforcement

**Decision**: Use the existing Better Auth system from Phase II to authenticate users before processing their requests.

**Rationale**: Reusing the existing authentication system maintains consistency and reduces complexity. It also satisfies the constitutional requirement to reuse Phase II components.

### Request/Response Lifecycle

**Decision**: The API endpoint will authenticate the user, retrieve their conversation context, pass the message to the AI agent, receive the response, update the conversation context, and return the response to the user.

**Rationale**: This provides a complete request/response cycle that handles all necessary steps while maintaining statelessness of the API itself.

## Data Research

### Conversation Data Model

**Decision**: Create a Conversation model that stores conversation metadata and history, linked to the User model, with references to related Todo items.

**Rationale**: This provides a clear structure for maintaining conversation context while linking it to the appropriate user and their todos.

### Relationship between Users, Conversations, and Todos

**Decision**: Users have many Conversations and many Todos. Conversations contain messages and context related to specific interactions, while Todos represent the task items being managed.

**Rationale**: This maintains proper data relationships while allowing for multiple conversations per user and proper ownership of todos.

### Persistence Strategy

**Decision**: Use SQLModel with Neon Serverless PostgreSQL for all data persistence, following the same patterns established in Phase II.

**Rationale**: This maintains consistency with the existing architecture and satisfies constitutional requirements for the technology stack.

## Integration Research

### Chat API ↔ Agent Interaction

**Decision**: The Chat API will interact with the OpenAI Assistant API, passing user messages and receiving responses, while managing authentication and conversation state.

**Rationale**: This provides a clean separation between the web API and the AI processing, allowing each to scale independently.

### Agent ↔ MCP Tool Interaction

**Decision**: The OpenAI Assistant will interact with our MCP tools through the standard tool calling mechanism, with the MCP server handling the actual database operations.

**Rationale**: This follows the architectural pattern required by the specification and constitution, with the agent using MCP tools for all data operations.

### MCP ↔ Database Interaction

**Decision**: MCP tools will interact with the database through the existing service layer, maintaining consistency with the Phase II architecture.

**Rationale**: This ensures consistency in data access patterns and leverages existing infrastructure.