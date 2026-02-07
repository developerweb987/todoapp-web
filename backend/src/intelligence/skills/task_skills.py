"""
Task Management Skills - Reusable skills for todo operations.

These skills wrap the existing MCP tools and provide a standardized
interface for subagents to interact with task data.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from sqlmodel import Session, select

from .base import AgentSkill, SkillResult, SkillCategory, SkillParameter
from .registry import skill_registry
from ...models.task import Task, TaskStatus, TaskPriority
from ...database.database import engine


class CreateTaskSkill(AgentSkill):
    """Skill for creating new tasks."""

    name = "create_task"
    description = "Creates a new task in the todo list with optional priority and due date"
    category = SkillCategory.TASK_MANAGEMENT
    version = "1.0.0"
    is_destructive = False

    parameters = [
        SkillParameter("title", "string", "The title of the task", required=True),
        SkillParameter("description", "string", "Optional description", required=False),
        SkillParameter("priority", "string", "Priority level", required=False, default="medium",
                      enum_values=["low", "medium", "high"]),
        SkillParameter("due_date", "string", "Due date in ISO format", required=False),
        SkillParameter("user_id", "integer", "User ID", required=False, default=1),
    ]

    def execute(self, **kwargs) -> SkillResult:
        title = kwargs.get("title")
        description = kwargs.get("description")
        priority = kwargs.get("priority", "medium")
        due_date = kwargs.get("due_date")
        user_id = kwargs.get("user_id", 1)

        try:
            priority_enum = TaskPriority(priority.lower())
        except ValueError:
            return SkillResult(
                success=False,
                error=f"Invalid priority: {priority}",
                message="Priority must be: low, medium, or high"
            )

        parsed_due_date = None
        if due_date:
            try:
                parsed_due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
            except ValueError:
                return SkillResult(
                    success=False,
                    error=f"Invalid due date format: {due_date}",
                    message="Due date must be in ISO format (YYYY-MM-DDTHH:MM:SS)"
                )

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

            return SkillResult(
                success=True,
                data={
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "status": task.status.value,
                    "priority": task.priority.value,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "created_at": task.created_at.isoformat(),
                },
                message=f"Task '{task.title}' has been created successfully."
            )


class ListTasksSkill(AgentSkill):
    """Skill for listing tasks with optional filters."""

    name = "list_tasks"
    description = "Lists all tasks with optional filtering by status and priority"
    category = SkillCategory.TASK_MANAGEMENT
    version = "1.0.0"
    cacheable = True
    cache_ttl_seconds = 60

    parameters = [
        SkillParameter("status_filter", "string", "Filter by status", required=False,
                      enum_values=["pending", "in_progress", "completed", "archived"]),
        SkillParameter("priority_filter", "string", "Filter by priority", required=False,
                      enum_values=["low", "medium", "high"]),
        SkillParameter("user_id", "integer", "User ID", required=False, default=1),
        SkillParameter("limit", "integer", "Maximum number of tasks to return", required=False),
    ]

    def execute(self, **kwargs) -> SkillResult:
        status_filter = kwargs.get("status_filter")
        priority_filter = kwargs.get("priority_filter")
        user_id = kwargs.get("user_id", 1)
        limit = kwargs.get("limit")

        with Session(engine) as session:
            query = select(Task).where(Task.user_id == user_id)

            if status_filter:
                try:
                    status_enum = TaskStatus(status_filter.lower())
                    query = query.where(Task.status == status_enum)
                except ValueError:
                    return SkillResult(
                        success=False,
                        error=f"Invalid status filter: {status_filter}"
                    )

            if priority_filter:
                try:
                    priority_enum = TaskPriority(priority_filter.lower())
                    query = query.where(Task.priority == priority_enum)
                except ValueError:
                    return SkillResult(
                        success=False,
                        error=f"Invalid priority filter: {priority_filter}"
                    )

            if limit:
                query = query.limit(limit)

            tasks = session.exec(query).all()

            task_list = []
            for task in tasks:
                task_list.append({
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "status": task.status.value,
                    "priority": task.priority.value,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "created_at": task.created_at.isoformat(),
                    "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                })

            # Generate summary
            total = len(task_list)
            completed = sum(1 for t in task_list if t["status"] == "completed")
            pending = sum(1 for t in task_list if t["status"] == "pending")
            in_progress = sum(1 for t in task_list if t["status"] == "in_progress")

            return SkillResult(
                success=True,
                data={
                    "tasks": task_list,
                    "summary": {
                        "total": total,
                        "completed": completed,
                        "pending": pending,
                        "in_progress": in_progress,
                    }
                },
                message=f"Found {total} tasks. {pending} pending, {in_progress} in progress, {completed} completed."
            )


class UpdateTaskSkill(AgentSkill):
    """Skill for updating existing tasks."""

    name = "update_task"
    description = "Updates an existing task's properties"
    category = SkillCategory.TASK_MANAGEMENT
    version = "1.0.0"
    is_destructive = False

    parameters = [
        SkillParameter("task_id", "integer", "ID of the task to update", required=True),
        SkillParameter("title", "string", "New title", required=False),
        SkillParameter("description", "string", "New description", required=False),
        SkillParameter("status", "string", "New status", required=False,
                      enum_values=["pending", "in_progress", "completed", "archived"]),
        SkillParameter("priority", "string", "New priority", required=False,
                      enum_values=["low", "medium", "high"]),
        SkillParameter("due_date", "string", "New due date in ISO format", required=False),
    ]

    def execute(self, **kwargs) -> SkillResult:
        task_id = kwargs.get("task_id")

        with Session(engine) as session:
            task = session.get(Task, task_id)
            if not task:
                return SkillResult(
                    success=False,
                    error=f"Task with ID {task_id} not found",
                    message="The specified task does not exist."
                )

            # Apply updates
            if "title" in kwargs and kwargs["title"]:
                task.title = kwargs["title"]
            if "description" in kwargs:
                task.description = kwargs["description"]
            if "status" in kwargs and kwargs["status"]:
                try:
                    task.status = TaskStatus(kwargs["status"].lower())
                    if task.status == TaskStatus.COMPLETED:
                        task.completed_at = datetime.utcnow()
                except ValueError:
                    return SkillResult(success=False, error=f"Invalid status: {kwargs['status']}")
            if "priority" in kwargs and kwargs["priority"]:
                try:
                    task.priority = TaskPriority(kwargs["priority"].lower())
                except ValueError:
                    return SkillResult(success=False, error=f"Invalid priority: {kwargs['priority']}")
            if "due_date" in kwargs and kwargs["due_date"]:
                try:
                    task.due_date = datetime.fromisoformat(kwargs["due_date"].replace('Z', '+00:00'))
                except ValueError:
                    return SkillResult(success=False, error=f"Invalid due date format")

            task.updated_at = datetime.utcnow()
            session.add(task)
            session.commit()
            session.refresh(task)

            return SkillResult(
                success=True,
                data={
                    "id": task.id,
                    "title": task.title,
                    "status": task.status.value,
                    "priority": task.priority.value,
                },
                message=f"Task '{task.title}' has been updated."
            )


class CompleteTaskSkill(AgentSkill):
    """Skill for marking tasks as complete."""

    name = "complete_task"
    description = "Marks a task as completed"
    category = SkillCategory.TASK_MANAGEMENT
    version = "1.0.0"

    parameters = [
        SkillParameter("task_id", "integer", "ID of the task to complete", required=True),
    ]

    def execute(self, **kwargs) -> SkillResult:
        task_id = kwargs.get("task_id")

        with Session(engine) as session:
            task = session.get(Task, task_id)
            if not task:
                return SkillResult(
                    success=False,
                    error=f"Task with ID {task_id} not found"
                )

            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.utcnow()
            task.updated_at = datetime.utcnow()

            session.add(task)
            session.commit()
            session.refresh(task)

            return SkillResult(
                success=True,
                data={"id": task.id, "title": task.title, "status": "completed"},
                message=f"Task '{task.title}' has been marked as completed."
            )


class DeleteTaskSkill(AgentSkill):
    """Skill for deleting tasks."""

    name = "delete_task"
    description = "Permanently deletes a task from the system"
    category = SkillCategory.TASK_MANAGEMENT
    version = "1.0.0"
    is_destructive = True

    parameters = [
        SkillParameter("task_id", "integer", "ID of the task to delete", required=True),
    ]

    def execute(self, **kwargs) -> SkillResult:
        task_id = kwargs.get("task_id")

        with Session(engine) as session:
            task = session.get(Task, task_id)
            if not task:
                return SkillResult(
                    success=False,
                    error=f"Task with ID {task_id} not found"
                )

            task_title = task.title
            session.delete(task)
            session.commit()

            return SkillResult(
                success=True,
                data={"deleted_id": task_id, "title": task_title},
                message=f"Task '{task_title}' has been permanently deleted."
            )


class SearchTasksSkill(AgentSkill):
    """Skill for searching tasks by text."""

    name = "search_tasks"
    description = "Searches tasks by title or description text"
    category = SkillCategory.TASK_MANAGEMENT
    version = "1.0.0"
    cacheable = True

    parameters = [
        SkillParameter("query", "string", "Search query text", required=True),
        SkillParameter("user_id", "integer", "User ID", required=False, default=1),
    ]

    def execute(self, **kwargs) -> SkillResult:
        query = kwargs.get("query", "").lower()
        user_id = kwargs.get("user_id", 1)

        with Session(engine) as session:
            statement = select(Task).where(Task.user_id == user_id)
            tasks = session.exec(statement).all()

            # Filter by search query
            matching_tasks = [
                task for task in tasks
                if query in (task.title or "").lower()
                or query in (task.description or "").lower()
            ]

            results = []
            for task in matching_tasks:
                results.append({
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "status": task.status.value,
                    "priority": task.priority.value,
                })

            return SkillResult(
                success=True,
                data={"results": results, "count": len(results)},
                message=f"Found {len(results)} tasks matching '{query}'."
            )


# Create skill instances and register them
create_task_skill = CreateTaskSkill()
list_tasks_skill = ListTasksSkill()
update_task_skill = UpdateTaskSkill()
complete_task_skill = CompleteTaskSkill()
delete_task_skill = DeleteTaskSkill()
search_tasks_skill = SearchTasksSkill()

# Register all task skills
skill_registry.register(create_task_skill)
skill_registry.register(list_tasks_skill)
skill_registry.register(update_task_skill)
skill_registry.register(complete_task_skill)
skill_registry.register(delete_task_skill)
skill_registry.register(search_tasks_skill)
