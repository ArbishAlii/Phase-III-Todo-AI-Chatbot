"""Chat models for Conversation and Message entities."""
from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional
import uuid


class Conversation(SQLModel, table=True):
    """
    Conversation entity representing a user's chat session.

    Each conversation belongs to exactly one user. All conversation operations must
    enforce user ownership to prevent cross-user data access.
    """
    __tablename__ = "conversations"

    # Primary key
    id: Optional[uuid.UUID] = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        nullable=False,
        description="Unique conversation identifier (UUID)"
    )

    # Foreign key to User
    user_id: uuid.UUID = Field(
        foreign_key="users.id",
        nullable=False,
        index=True,
        description="Owner user ID (foreign key to users.id)"
    )

    # Conversation metadata
    title: Optional[str] = Field(
        default=None,
        max_length=200,
        description="Conversation title (optional, derived from first message or user input)"
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when conversation was created"
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when conversation was last updated"
    )


class Message(SQLModel, table=True):
    """
    Message entity representing a single turn in a conversation.

    Each message belongs to exactly one conversation and one user.
    All message operations must enforce user ownership to prevent cross-user data access.
    """
    __tablename__ = "messages"

    # Primary key
    id: Optional[uuid.UUID] = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        nullable=False,
        description="Unique message identifier (UUID)"
    )

    # Foreign key to Conversation
    conversation_id: uuid.UUID = Field(
        foreign_key="conversations.id",
        nullable=False,
        index=True,
        description="Associated conversation ID (foreign key to conversations.id)"
    )

    # Foreign key to User (for ownership checks)
    user_id: uuid.UUID = Field(
        foreign_key="users.id",
        nullable=False,
        index=True,
        description="Owner user ID (foreign key to users.id) for access control"
    )

    # Message content
    role: str = Field(
        nullable=False,
        regex="^(user|assistant|system)$",
        description="Role of the message sender (user, assistant, or system)"
    )

    content: str = Field(
        nullable=False,
        max_length=50000,  # Allow for longer messages
        description="Message content (required, max 50,000 characters)"
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when message was created"
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Timestamp when message was last updated"
    )