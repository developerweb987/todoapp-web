from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
import datetime


class Conversation(SQLModel, table=True):
    """
    Represents a conversation thread between user and AI assistant.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    last_accessed_at: datetime.datetime = Field(default_factory=datetime.datetime.now)

    # Foreign key to user (when authentication is implemented)
    user_id: int = Field(index=True)

    # Relationship to messages in this conversation
    messages: List["Message"] = Relationship(back_populates="conversation")

    # Relationship to tasks in this conversation
    tasks: List["Task"] = Relationship(back_populates="conversation")


# Pydantic model for API requests
class ConversationCreate(SQLModel):
    title: str


# Pydantic model for API updates
class ConversationUpdate(SQLModel):
    title: Optional[str] = None