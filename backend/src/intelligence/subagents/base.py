"""
Base Subagent - Abstract base class for all specialized subagents.

Subagents are domain-specific AI agents that:
- Focus on a particular problem domain
- Use skills from the skill registry
- Can delegate to other subagents
- Provide structured responses
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, TYPE_CHECKING
from enum import Enum
from datetime import datetime
import logging

if TYPE_CHECKING:
    from ..skills.registry import SkillRegistry

logger = logging.getLogger(__name__)


class AgentCapability(Enum):
    """Capabilities that subagents can have."""
    TASK_CRUD = "task_crud"
    ANALYSIS = "analysis"
    SCHEDULING = "scheduling"
    NATURAL_LANGUAGE = "natural_language"
    RECOMMENDATIONS = "recommendations"
    PLANNING = "planning"


@dataclass
class SubagentResponse:
    """
    Standardized response from a subagent.

    This structure ensures consistent handling across different subagents.
    """
    success: bool
    agent_name: str
    action_taken: str
    data: Any = None
    message: str = ""
    confidence: float = 1.0  # 0.0 to 1.0
    suggestions: List[str] = field(default_factory=list)
    skills_used: List[str] = field(default_factory=list)
    execution_time_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert response to dictionary."""
        return {
            "success": self.success,
            "agent_name": self.agent_name,
            "action_taken": self.action_taken,
            "data": self.data,
            "message": self.message,
            "confidence": self.confidence,
            "suggestions": self.suggestions,
            "skills_used": self.skills_used,
            "execution_time_ms": self.execution_time_ms,
            "metadata": self.metadata,
        }


class BaseSubagent(ABC):
    """
    Abstract base class for specialized subagents.

    Subagents encapsulate domain-specific logic and can:
    - Process natural language intents
    - Use registered skills
    - Provide domain-specific recommendations
    - Delegate to other subagents when appropriate

    Example:
        class MyAgent(BaseSubagent):
            name = "my_agent"
            description = "Handles specific domain"
            capabilities = [AgentCapability.ANALYSIS]

            def process(self, intent, context):
                # Implementation
                pass
    """

    # Agent metadata - override in subclasses
    name: str = "base_agent"
    description: str = "Base agent description"
    version: str = "1.0.0"
    capabilities: List[AgentCapability] = []

    # Skills this agent uses
    required_skills: List[str] = []
    optional_skills: List[str] = []

    def __init__(self, skill_registry: "SkillRegistry"):
        """
        Initialize the subagent with access to the skill registry.

        Args:
            skill_registry: The central skill registry for accessing skills
        """
        self._skill_registry = skill_registry
        self._logger = logging.getLogger(f"subagent.{self.name}")
        self._execution_count = 0
        self._validate_skills()

    def _validate_skills(self):
        """Validate that required skills are available."""
        missing_skills = []
        for skill_name in self.required_skills:
            if skill_name not in self._skill_registry:
                missing_skills.append(skill_name)

        if missing_skills:
            self._logger.warning(
                f"Agent {self.name} missing required skills: {missing_skills}"
            )

    def use_skill(self, skill_name: str, **kwargs) -> Any:
        """
        Use a skill from the registry.

        Args:
            skill_name: Name of the skill to invoke
            **kwargs: Parameters for the skill

        Returns:
            SkillResult from the skill execution
        """
        return self._skill_registry.invoke(skill_name, **kwargs)

    @abstractmethod
    def process(self, intent: str, context: Dict[str, Any] = None) -> SubagentResponse:
        """
        Process an intent and return a response.

        Args:
            intent: The user's intent or request
            context: Additional context (user_id, conversation history, etc.)

        Returns:
            SubagentResponse with the result
        """
        pass

    @abstractmethod
    def can_handle(self, intent: str) -> tuple[bool, float]:
        """
        Determine if this agent can handle a given intent.

        Args:
            intent: The user's intent or request

        Returns:
            Tuple of (can_handle, confidence_score)
        """
        pass

    def get_capabilities(self) -> List[str]:
        """Get list of capability names."""
        return [cap.value for cap in self.capabilities]

    def get_schema(self) -> Dict[str, Any]:
        """Get the agent's schema for discovery."""
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "capabilities": self.get_capabilities(),
            "required_skills": self.required_skills,
            "optional_skills": self.optional_skills,
        }

    def __repr__(self) -> str:
        return f"<Subagent: {self.name} v{self.version}>"


class CompositeSubagent(BaseSubagent):
    """
    A subagent that composes multiple other subagents.

    This enables complex multi-agent workflows where different
    specialized agents work together.
    """

    def __init__(self, skill_registry: "SkillRegistry", subagents: List[BaseSubagent] = None):
        """
        Initialize with a list of subagents to compose.

        Args:
            skill_registry: The skill registry
            subagents: List of subagents this agent can delegate to
        """
        super().__init__(skill_registry)
        self._subagents = subagents or []

    def add_subagent(self, agent: BaseSubagent):
        """Add a subagent to the composition."""
        self._subagents.append(agent)

    def remove_subagent(self, agent_name: str) -> bool:
        """Remove a subagent by name."""
        for i, agent in enumerate(self._subagents):
            if agent.name == agent_name:
                self._subagents.pop(i)
                return True
        return False

    def find_best_agent(self, intent: str) -> Optional[BaseSubagent]:
        """
        Find the best subagent to handle an intent.

        Returns the subagent with highest confidence for handling the intent.
        """
        best_agent = None
        best_confidence = 0.0

        for agent in self._subagents:
            can_handle, confidence = agent.can_handle(intent)
            if can_handle and confidence > best_confidence:
                best_agent = agent
                best_confidence = confidence

        return best_agent

    def delegate(self, intent: str, context: Dict[str, Any] = None) -> Optional[SubagentResponse]:
        """
        Delegate an intent to the most appropriate subagent.

        Args:
            intent: The intent to handle
            context: Additional context

        Returns:
            Response from the delegated subagent, or None if no suitable agent found
        """
        agent = self.find_best_agent(intent)
        if agent:
            self._logger.info(f"Delegating '{intent}' to {agent.name}")
            return agent.process(intent, context)
        return None
