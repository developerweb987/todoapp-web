"""
MCP tool for updating a task in the todo list.
"""
from typing import Dict, Any
from sqlmodel import Session, select
from ...models.task import Task, TaskStatus, TaskPriority
from ...database.database import engine
from datetime import datetime


def update_task(task_id: int, title: str = None, description: str = None, status: str = None,
                priority: str = None, due_date: str = None) -> Dict[str, Any]:
    """
    Updates a task in the todo list.

    Args:
        task_id: The ID of the task to update
        title: New title for the task
        description: New description for the task
        status: New status for the task ('pending', 'in_progress', 'completed', 'archived')
        priority: New priority for the task ('low', 'medium', 'high')
        due_date: New due date in ISO format (YYYY-MM-DDTHH:MM:SS)

    Returns:
        Dictionary containing the updated task information
    """
    with Session(engine) as session:
        # Find the task
        statement = select(Task).where(Task.id == task_id)
        task = session.exec(statement).first()

        if not task:
            raise ValueError(f"Task with ID {task_id} not found.")

        # Update fields if provided
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if status is not None:
            try:
                task.status = TaskStatus(status.lower())
                # If changing status to completed, set completed_at
                if status.lower() == 'completed' and task.completed_at is None:
                    task.completed_at = datetime.now()
                # If changing status from completed, clear completed_at
                elif task.status != TaskStatus.COMPLETED:
                    task.completed_at = None
            except ValueError:
                raise ValueError(f"Invalid status: {status}. Must be one of: pending, in_progress, completed, archived")
        if priority is not None:
            try:
                task.priority = TaskPriority(priority.lower())
            except ValueError:
                raise ValueError(f"Invalid priority: {priority}. Must be one of: low, medium, high")
        if due_date is not None:
            try:
                from datetime import datetime as dt
                parsed_due_date = dt.fromisoformat(due_date.replace('Z', '+00:00'))
                task.due_date = parsed_due_date
            except ValueError:
                raise ValueError(f"Invalid due date format: {due_date}. Expected ISO format.")

        # Update the timestamp
        task.updated_at = datetime.now()

        # Save the updated task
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
            "updated_at": task.updated_at.isoformat(),
            "message": f"Task '{task.title}' has been updated."
        }