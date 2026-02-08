# Quickstart Guide: AI Todo Chatbot (MCP)

## Setup

### Prerequisites
- Python 3.11+
- Node.js 18+ (for frontend)
- PostgreSQL-compatible database (Neon DB recommended)
- OpenAI API key

### Installation

1. **Clone the repository**
```bash
git clone <repo-url>
cd <repo-name>
```

2. **Set up backend**
```bash
cd backend
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your database connection string and OpenAI API key
# OPENAI_API_KEY=your_openai_api_key_here
```

4. **Run database migrations**
```bash
cd backend
alembic upgrade head
```

5. **Start the backend server**
```bash
cd backend
uvicorn src.main:app --reload --port 8001
```

6. **Set up frontend** (in separate terminal)
```bash
cd frontend
npm install
npm run dev
```

## Usage

### MCP Tools

The AI Todo Chatbot exposes 5 MCP tools for task management:

#### 1. Add Task
```python
result = add_task(user_id="550e8400-e29b-41d4-a716-446655440000", title="Buy groceries", description="Milk, eggs, bread")
```

#### 2. List Tasks
```python
result = list_tasks(user_id="550e8400-e29b-41d4-a716-446655440000", status="all")  # Options: "all", "pending", "completed"
```

#### 3. Complete Task
```python
result = complete_task(user_id="550e8400-e29b-41d4-a716-446655440000", task_id=1)
```

#### 4. Delete Task
```python
result = delete_task(user_id="550e8400-e29b-41d4-a716-446655440000", task_id=1)
```

#### 5. Update Task
```python
result = update_task(user_id="550e8400-e29b-41d4-a716-446655440000", task_id=1, title="Updated title", description="Updated description")
```

### Chat Interface

Interact with the AI assistant through the web interface:

1. Navigate to `http://localhost:3000/chat`
2. Log in with your credentials
3. Type natural language requests like:
   - "Add a task called 'Buy groceries'"
   - "List all my tasks"
   - "Complete task 'Buy groceries'"
   - "Delete task 'Buy groceries'"
   - "Update task 'Buy groceries' to 'Buy milk and eggs'"

### API Endpoints

- Backend API: `http://localhost:8001`
- Chat Endpoint: `POST /api/{user_id}/chat`
- Frontend Chat Interface: `http://localhost:3000/chat`
- Auth is protected via Better Auth JWT tokens

## Architecture

### Key Components
- **SQLModels**: `Conversation` and `Message` in `backend/src/models/chat.py`
- **MCP Server**: Tools implementation in `backend/src/api/mcp_server.py`
- **AI Agent**: Natural language processing in `backend/src/api/agent_logic.py`
- **Chat API**: Endpoint orchestration in `backend/src/api/routes/chat.py`
- **Frontend**: Next.js chat interface in `frontend/src/app/chat/page.tsx`
- **Database**: Neon Serverless PostgreSQL with 100% stateless operations

### Data Flow
1. User sends message to `/api/{user_id}/chat` endpoint
2. System fetches conversation history from DB
3. AI agent processes natural language with conversation context
4. AI determines appropriate MCP tools to execute
5. MCP tools perform database operations with user isolation
6. AI generates natural language confirmation
7. Both user message and AI response saved to DB
8. Response returned to frontend for display

### Security
- All operations enforce user_id isolation
- JWT authentication required for all API access
- No in-memory state - all data fetched from database
- Input validation and UUID format checking
- Natural language processing with safe tool execution

## Development

### Running Tests
```bash
cd backend
pytest
```

### Adding New Features
1. Update the specification in `specs/1-mcp-ai-todo/spec.md`
2. Create a new plan using `/sp.plan`
3. Generate tasks using `/sp.tasks`
4. Implement following the agentic workflow