"""
Skill Registry - Central management for agent skills.

The registry provides:
- Skill registration and discovery
- Category-based filtering
- Skill invocation by name
- Schema export for external tools
"""

from typing import Dict, List, Optional, Any, Type
from .base import AgentSkill, SkillResult, SkillCategory
import logging

logger = logging.getLogger(__name__)


class SkillRegistry:
    """
    Central registry for managing and discovering agent skills.

    The registry acts as a service locator pattern, allowing:
    - Subagents to discover available skills
    - Dynamic skill loading and unloading
    - Skill composition and chaining

    Usage:
        # Register a skill
        skill_registry.register(MySkill())

        # Invoke a skill by name
        result = skill_registry.invoke("my_skill", param1="value")

        # Get skills by category
        task_skills = skill_registry.get_by_category(SkillCategory.TASK_MANAGEMENT)
    """

    def __init__(self):
        """Initialize the registry."""
        self._skills: Dict[str, AgentSkill] = {}
        self._categories: Dict[SkillCategory, List[str]] = {
            cat: [] for cat in SkillCategory
        }
        self._logger = logging.getLogger("skill_registry")

    def register(self, skill: AgentSkill) -> bool:
        """
        Register a skill in the registry.

        Args:
            skill: The skill instance to register

        Returns:
            True if registration successful, False if skill already exists
        """
        if skill.name in self._skills:
            self._logger.warning(f"Skill '{skill.name}' already registered, skipping")
            return False

        self._skills[skill.name] = skill
        self._categories[skill.category].append(skill.name)
        self._logger.info(f"Registered skill: {skill.name} (category: {skill.category.value})")
        return True

    def unregister(self, skill_name: str) -> bool:
        """
        Remove a skill from the registry.

        Args:
            skill_name: Name of the skill to remove

        Returns:
            True if removed, False if not found
        """
        if skill_name not in self._skills:
            return False

        skill = self._skills[skill_name]
        self._categories[skill.category].remove(skill_name)
        del self._skills[skill_name]
        self._logger.info(f"Unregistered skill: {skill_name}")
        return True

    def get(self, skill_name: str) -> Optional[AgentSkill]:
        """
        Get a skill by name.

        Args:
            skill_name: Name of the skill

        Returns:
            The skill instance or None if not found
        """
        return self._skills.get(skill_name)

    def invoke(self, skill_name: str, **kwargs) -> SkillResult:
        """
        Invoke a skill by name.

        Args:
            skill_name: Name of the skill to invoke
            **kwargs: Parameters to pass to the skill

        Returns:
            SkillResult from the skill execution
        """
        skill = self.get(skill_name)
        if not skill:
            return SkillResult(
                success=False,
                error=f"Skill not found: {skill_name}",
                message=f"The skill '{skill_name}' is not registered"
            )

        return skill.invoke(**kwargs)

    def get_by_category(self, category: SkillCategory) -> List[AgentSkill]:
        """
        Get all skills in a category.

        Args:
            category: The category to filter by

        Returns:
            List of skills in the category
        """
        skill_names = self._categories.get(category, [])
        return [self._skills[name] for name in skill_names]

    def list_all(self) -> List[AgentSkill]:
        """Get all registered skills."""
        return list(self._skills.values())

    def list_names(self) -> List[str]:
        """Get names of all registered skills."""
        return list(self._skills.keys())

    def get_schemas(self) -> List[Dict[str, Any]]:
        """
        Get JSON schemas for all registered skills.

        Useful for exposing skill definitions to external systems.
        """
        return [skill.get_schema() for skill in self._skills.values()]

    def get_schema(self, skill_name: str) -> Optional[Dict[str, Any]]:
        """Get JSON schema for a specific skill."""
        skill = self.get(skill_name)
        return skill.get_schema() if skill else None

    def search(self, query: str) -> List[AgentSkill]:
        """
        Search skills by name or description.

        Args:
            query: Search query string

        Returns:
            List of matching skills
        """
        query = query.lower()
        return [
            skill for skill in self._skills.values()
            if query in skill.name.lower() or query in skill.description.lower()
        ]

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the registry state."""
        return {
            "total_skills": len(self._skills),
            "categories": {
                cat.value: len(names) for cat, names in self._categories.items()
            },
            "skills": self.list_names(),
        }

    def __len__(self) -> int:
        return len(self._skills)

    def __contains__(self, skill_name: str) -> bool:
        return skill_name in self._skills


# Global singleton instance
skill_registry = SkillRegistry()
