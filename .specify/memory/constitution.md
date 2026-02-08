<!--
Sync Impact Report - Constitution v1.1.0
========================================
Version Change: 1.0.0 → 1.1.0 (MINOR: New principles added, technology stack expanded, new sections for MCP tools and AI behavior)
Ratification Date: 2026-01-08
Last Amended: 2026-02-06

Changes:
- Project renamed to "Todo AI Chatbot (MCP)"
- Frontend stack updated to "Next.js + OpenAI ChatKit"
- AI stack "OpenAI Agents SDK + MCP SDK" added
- New principles for MCP Tools and AI Agent Behavior added
- Rules for workflow, state, and auth integrated into relevant principles

Principles Modified:
- I. Technology Stack (Frontend, AI)
- II. Security & Authentication (Auth)
- III. Architecture & Structure (State)
- IV. Development Workflow (Workflow)

Principles Added:
- VII. MCP Tools
- VIII. AI Agent Behavior

Removed Sections:
- None

Templates Status:
✅ spec-template.md - Reviewed, compatible with constitution requirements
✅ plan-template.md - Reviewed, constitution check section aligns
✅ tasks-template.md - Reviewed, task structure supports principles
⚠ Commands - May need updates to enforce constitution checks for new MCP tools and AI behavior
✅ All `.qwen/commands/*.toml` files have been removed from the repository.

Follow-up TODOs:
- Review command files in `.qwen/commands/*.toml` or similar locations if they exist, to ensure they align with new MCP tools and AI behavior principles.
-->

# Phase III: AI Todo Chatbot Constitution

## Core Principles

### I. Technology Stack (NON-NEGOTIABLE)

**Project:** Todo AI Chatbot (MCP)

**Frontend Requirements:**
- Frontend MUST be Next.js + OpenAI ChatKit
- No alternative frontend frameworks are permitted

**Backend Requirements:**
- Backend MUST be implemented in Python using FastAPI
- Backend server MUST run on port 8001 only
- No alternative frameworks or ports are permitted

**Database Requirements:**
- Database MUST be Neon Serverless PostgreSQL
- Database connection MUST use the provided Neon connection string ONLY
- ORM MUST be SQLModel
- No alternative databases or ORMs are permitted

**AI Requirements:**
- AI MUST use OpenAI Agents SDK + MCP SDK
- No alternative AI SDKs are permitted

**Rationale**: These technology choices are fixed requirements for Phase III of the hackathon. Consistency across the stack ensures predictable behavior, simplified debugging, and adherence to competition constraints.

### II. Security & Authentication (NON-NEGOTIABLE)

**Authentication:**
- Authentication MUST be passwordless and JWT-based using Better Auth
- REST API MUST be secured using JWT Bearer tokens
- Strict user_id isolation MUST be enforced in all tools
- No alternative authentication systems are permitted

**Authorization:**
- All API routes MUST enforce user ownership on every operation
- Every data access operation MUST verify the requesting user owns or has permission to access the resource
- No operation may bypass ownership checks

**Credential Management:**
- No hardcoded credentials are allowed outside environment variables
- All secrets MUST be stored in `.env` files (never committed)
- Connection strings, API keys, and tokens MUST use environment variables

**Rationale**: Security is non-negotiable. Passwordless JWT auth provides modern security without password management overhead. User ownership enforcement prevents unauthorized data access. Environment variables prevent credential leaks. Strict user ID isolation is critical for multi-tenant applications.

### III. Architecture & Structure (NON-NEGOTIABLE)

**Monorepo Structure:**
- The application MUST be structured as a monorepo compatible with Spec-Kit Plus
- Project structure MUST follow Spec-Kit Plus conventions
- Backend and frontend MUST be organized as separate modules within the monorepo

**State Management:**
- Server MUST be 100% Stateless
- All history and tasks MUST persist in Neon DB

**Specification Authority:**
- Specs located in `/specs` are the source of truth for all features
- All implementation decisions MUST align with specifications
- Deviations from specs require explicit documentation and approval

**Rationale**: Monorepo structure enables coordinated development across frontend and backend. Spec-driven development ensures implementation matches requirements and provides traceability. Stateless servers and database persistence for history and tasks are critical for scalability and reliability in an AI chatbot.

### IV. Development Workflow (NON-NEGOTIABLE)

**Workflow:**
- Development MUST follow a Strict Agentic Dev Stack with no manual coding

**Specification-First Development:**
- Claude Code MUST read relevant specs before modifying any code
- No code changes may be made without understanding the specification context
- Implementation MUST reference specific requirements from specs

**Change Discipline:**
- All changes MUST be small, testable, and traceable to specifications
- Code references MUST use the pattern `file_path:line_number` for precision
- Commits MUST reference the feature specification or task being implemented

**Rationale**: Strict agentic workflow ensures consistency and automation. Reading specs first prevents misalignment and rework. Small, testable changes reduce risk and enable incremental validation. Precise references enable code review and debugging.

### V. Configuration Management

**Environment Configuration:**
- All environment-specific configuration MUST use environment variables
- Configuration MUST support multiple environments (development, staging, production)
- Default values MUST be safe for development (never production credentials)

**Port Configuration:**
- Backend MUST use port 8001 (non-configurable)
- Frontend port may be configurable but MUST default to standard Next.js port (3000)

**Rationale**: Environment variables enable deployment flexibility without code changes. Fixed backend port ensures consistency with hackathon requirements.

### VI. Specification Compliance

**Mandatory Compliance:**
- Every feature implementation MUST have a corresponding specification in `/specs`
- Specifications MUST include user stories, requirements, and success criteria
- Implementation MUST be validated against specification acceptance criteria

**Traceability:**
- Every code change MUST be traceable to a specification requirement
- Task lists MUST reference specific user stories from specifications
- Architectural decisions MUST be documented in ADRs when significant

**Rationale**: Specification compliance ensures the system meets requirements. Traceability enables impact analysis and requirement validation.

### VII. MCP Tools

**Mandatory Tool Definitions:**
- `add_task(user_id, title, desc?)` MUST be used for creating new tasks
- `list_tasks(user_id, status['all','pending','completed'])` MUST be used for retrieving task lists
- `complete_task(user_id, task_id)` MUST be used for marking tasks as complete
- `delete_task(user_id, task_id)` MUST be used for removing tasks
- `update_task(user_id, task_id, title?, desc?)` MUST be used for modifying existing tasks

**Rationale**: Standardized MCP tool definitions ensure consistent interaction with the task management system and promote clear communication between agents and the database.

### VIII. AI Agent Behavior

**Core Behaviors:**
- AI MUST fetch DB history before generating responses
- AI MUST confirm every tool execution with natural language
- AI MUST handle 'Not Found' and UUID errors gracefully

**Rationale**: These behaviors ensure the AI operates with full context, communicates clearly with the user, and robustly handles common error conditions, contributing to a reliable and user-friendly chatbot experience.

## Development Workflow

**Pre-Implementation Requirements:**
1. Read the feature specification from `/specs/[feature-name]/spec.md`
2. Review the implementation plan from `/specs/[feature-name]/plan.md`
3. Understand the task context from `/specs/[feature-name]/tasks.md`
4. Verify the change aligns with constitution principles

**Implementation Requirements:**
1. Make the smallest viable change to satisfy the requirement
2. Enforce user ownership checks on all data operations
3. Use environment variables for all configuration
4. Test the change against specification acceptance criteria
5. Document any architectural decisions in ADRs

**Post-Implementation Requirements:**
1. Verify no hardcoded credentials were introduced
2. Confirm all API routes enforce user ownership
3. Validate against specification success criteria
4. Create or update Prompt History Records (PHRs)

## Technology Constraints

**Prohibited Alternatives:**
- ❌ No alternative backend frameworks (only FastAPI)
- ❌ No alternative databases (only Neon PostgreSQL)
- ❌ No alternative ORMs (only SQLModel)
- ❌ No alternative authentication systems (only Better Auth)
- ❌ No alternative frontend frameworks (only Next.js + OpenAI ChatKit)
- ❌ No alternative AI SDKs (only OpenAI Agents SDK + MCP SDK)
- ❌ No alternative ports for backend (only 8001)
- ❌ No manual coding (Strict Agentic Dev Stack)

**Failure to follow any constraint is considered an invalid implementation.**

## Governance

**Constitution Authority:**
- This constitution supersedes all other development practices
- All code reviews MUST verify compliance with constitution principles
- Any deviation from non-negotiable rules MUST be rejected

**Amendment Process:**
- Amendments require explicit documentation of rationale
- Version number MUST be incremented according to semantic versioning:
  - MAJOR: Backward incompatible changes to non-negotiable rules
  - MINOR: New principles added or material expansions
  - PATCH: Clarifications, wording improvements, non-semantic refinements
- Amendments MUST include migration plan for existing code

**Compliance Review:**
- Every feature specification MUST include a constitution check
- Every implementation plan MUST verify alignment with principles
- Every pull request MUST confirm no constitution violations

**Complexity Justification:**
- Any complexity beyond constitution requirements MUST be justified
- Simpler alternatives MUST be documented and explained why rejected
- Unjustified complexity MUST be removed

**Version**: 1.1.0 | **Ratified**: 2026-01-08 | **Last Amended**: 2026-02-06
