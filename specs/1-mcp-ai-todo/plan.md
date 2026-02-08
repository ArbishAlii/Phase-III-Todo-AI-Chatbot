# Implementation Plan: AI Todo Chatbot (MCP)

**Branch**: `1-mcp-ai-todo` | **Date**: 2026-02-06 | **Spec**: [specs/1-mcp-ai-todo/spec.md](specs/1-mcp-ai-todo/spec.md)
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

This plan outlines the Phase 3 implementation strategy for the AI Todo Chatbot. The primary goal is to enable users to manage todo tasks (add, list, complete, delete, update) through natural language interactions via a chat interface, with all operations persistently stored in a Neon DB.

The technical approach involves creating Conversation and Message SQLModels for Neon DB persistence, building an official MCP server with 5 stateless tools (add, list, complete, delete, update) that enforce strict user_id isolation, implementing AI Agentic Logic using the OpenAI Agents SDK to fetch DB history for every turn, and integrating a stateless POST `/api/{user_id}/chat` endpoint with a Next.js + ChatKit frontend.

## Technical Context

**Language/Version**: Python 3.11
**Primary Dependencies**: FastAPI, SQLModel, Neon DB, OpenAI Agents SDK, MCP SDK, Next.js, OpenAI ChatKit
**Storage**: Neon Serverless PostgreSQL
**Testing**: pytest
**Target Platform**: Linux server (backend), Web (frontend)
**Project Type**: Web application (monorepo)
**Performance Goals**: NEEDS CLARIFICATION
**Constraints**: 100% Stateless server logic, natural language confirmations for all tool actions, strict Agentic Workflow (no manual coding), backend server on port 8001 only, passwordless JWT-based authentication using Better Auth, strict user_id isolation in all tools, user ownership enforced on all API routes, all secrets in .env files.
**Scale/Scope**: NEEDS CLARIFICATION

## Constitution Check

## Constitution Check

*GATE: All principles align with the feature specification.*

- **I. Technology Stack**: All specified technologies (Next.js + OpenAI ChatKit, Python FastAPI on port 8001, Neon Serverless PostgreSQL with SQLModel, OpenAI Agents SDK + MCP SDK) are consistent with the constitution and feature specification. **PASS**
- **II. Security & Authentication**: Passwordless JWT-based authentication using Better Auth, strict `user_id` isolation, enforcement of user ownership on API routes, and environment variable management for secrets are all in line with the constitution. **PASS**
- **III. Architecture & Structure**: Monorepo structure, 100% stateless server logic with history/tasks in Neon DB, and reliance on `/specs` as the source of truth align with the constitution. **PASS**
- **IV. Development Workflow**: Adherence to a Strict Agentic Dev Stack with no manual coding, specification-first development, and disciplined change management (small, testable changes, precise code references) are consistent. **PASS**
- **V. Configuration Management**: Use of environment variables for configuration and the fixed backend port 8001 align with the constitution. **PASS**
- **VI. Specification Compliance**: The existence of a detailed feature specification (`spec.md`) with user stories, requirements, and success criteria ensures compliance and traceability. **PASS**
- **VII. MCP Tools**: The explicit definition and mandatory use of `add_task`, `list_tasks`, `complete_task`, `delete_task`, and `update_task` tools with `user_id` parameters are consistent. **PASS**
- **VIII. AI Agent Behavior**: The requirements for the AI to fetch DB history, confirm tool execution in natural language, and handle errors gracefully are consistent. **PASS**

**Overall**: All aspects of the implementation plan are in full compliance with the project constitution.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
backend/
├── src/
│   ├── models/           # SQLModel definitions for Conversation, Message, Task
│   ├── services/         # Business logic, database interactions
│   └── api/              # FastAPI endpoints, MCP tool implementations
└── tests/
    ├── unit/
    └── integration/

frontend/
├── src/
│   ├── components/       # React components for ChatKit UI
│   ├── pages/            # Next.js pages, e.g., /chat
│   └── services/         # API client for backend
└── tests/
    ├── unit/
    └── integration/
```

**Structure Decision**: The project will follow a monorepo structure with separate `backend/` and `frontend/` directories, aligning with the `Architecture & Structure` principles of the project constitution. The backend will house FastAPI services, SQLModels, and MCP tool implementations. The frontend will contain Next.js pages, React components, and API clients for the chat interface.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
