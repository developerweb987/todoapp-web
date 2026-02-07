from sqlmodel import SQLModel, Field, Relationship
from typing import TYPE_CHECKING, Optional
import datetime
from enum import Enum

if TYPE_CHECKING:
    from .conversation import Conversation


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Task(SQLModel, table=True):
    """
    Represents a todo task in the system.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    description: Optional[str] = Field(default=None)
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    due_date: Optional[datetime.datetime] = Field(default=None)
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    completed_at: Optional[datetime.datetime] = Field(default=None)

    # Foreign key to user (when authentication is implemented)
    user_id: int = Field(index=True)

    # Relationship to conversation (many tasks can belong to one conversation)
    conversation_id: Optional[int] = Field(default=None, foreign_key="conversation.id")

    # Relationship to conversation object
    conversation: Optional["Conversation"] = Relationship(back_populates="tasks")


# Pydantic model for API requests (without id and timestamps for creation)
class TaskCreate(SQLModel):
    title: str
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: Optional[datetime.datetime] = None
    conversation_id: Optional[int] = None


# Pydantic model for API updates
class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[str] = None
    due_date: Optional[datetime.datetime] = None
    completed_at: Optional[datetime.datetime] = None
    conversation_id: Optional[int] = None