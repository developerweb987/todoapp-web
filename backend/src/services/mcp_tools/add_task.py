"""
MCP tool for adding a new task to the todo list.
"""
from typing import Dict, Any
from sqlmodel import Session
from ...models.task import Task, TaskStatus, TaskPriority
from ...database.database import engine
from datetime import datetime
from ..error_handler import error_handler


def add_task(title: str, description: str = None, priority: str = "medium", due_date: str = None, user_id: int = 1) -> Dict[str, Any]:
    """
    Adds a new task to the todo list.

    Args:
        title: The title of the task
        description: Optional description of the task
        priority: Priority level ('low', 'medium', 'high'), defaults to 'medium'
        due_date: Optional due date in ISO format (YYYY-MM-DDTHH:MM:SS)
        user_id: ID of the user creating the task

    Returns:
        Dictionary containing the created task information
    """
    # Validate inputs
    is_valid, error_msg = error_handler.validate_input(
        {"title": title},
        required_fields=["title"]
    )

    if not is_valid:
        raise ValueError(error_msg)

    # Validate priority
    try:
        priority_enum = TaskPriority(priority.lower())
    except ValueError:
        raise ValueError(f"Invalid priority: {priority}. Must be one of: low, medium, high")

    # Parse due date if provided
    parsed_due_date = None
    if due_date:
        try:
            parsed_due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
        except ValueError:
            raise ValueError(f"Invalid due date format: {due_date}. Expected ISO format.")

    # Create and save the task
    def _execute_add_task():
        with Session(engine) as session:
            task = Task(
                title=title,
                description=description,
                status=TaskStatus.PENDING,
                priority=priority_enum,
                due_date=parsed_due_date,
                user_id=user_id
            )
            session.add(task)
            session.commit()
            session.refresh(task)

            return {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "status": task.status.value,
                "priority": task.priority.value,
                "due_date": task.due_date.isoformat() if task.due_date else None,
                "created_at": task.created_at.isoformat(),
                "message": f"Task '{task.title}' has been added to your todo list."
            }

    # Execute with potential retry mechanism
    return error_handler.safe_execute_with_retry(
        _execute_add_task,
        max_retries=3,
        user_id=user_id,
        context="add_task"
    )