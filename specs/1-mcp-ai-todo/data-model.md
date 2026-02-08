# Data Model: AI Todo Chatbot (MCP)

## Entities

### Conversation
Represents a user's chat session with the AI assistant.

**Fields:**
- `id`: UUID (Primary Key, auto-generated) - Unique conversation identifier
- `user_id`: UUID (Foreign Key to users.id) - Owner user ID for access control
- `title`: String (Optional, max 200 chars) - Conversation title (derived from first message or user input)
- `created_at`: DateTime - Timestamp when conversation was created
- `updated_at`: DateTime - Timestamp when conversation was last updated

**Relationships:**
- Belongs to one User
- Has many Messages

### Message
Represents a single turn in a conversation between user and AI.

**Fields:**
- `id`: UUID (Primary Key, auto-generated) - Unique message identifier
- `conversation_id`: UUID (Foreign Key to conversations.id) - Associated conversation
- `user_id`: UUID (Foreign Key to users.id) - Owner user ID for access control
- `role`: String (Enum: user|assistant|system) - Role of the message sender
- `content`: String (max 50,000 chars) - Message content
- `created_at`: DateTime - Timestamp when message was created
- `updated_at`: DateTime - Timestamp when message was last updated

**Relationships:**
- Belongs to one Conversation
- Belongs to one User

### Task
Represents a todo item that can be managed via the AI assistant.

**Fields:**
- `id`: Integer (Primary Key, auto-increment) - Unique task identifier
- `user_id`: UUID (Foreign Key to users.id) - Owner user ID for access control
- `title`: String (Required, 1-500 chars) - Task title
- `description`: String (Optional, max 5000 chars) - Task description
- `is_completed`: Boolean - Task completion status (default: false)
- `created_at`: DateTime - Timestamp when task was created
- `updated_at`: DateTime - Timestamp when task was last updated

**Relationships:**
- Belongs to one User

## Database Schema Relationships

```
Users (1) <---> (Many) Conversations
Users (1) <---> (Many) Messages
Users (1) <---> (Many) Tasks
Conversations (1) <---> (Many) Messages
```

## Access Control Patterns

All operations must enforce user_id isolation:
- Conversation operations: Verify `conversation.user_id` matches authenticated user
- Message operations: Verify `message.user_id` matches authenticated user
- Task operations: Verify `task.user_id` matches authenticated user

## Indexing Strategy

- Index on `user_id` fields for all entities (conversations, messages, tasks)
- Index on `conversation_id` in messages table for efficient conversation queries
- Index on `is_completed` in tasks table for efficient status-based queries

## Validation Rules

- Conversation title: Optional, max 200 characters
- Message content: Required, max 50,000 characters
- Message role: Must be one of "user", "assistant", or "system"
- Task title: Required, 1-500 characters
- Task description: Optional, max 5000 characters

## Frontend Models

### Client-Side Message State
- `id`: string - Unique identifier for the message
- `role`: 'user' | 'assistant' - Role of the message sender
- `content`: string - Content of the message
- `timestamp`: Date - When the message was created

### Chat API Request/Response
- Request: `{ message: string }`
- Response: `{ success: boolean, response: string, error?: string, tool_executions?: Array<Object>, conversation_id?: string }`