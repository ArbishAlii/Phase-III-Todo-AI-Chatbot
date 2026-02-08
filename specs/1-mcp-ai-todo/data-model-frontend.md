# Frontend & AI Logic Data Model: AI Todo Chatbot (MCP)

## Frontend State Models

### Message (Client-side)
Represents a single message in the chat interface.

**Properties:**
- `id`: string - Unique identifier for the message
- `role`: 'user' | 'assistant' - Role of the message sender
- `content`: string - Content of the message
- `timestamp`: Date - When the message was created

**State Flow:**
1. User sends message → Added to state with role='user'
2. AI responds → Added to state with role='assistant'
3. Messages rendered chronologically in chat UI

### Chat UI State
Represents the state of the chat interface.

**Properties:**
- `messages`: Array<Message> - Current conversation history
- `inputValue`: string - Current value in message input field
- `isLoading`: boolean - Whether AI is processing the message
- `isAuthenticated`: boolean - Whether user is logged in

## API Contract Models

### Chat Request
Request sent to the chat endpoint.

**Properties:**
- `message`: string - User's natural language request

### Chat Response
Response received from the chat endpoint.

**Properties:**
- `success`: boolean - Whether the request was successful
- `response`: string - AI's response to the user
- `error`?: string - Error message if request failed
- `tool_executions`?: Array<Object> - Details of any tools executed
- `conversation_id`?: string - ID of the conversation

## AI Agent Interaction Flow

### Natural Language Processing Flow
1. **Input**: User enters natural language request
2. **History Fetch**: System retrieves conversation history from DB
3. **AI Processing**: OpenAI Agent processes request with conversation context
4. **Tool Selection**: AI determines which MCP tools to execute
5. **Tool Execution**: MCP tools perform database operations
6. **Response Generation**: AI generates natural language confirmation
7. **Persistence**: Both user message and AI response saved to DB
8. **Output**: Response returned to frontend

### Message Lifecycle
- **User Message**: Created when user submits input → Saved to DB → Displayed in UI
- **AI Message**: Created when AI generates response → Contains tool execution results → Saved to DB → Displayed in UI

## Frontend-Backend Communication

### Client-Server Interface
- **Endpoint**: `POST /api/{user_id}/chat`
- **Authorization**: JWT Bearer token required
- **Request Format**: JSON with message content
- **Response Format**: JSON with AI response and execution status

### Error Handling
- **Client Errors**: Invalid input, network issues
- **Server Errors**: Database connectivity, tool execution failures
- **AI Errors**: Processing failures, rate limits
- **Recovery**: Graceful error messages, retry mechanisms

## Component Architecture

### ChatPage Component
- Manages chat UI state (messages, loading status)
- Handles authentication checks
- Processes user input and displays responses
- Integrates with API client

### Message Components
- Different styling for user vs assistant messages
- Timestamp display
- Auto-scrolling to latest message

### API Integration Layer
- Centralized API client with JWT handling
- Dedicated chat API methods
- Error handling and retry logic