"""AI Agent Logic for orchestrating tools and chat history."""
import asyncio
import json
from typing import Dict, Any, List
from sqlmodel import Session, select
from datetime import datetime
import uuid

from openai import OpenAI
from ..database import engine
from ..models.chat import Conversation, Message
from .mcp_server import MCP_TOOLS


class AIAgent:
    """AI Agent that manages conversations and orchestrates MCP tools."""

    def __init__(self, api_key: str):
        """Initialize the AI Agent with OpenAI API key."""
        self.client = OpenAI(api_key=api_key)

    def fetch_conversation_history(self, conversation_id: uuid.UUID) -> List[Dict[str, str]]:
        """
        Fetch conversation history from the database.

        Args:
            conversation_id: UUID of the conversation to fetch

        Returns:
            List of messages in OpenAI-compatible format
        """
        with Session(engine) as session:
            # Get messages ordered by creation date
            statement = select(Message).where(
                Message.conversation_id == conversation_id
            ).order_by(Message.created_at.asc())

            db_messages = session.exec(statement).all()

            # Convert to OpenAI format
            history = []
            for msg in db_messages:
                history.append({
                    "role": msg.role,
                    "content": msg.content
                })

        return history

    def save_message_to_db(self, conversation_id: uuid.UUID, user_id: uuid.UUID,
                          role: str, content: str) -> Message:
        """
        Save a message to the database.

        Args:
            conversation_id: UUID of the conversation
            user_id: UUID of the user
            role: Role of the message sender (user/assistant/system)
            content: Content of the message

        Returns:
            Saved Message object
        """
        message = Message(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        with Session(engine) as session:
            session.add(message)
            session.commit()
            session.refresh(message)

        return message

    def create_conversation(self, user_id: uuid.UUID, title: str = None) -> Conversation:
        """
        Create a new conversation in the database.

        Args:
            user_id: UUID of the user creating the conversation
            title: Optional title for the conversation

        Returns:
            Created Conversation object
        """
        conversation = Conversation(
            user_id=user_id,
            title=title,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        with Session(engine) as session:
            session.add(conversation)
            session.commit()
            session.refresh(conversation)

        return conversation

    def get_or_create_user_conversation(self, user_id: uuid.UUID) -> Conversation:
        """
        Get the most recent conversation for a user, or create a new one.

        Args:
            user_id: UUID of the user

        Returns:
            Conversation object
        """
        # Try to get the most recent conversation
        with Session(engine) as session:
            statement = select(Conversation).where(
                Conversation.user_id == user_id
            ).order_by(Conversation.updated_at.desc()).limit(1)

            conversation = session.exec(statement).first()

            # If no conversation exists, create a new one
            if not conversation:
                conversation = self.create_conversation(user_id)

        return conversation

    async def process_natural_language_request(self, user_id: str, user_message: str) -> Dict[str, Any]:
        """
        Process a natural language request from the user using AI and MCP tools.

        Args:
            user_id: UUID string of the user
            user_message: Natural language request from the user

        Returns:
            Dictionary with response and any tool execution results
        """
        # Convert user_id string to UUID
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            return {
                "error": "Invalid user_id format"
            }

        # Get or create user's conversation
        conversation = self.get_or_create_user_conversation(user_uuid)

        # Save user's message to database
        self.save_message_to_db(
            conversation_id=conversation.id,
            user_id=user_uuid,
            role="user",
            content=user_message
        )

        # Fetch conversation history
        history = self.fetch_conversation_history(conversation.id)

        # Define the tools that the AI can use (our MCP tools)
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Add a new task for the user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string", "description": "User ID"},
                            "title": {"type": "string", "description": "Title of the task"},
                            "description": {"type": "string", "description": "Optional description of the task"}
                        },
                        "required": ["user_id", "title"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "List tasks for the user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string", "description": "User ID"},
                            "status": {"type": "string", "enum": ["all", "pending", "completed"], "default": "all", "description": "Filter status"}
                        },
                        "required": ["user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_task",
                    "description": "Mark a task as completed",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string", "description": "User ID"},
                            "task_id": {"type": "integer", "description": "ID of the task to complete"}
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Delete a task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string", "description": "User ID"},
                            "task_id": {"type": "integer", "description": "ID of the task to delete"}
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Update a task's title or description",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string", "description": "User ID"},
                            "task_id": {"type": "integer", "description": "ID of the task to update"},
                            "title": {"type": "string", "description": "New title (optional)"},
                            "description": {"type": "string", "description": "New description (optional)"}
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            }
        ]

        try:
            # Call OpenAI with the conversation history and tools
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",  # or gpt-4 if available
                messages=history,
                tools=tools,
                tool_choice="auto"
            )

            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls

            # Handle tool calls if present
            if tool_calls:
                tool_results = []

                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    # Execute the tool
                    if function_name in MCP_TOOLS:
                        # Add user_id if not already present in the arguments
                        if "user_id" not in function_args:
                            function_args["user_id"] = user_id

                        result = MCP_TOOLS[function_name](**function_args)

                        # Format the natural language confirmation for the user
                        confirmation_content = self.format_tool_result_for_user(result, function_name)

                        # Save the tool execution result as an assistant message
                        ai_response = self.save_message_to_db(
                            conversation_id=conversation.id,
                            user_id=user_uuid,
                            role="assistant",
                            content=confirmation_content
                        )

                        tool_results.append({
                            "tool_call_id": tool_call.id,
                            "output": confirmation_content
                        })
                    else:
                        error_msg = f"Unknown tool: {function_name}"
                        tool_results.append({
                            "tool_call_id": tool_call.id,
                            "output": error_msg
                        })

                # If there were tool calls, return the results
                return {
                    "success": True,
                    "response": confirmation_content,  # Use the last confirmation
                    "tool_executions": tool_results,
                    "conversation_id": str(conversation.id)
                }
            else:
                # If no tool calls, return the assistant's message directly
                assistant_reply = response_message.content

                # Save the assistant's reply to the database
                ai_response = self.save_message_to_db(
                    conversation_id=conversation.id,
                    user_id=user_uuid,
                    role="assistant",
                    content=assistant_reply
                )

                return {
                    "success": True,
                    "response": assistant_reply,
                    "conversation_id": str(conversation.id)
                }

        except Exception as e:
            error_content = f"Sorry, I encountered an error processing your request: {str(e)}"

            # Save error message to the database
            self.save_message_to_db(
                conversation_id=conversation.id,
                user_id=user_uuid,
                role="assistant",
                content=error_content
            )

            return {
                "success": False,
                "error": str(e),
                "response": error_content
            }

    def format_tool_result_for_user(self, result: Dict[str, Any], tool_name: str) -> str:
        """
        Format the result of a tool execution into a natural language confirmation.

        Args:
            result: Result dictionary from tool execution
            tool_name: Name of the tool that was executed

        Returns:
            Formatted natural language confirmation
        """
        if not result.get("success"):
            error = result.get("error", "Unknown error occurred")
            return f"I'm sorry, but I couldn't complete that action: {error}"

        if tool_name == "add_task":
            task = result.get("task", {})
            title = task.get("title", "Untitled task")
            return f"I've added the task '{title}' to your list successfully!"

        elif tool_name == "list_tasks":
            tasks = result.get("tasks", [])
            if not tasks:
                return "You don't have any tasks at the moment."
            else:
                task_list = "\n".join([f"- {'✓' if task.get('is_completed') else '○'} {task.get('title', 'Untitled task')}" for task in tasks])
                return f"Here are your tasks:\n{task_list}"

        elif tool_name == "complete_task":
            task = result.get("task", {})
            title = task.get("title", "a task")
            return f"I've marked '{title}' as completed!"

        elif tool_name == "delete_task":
            message = result.get("message", "The task was deleted successfully!")
            return message

        elif tool_name == "update_task":
            task = result.get("task", {})
            title = task.get("title", "a task")
            return f"I've updated the task to '{title}'!"

        else:
            return f"The action was completed successfully: {result.get('message', '')}"