"""Chat API routes for AI Todo Chatbot."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
import uuid
from typing import Dict, Any
import os

from ...database import get_session
from ...models.chat import Conversation
from ..dependencies import get_current_user
from ..agent_logic import AIAgent

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/{user_id}/chat")
async def chat_endpoint(
    user_id: str,
    message_data: Dict[str, Any],
    current_user: str = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> Dict[str, Any]:
    """
    Main chat endpoint that orchestrates AI conversation and tool execution.

    Flow: Fetch DB history -> Run Agent -> Save to DB
    """
    # Validate user_id matches authenticated user
    if user_id != current_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden - user_id does not match authenticated user"
        )

    # Convert user_id string to UUID
    try:
        user_uuid = uuid.UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user_id format"
        )

    # Get message content from request
    user_message = message_data.get("message")
    if not user_message:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content is required"
        )

    # Verify OpenAI API key exists
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="OpenAI API key not configured"
        )

    # Initialize AI Agent
    agent = AIAgent(api_key=openai_api_key)

    # Process the natural language request using the AI agent
    result = await agent.process_natural_language_request(user_id, user_message)

    # Return the result
    return result