"""
MCP tool for listing tasks from the todo list.
"""
from typing import Dict, Any, List
from sqlmodel import Session, select
from ...models.task import Task, TaskStatus
from ...database.database import engine


def list_tasks(status_filter: str = None, priority_filter: str = None) -> Dict[str, Any]:
    """
    Lists tasks from the todo list with optional filters.

    Args:
        status_filter: Optional status filter ('pending', 'in_progress', 'completed', 'archived')
        priority_filter: Optional priority filter ('low', 'medium', 'high')

    Returns:
        Dictionary containing a list of tasks and summary information
    """
    with Session(engine) as session:
        # Build query with filters
        query = select(Task)

        # Apply status filter if provided
        if status_filter:
            try:
                status_enum = TaskStatus(status_filter.lower())
                query = query.where(Task.status == status_enum)
            except ValueError:
                raise ValueError(f"Invalid status filter: {status_filter}. Must be one of: pending, in_progress, completed, archived")

        # Execute query
        tasks = session.exec(query).all()

        # Filter by priority if provided
        if priority_filter:
            import enum
            valid_priorities = ['low', 'medium', 'high']
            if priority_filter.lower() not in valid_priorities:
                raise ValueError(f"Invalid priority filter: {priority_filter}. Must be one of: {', '.join(valid_priorities)}")

            tasks = [task for task in tasks if task.priority.value == priority_filter.lower()]

        # Format tasks for response
        task_list = []
        for task in tasks:
            task_dict = {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "status": task.status.value,
                "priority": task.priority.value,
                "due_date": task.due_date.isoformat() if task.due_date else None,
                "created_at": task.created_at.isoformat(),
                "completed_at": task.completed_at.isoformat() if task.completed_at else None
            }
            task_list.append(task_dict)

        # Create summary statistics
        total_count = len(task_list)
        completed_count = len([t for t in task_list if t['status'] == 'completed'])
        pending_count = len([t for t in task_list if t['status'] == 'pending'])
        in_progress_count = len([t for t in task_list if t['status'] == 'in_progress'])

        return {
            "tasks": task_list,
            "summary": {
                "total": total_count,
                "completed": completed_count,
                "pending": pending_count,
                "in_progress": in_progress_count
            },
            "message": f"You have {total_count} tasks in your list. {pending_count} pending, {in_progress_count} in progress, {completed_count} completed."
        }