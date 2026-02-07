"""
Task Management Agent - Specialized agent for CRUD operations on tasks.

This subagent handles:
- Creating, reading, updating, deleting tasks
- Task search and filtering
- Natural language task commands
"""

import re
from typing import Dict, Any, List, Optional
from datetime import datetime

from .base import BaseSubagent, SubagentResponse, AgentCapability
from ..skills.registry import SkillRegistry


class TaskManagementAgent(BaseSubagent):
    """
    Specialized agent for task management operations.

    This agent:
    - Interprets natural language task commands
    - Executes appropriate task skills
    - Provides helpful feedback and suggestions
    """

    name = "task_management_agent"
    description = "Manages todo tasks including create, read, update, and delete operations"
    version = "1.0.0"
    capabilities = [
        AgentCapability.TASK_CRUD,
        AgentCapability.NATURAL_LANGUAGE,
    ]

    required_skills = [
        "create_task",
        "list_tasks",
        "update_task",
        "complete_task",
        "delete_task",
    ]
    optional_skills = ["search_tasks"]

    # Intent patterns for task operations
    INTENT_PATTERNS = {
        "create": [
            r"(?:add|create|new|make)\s+(?:a\s+)?(?:task|todo|item)",
            r"remind me to",
            r"i need to",
            r"don't forget to",
        ],
        "list": [
            r"(?:show|list|get|display|what are)\s+(?:my\s+)?(?:all\s+)?tasks?",
            r"what do i have to do",
            r"what's on my (?:list|todo)",
        ],
        "complete": [
            r"(?:complete|finish|done|mark.*done|check off)\s+(?:task)?",
            r"i (?:finished|completed|did)",
        ],
        "delete": [
            r"(?:delete|remove|cancel)\s+(?:task)?",
            r"don't need.*anymore",
        ],
        "update": [
            r"(?:update|change|modify|edit)\s+(?:task)?",
            r"set.*(?:priority|status|due)",
        ],
        "search": [
            r"(?:find|search|look for)\s+(?:task)?",
            r"do i have.*task",
        ],
    }

    def __init__(self, skill_registry: SkillRegistry):
        super().__init__(skill_registry)
        self._compile_patterns()

    def _compile_patterns(self):
        """Pre-compile regex patterns for efficiency."""
        self._compiled_patterns = {}
        for intent, patterns in self.INTENT_PATTERNS.items():
            self._compiled_patterns[intent] = [
                re.compile(p, re.IGNORECASE) for p in patterns
            ]

    def can_handle(self, intent: str) -> tuple[bool, float]:
        """
        Determine if this agent can handle the given intent.

        Returns (can_handle, confidence_score).
        """
        intent_lower = intent.lower()

        # Check against all patterns
        for action, patterns in self._compiled_patterns.items():
            for pattern in patterns:
                if pattern.search(intent_lower):
                    # Higher confidence for exact matches
                    confidence = 0.9 if pattern.match(intent_lower) else 0.75
                    return True, confidence

        # Check for task-related keywords
        task_keywords = ["task", "todo", "item", "remind", "deadline", "priority"]
        if any(kw in intent_lower for kw in task_keywords):
            return True, 0.6

        return False, 0.0

    def process(self, intent: str, context: Dict[str, Any] = None) -> SubagentResponse:
        """
        Process a task management intent.

        Args:
            intent: The user's request
            context: Additional context (user_id, etc.)

        Returns:
            SubagentResponse with the result
        """
        start_time = datetime.now()
        context = context or {}
        user_id = context.get("user_id", 1)

        # Determine the action type
        action = self._detect_action(intent)

        try:
            if action == "create":
                response = self._handle_create(intent, user_id)
            elif action == "list":
                response = self._handle_list(intent, user_id)
            elif action == "complete":
                response = self._handle_complete(intent, user_id)
            elif action == "delete":
                response = self._handle_delete(intent, user_id)
            elif action == "update":
                response = self._handle_update(intent, user_id)
            elif action == "search":
                response = self._handle_search(intent, user_id)
            else:
                response = SubagentResponse(
                    success=False,
                    agent_name=self.name,
                    action_taken="unknown",
                    message="I'm not sure what you'd like me to do. Try: add, list, complete, delete, or update tasks."
                )

            # Calculate execution time
            response.execution_time_ms = (datetime.now() - start_time).total_seconds() * 1000
            return response

        except Exception as e:
            self._logger.error(f"Error processing intent: {str(e)}")
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken=action or "error",
                message=f"An error occurred: {str(e)}",
                execution_time_ms=(datetime.now() - start_time).total_seconds() * 1000
            )

    def _detect_action(self, intent: str) -> Optional[str]:
        """Detect the intended action from the user's message."""
        intent_lower = intent.lower()

        for action, patterns in self._compiled_patterns.items():
            for pattern in patterns:
                if pattern.search(intent_lower):
                    return action

        return None

    def _handle_create(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle task creation."""
        # Extract task details from intent
        title = self._extract_task_title(intent)
        priority = self._extract_priority(intent)
        due_date = self._extract_due_date(intent)

        if not title:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="create",
                message="What would you like to add to your task list?",
                suggestions=["Please provide a task title."]
            )

        # Use the create_task skill
        result = self.use_skill(
            "create_task",
            title=title,
            priority=priority,
            due_date=due_date,
            user_id=user_id
        )

        if result.success:
            suggestions = []
            if not due_date:
                suggestions.append("Consider setting a due date for better planning.")
            if priority == "medium":
                suggestions.append("You can set priority (low/medium/high) for better organization.")

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="create",
                data=result.data,
                message=result.message,
                skills_used=["create_task"],
                suggestions=suggestions
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="create",
                message=result.error or "Failed to create task.",
                skills_used=["create_task"]
            )

    def _handle_list(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle task listing."""
        # Check for filters in the intent
        status_filter = None
        priority_filter = None

        intent_lower = intent.lower()
        if "completed" in intent_lower or "done" in intent_lower:
            status_filter = "completed"
        elif "pending" in intent_lower:
            status_filter = "pending"
        elif "in progress" in intent_lower:
            status_filter = "in_progress"

        if "high priority" in intent_lower:
            priority_filter = "high"
        elif "low priority" in intent_lower:
            priority_filter = "low"

        result = self.use_skill(
            "list_tasks",
            user_id=user_id,
            status_filter=status_filter,
            priority_filter=priority_filter
        )

        if result.success:
            data = result.data
            tasks = data.get("tasks", [])

            suggestions = []
            if len(tasks) == 0:
                suggestions.append("Your task list is empty. Try adding some tasks!")
            elif len(tasks) > 10:
                suggestions.append("You have many tasks. Consider prioritizing the most important ones.")

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="list",
                data=data,
                message=result.message,
                skills_used=["list_tasks"],
                suggestions=suggestions
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="list",
                message=result.error or "Failed to list tasks.",
                skills_used=["list_tasks"]
            )

    def _handle_complete(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle task completion."""
        task_id = self._extract_task_id(intent)

        if not task_id:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="complete",
                message="Which task would you like to complete? Please provide the task ID.",
                suggestions=["Use 'list tasks' to see your tasks and their IDs."]
            )

        result = self.use_skill("complete_task", task_id=task_id)

        if result.success:
            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="complete",
                data=result.data,
                message=result.message,
                skills_used=["complete_task"],
                suggestions=["Great job completing a task! 🎉"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="complete",
                message=result.error or "Failed to complete task.",
                skills_used=["complete_task"]
            )

    def _handle_delete(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle task deletion."""
        task_id = self._extract_task_id(intent)

        if not task_id:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="delete",
                message="Which task would you like to delete? Please provide the task ID.",
                suggestions=["Use 'list tasks' to see your tasks and their IDs."]
            )

        result = self.use_skill("delete_task", task_id=task_id)

        if result.success:
            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="delete",
                data=result.data,
                message=result.message,
                skills_used=["delete_task"],
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="delete",
                message=result.error or "Failed to delete task.",
                skills_used=["delete_task"]
            )

    def _handle_update(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle task updates."""
        task_id = self._extract_task_id(intent)
        priority = self._extract_priority(intent)
        status = self._extract_status(intent)

        if not task_id:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="update",
                message="Which task would you like to update? Please provide the task ID.",
                suggestions=["Use 'list tasks' to see your tasks and their IDs."]
            )

        # Build update params
        update_params = {"task_id": task_id}
        if priority:
            update_params["priority"] = priority
        if status:
            update_params["status"] = status

        result = self.use_skill("update_task", **update_params)

        if result.success:
            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="update",
                data=result.data,
                message=result.message,
                skills_used=["update_task"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="update",
                message=result.error or "Failed to update task.",
                skills_used=["update_task"]
            )

    def _handle_search(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle task search."""
        # Extract search query
        query = self._extract_search_query(intent)

        if not query:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="search",
                message="What would you like to search for?",
            )

        result = self.use_skill("search_tasks", query=query, user_id=user_id)

        if result.success:
            count = result.data.get("count", 0)
            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="search",
                data=result.data,
                message=result.message,
                skills_used=["search_tasks"],
                suggestions=[] if count > 0 else ["Try a different search term or add new tasks."]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="search",
                message=result.error or "Search failed.",
                skills_used=["search_tasks"]
            )

    # Helper methods for extracting information from intents

    def _extract_task_title(self, intent: str) -> Optional[str]:
        """Extract task title from intent."""
        # Remove common prefixes
        prefixes = [
            r"^(?:add|create|new|make)\s+(?:a\s+)?(?:task|todo|item)\s*:?\s*",
            r"^remind me to\s+",
            r"^i need to\s+",
            r"^don't forget to\s+",
        ]

        result = intent
        for prefix in prefixes:
            result = re.sub(prefix, "", result, flags=re.IGNORECASE)

        # Clean up
        result = result.strip()
        if result and len(result) > 2:
            return result
        return None

    def _extract_task_id(self, intent: str) -> Optional[int]:
        """Extract task ID from intent."""
        # Look for patterns like "task 5", "task #5", "id 5", "#5"
        patterns = [
            r"task\s*#?\s*(\d+)",
            r"id\s*#?\s*(\d+)",
            r"#(\d+)",
            r"(?:^|\s)(\d+)(?:\s|$)",
        ]

        for pattern in patterns:
            match = re.search(pattern, intent, re.IGNORECASE)
            if match:
                return int(match.group(1))

        return None

    def _extract_priority(self, intent: str) -> str:
        """Extract priority from intent."""
        intent_lower = intent.lower()

        if "high" in intent_lower and "priority" in intent_lower:
            return "high"
        elif "low" in intent_lower and "priority" in intent_lower:
            return "low"
        elif "urgent" in intent_lower or "important" in intent_lower:
            return "high"

        return "medium"

    def _extract_status(self, intent: str) -> Optional[str]:
        """Extract status from intent."""
        intent_lower = intent.lower()

        if "pending" in intent_lower:
            return "pending"
        elif "in progress" in intent_lower or "start" in intent_lower:
            return "in_progress"
        elif "complete" in intent_lower or "done" in intent_lower:
            return "completed"

        return None

    def _extract_due_date(self, intent: str) -> Optional[str]:
        """Extract due date from intent."""
        # Simple patterns - could be enhanced with NLP
        intent_lower = intent.lower()

        if "today" in intent_lower:
            return datetime.now().isoformat()
        elif "tomorrow" in intent_lower:
            from datetime import timedelta
            return (datetime.now() + timedelta(days=1)).isoformat()

        # Match explicit dates like "due 2024-01-15"
        date_match = re.search(r"(\d{4}-\d{2}-\d{2})", intent)
        if date_match:
            return date_match.group(1)

        return None

    def _extract_search_query(self, intent: str) -> Optional[str]:
        """Extract search query from intent."""
        patterns = [
            r"(?:find|search|look for)\s+(?:task[s]?\s+)?(?:called\s+|named\s+)?(.+)",
            r"do i have\s+(?:a\s+)?(?:task\s+)?(?:called\s+|named\s+|about\s+)?(.+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, intent, re.IGNORECASE)
            if match:
                return match.group(1).strip()

        return None
