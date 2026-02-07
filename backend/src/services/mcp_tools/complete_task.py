"""
MCP tool for marking a task as completed.
"""
from typing import Dict, Any
from sqlmodel import Session, select
from ...models.task import Task, TaskStatus
from ...database.database import engine
from datetime import datetime


def complete_task(task_id: int) -> Dict[str, Any]:
    """
    Marks a task as completed.

    Args:
        task_id: The ID of the task to mark as completed

    Returns:
        Dictionary containing the updated task information
    """
    with Session(engine) as session:
        # Find the task
        statement = select(Task).where(Task.id == task_id)
        task = session.exec(statement).first()

        if not task:
            raise ValueError(f"Task with ID {task_id} not found.")

        # Update task status to completed
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.now()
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
            "completed_at": task.completed_at.isoformat(),
            "message": f"Task '{task.title}' has been marked as completed."
        }