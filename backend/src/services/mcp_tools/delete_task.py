"""
MCP tool for deleting a task from the todo list.
"""
from typing import Dict, Any
from sqlmodel import Session, select
from ...models.task import Task
from ...database.database import engine


def delete_task(task_id: int) -> Dict[str, Any]:
    """
    Deletes a task from the todo list.

    Args:
        task_id: The ID of the task to delete

    Returns:
        Dictionary confirming the deletion
    """
    with Session(engine) as session:
        # Find the task
        statement = select(Task).where(Task.id == task_id)
        task = session.exec(statement).first()

        if not task:
            raise ValueError(f"Task with ID {task_id} not found.")

        # Store task info for the response before deletion
        task_title = task.title

        # Delete the task
        session.delete(task)
        session.commit()

        return {
            "id": task_id,
            "title": task_title,
            "message": f"Task '{task_title}' has been deleted from your todo list."
        }