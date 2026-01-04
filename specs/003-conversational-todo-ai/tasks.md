---

description: "Task list for Conversational Todo AI implementation"
---

# Tasks: Conversational Todo AI

**Input**: Design documents from `/specs/003-conversational-todo-ai/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

## Constitutional Compliance Checks

Before task execution, ensure each task:

- [x] Aligns with Spec-Driven Development: Each task is traceable to approved specification
- [x] Follows Agent-Centric Development: Tasks must be implementable by AI agents without human coding
- [x] Uses Required Technology Stack: Phase I: console only; Phase II: Python REST API, Neon Serverless PostgreSQL, SQLModel, Next.js, Better Auth; Phase III: AI Logic: OpenAI Agents SDK, Conversational Interface: Stateless chat API, Tooling: Model Context Protocol (MCP), MCP Server: Official MCP SDK, Architecture: Agent-driven task management, State Management: Persist conversation and task state in database
- [x] Maintains Phase Governance: No future-phase features included in current phase tasks
- [x] Meets Quality Assurance Standards: Testing and validation requirements included
- [x] MCP Compliance: AI agents interact only via MCP tools (Phase III+)
- [x] State Management: Conversation and task state persistence in database (Phase III+)
- [x] Phase III Rules: No autonomous background agents, no multi-agent orchestration beyond documented scope

<!--
  ============================================================================
  IMPORTANT: The tasks below are SAMPLE TASKS for illustration purposes only.

  The /sp.tasks command MUST replace these with actual tasks based on:
  - User stories from spec.md (with their priorities P1, P2, P3...)
  - Feature requirements from plan.md
  - Entities from data-model.md
  - Endpoints from contracts/

  Tasks MUST be organized by user story so each story can be:
  - Implemented independently
  - Tested independently
  - Delivered as an MVP increment

  DO NOT keep these sample tasks in the generated tasks.md file.
  ============================================================================
-->

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure per implementation plan in backend/
- [x] T002 Initialize Python 3.11 project with FastAPI, OpenAI Agents SDK, Official MCP SDK, SQLModel dependencies
- [x] T003 [P] Configure linting and formatting tools (black, flake8, mypy)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

Examples of foundational tasks (adjust based on your project):

- [x] T004 Setup database schema and migrations framework using SQLModel
- [x] T005 [P] Implement authentication middleware using Better Auth from Phase II
- [x] T006 [P] Setup API routing and middleware structure in backend/src/api/
- [x] T007 Create base models/entities that all stories depend on (User, Todo models)
- [x] T008 Configure error handling and logging infrastructure
- [x] T009 Setup environment configuration management
- [x] T010 Create base service layer with TodoService
- [x] T011 Initialize OpenAI client configuration
- [x] T012 Initialize MCP server configuration

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Natural Language Todo Creation (Priority: P1) 🎯 MVP

**Goal**: Enable users to create new todos by speaking or typing in natural language, with the AI agent interpreting the request and creating the appropriate todo item in the system.

**Independent Test**: Can be fully tested by having a user provide a natural language request like "Add a todo to buy groceries tomorrow" and verifying that a properly formatted todo item is created in the database with the correct content and due date.

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T013 [P] [US1] Contract test for chat endpoint in tests/contract/test_chat_api.py
- [x] T014 [P] [US1] Integration test for natural language todo creation in tests/integration/test_todo_creation.py

### Implementation for User Story 1

- [x] T015 [P] [US1] Create Conversation model in backend/src/models/conversation.py
- [x] T016 [P] [US1] Create Message model in backend/src/models/message.py
- [x] T017 [P] [US1] Create ConversationTodo association model in backend/src/models/conversation_todo.py
- [x] T018 [US1] Implement ConversationService in backend/src/services/conversation_service.py
- [x] T019 [US1] Implement MessageService in backend/src/services/message_service.py
- [x] T020 [US1] Create MCP tool for create todo operation in backend/src/tools/todo_tools.py
- [x] T021 [US1] Implement AgentService for OpenAI integration in backend/src/services/agent_service.py
- [x] T022 [US1] Implement chat API endpoint in backend/src/api/chat_endpoint.py
- [x] T023 [US1] Add authentication enforcement to chat endpoint
- [x] T024 [US1] Add conversation persistence logic to chat endpoint
- [x] T025 [US1] Add logging for user story 1 operations

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Natural Language Todo Management (Priority: P2)

**Goal**: Enable users to view, update, delete, or mark todos as complete/incomplete using natural language commands, with the AI agent interpreting the request and performing the appropriate operation.

**Independent Test**: Can be fully tested by having a user with existing todos issue natural language commands to view, update, delete, or mark todos as complete, and verifying the operations are performed correctly.

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [x] T026 [P] [US2] Contract test for conversation history endpoint in tests/contract/test_conversation_api.py
- [x] T027 [P] [US2] Integration test for natural language todo management in tests/integration/test_todo_management.py

### Implementation for User Story 2

- [x] T028 [P] [US2] Create MCP tool for retrieve todos operation in backend/src/tools/todo_tools.py
- [x] T029 [P] [US2] Create MCP tool for update todo operation in backend/src/tools/todo_tools.py
- [x] T030 [P] [US2] Create MCP tool for delete todo operation in backend/src/tools/todo_tools.py
- [x] T031 [P] [US2] Create MCP tool for toggle completion operation in backend/src/tools/todo_tools.py
- [x] T032 [US2] Implement conversation history API endpoint in backend/src/api/chat_endpoint.py
- [x] T033 [US2] Implement user conversations list endpoint in backend/src/api/chat_endpoint.py
- [x] T034 [US2] Update AgentService to handle all todo operations in backend/src/services/agent_service.py
- [x] T035 [US2] Integrate with User Story 1 components (if needed)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Contextual Conversation Handling (Priority: P3)

**Goal**: Enable users to engage in multi-turn conversations where the AI agent maintains context and can reference previous interactions to understand ambiguous requests.

**Independent Test**: Can be fully tested by having a user engage in a multi-turn conversation where the AI correctly interprets references to previous todos or actions without the user having to repeat full details.

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [x] T036 [P] [US3] Integration test for multi-turn conversation handling in tests/integration/test_conversation_context.py
- [x] T037 [P] [US3] Unit test for conversation context management in tests/unit/test_conversation_context.py

### Implementation for User Story 3

- [x] T038 [P] [US3] Enhance Conversation model with metadata field for context in backend/src/models/conversation.py
- [x] T039 [US3] Implement conversation context retrieval in backend/src/services/conversation_service.py
- [x] T040 [US3] Update AgentService to maintain conversation context in backend/src/services/agent_service.py
- [x] T041 [US3] Implement entity reference resolution in backend/src/services/agent_service.py

**Checkpoint**: All user stories should now be independently functional

---

[Add more user story phases as needed, following the same pattern]

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T042 [P] Documentation updates in docs/
- [x] T043 Code cleanup and refactoring
- [x] T044 Performance optimization across all stories
- [x] T045 [P] Additional unit tests (if requested) in tests/unit/
- [x] T046 Security hardening
- [x] T047 Run quickstart.md validation

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (if tests requested):
Task: "Contract test for chat endpoint in tests/contract/test_chat_api.py"
Task: "Integration test for natural language todo creation in tests/integration/test_todo_creation.py"

# Launch all models for User Story 1 together:
Task: "Create Conversation model in backend/src/models/conversation.py"
Task: "Create Message model in backend/src/models/message.py"
Task: "Create ConversationTodo association model in backend/src/models/conversation_todo.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence