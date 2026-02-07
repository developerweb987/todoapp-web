"""
Agent Skills Module - Reusable intelligence functions.

Skills are atomic, reusable functions that can be invoked by any subagent.
Each skill has:
- A unique name
- Input/output schema
- Execution logic
- Metadata for discovery
"""

from .base import AgentSkill, SkillResult
from .registry import skill_registry
from .task_skills import (
    create_task_skill,
    list_tasks_skill,
    update_task_skill,
    complete_task_skill,
    delete_task_skill,
    search_tasks_skill,
)
from .analysis_skills import (
    analyze_productivity_skill,
    get_task_statistics_skill,
    identify_overdue_tasks_skill,
    calculate_completion_rate_skill,
)
from .scheduling_skills import (
    suggest_task_order_skill,
    estimate_task_duration_skill,
    find_available_slots_skill,
    optimize_schedule_skill,
)

__all__ = [
    # Base classes
    "AgentSkill",
    "SkillResult",
    "skill_registry",
    # Task skills
    "create_task_skill",
    "list_tasks_skill",
    "update_task_skill",
    "complete_task_skill",
    "delete_task_skill",
    "search_tasks_skill",
    # Analysis skills
    "analyze_productivity_skill",
    "get_task_statistics_skill",
    "identify_overdue_tasks_skill",
    "calculate_completion_rate_skill",
    # Scheduling skills
    "suggest_task_order_skill",
    "estimate_task_duration_skill",
    "find_available_slots_skill",
    "optimize_schedule_skill",
]
