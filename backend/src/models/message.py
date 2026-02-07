from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
import datetime
from enum import Enum


class MessageType(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(SQLModel, table=True):
    """
    Represents a message in a conversation between user and AI assistant.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    content: str
    role: str = Field(index=True)  # 'user', 'assistant', or 'system'
    timestamp: datetime.datetime = Field(default_factory=datetime.datetime.now)
    message_type: MessageType = Field(default=MessageType.USER)

    # Foreign key to conversation
    conversation_id: int = Field(foreign_key="conversation.id")

    # Foreign key to user (when authentication is implemented)
    user_id: Optional[int] = Field(default=None, index=True)

    # Relationship to conversation
    conversation: "Conversation" = Relationship(back_populates="messages")


# Pydantic model for API requests
class MessageCreate(SQLModel):
    content: str
    role: str  # 'user', 'assistant', or 'system'
    conversation_id: int


# Pydantic model for API updates
class MessageUpdate(SQLModel):
    content: Optional[str] = None