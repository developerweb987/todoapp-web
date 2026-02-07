"""
Base classes for Agent Skills.

Skills are the fundamental building blocks of reusable intelligence.
They encapsulate atomic operations that can be composed by subagents.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Callable
from enum import Enum
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class SkillCategory(Enum):
    """Categories for organizing skills."""
    TASK_MANAGEMENT = "task_management"
    ANALYSIS = "analysis"
    SCHEDULING = "scheduling"
    COMMUNICATION = "communication"
    UTILITY = "utility"


@dataclass
class SkillResult:
    """
    Standardized result from skill execution.

    All skills return this structure for consistent handling.
    """
    success: bool
    data: Any = None
    message: str = ""
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    execution_time_ms: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "data": self.data,
            "message": self.message,
            "error": self.error,
            "metadata": self.metadata,
            "execution_time_ms": self.execution_time_ms,
        }


@dataclass
class SkillParameter:
    """Definition of a skill parameter."""
    name: str
    type: str  # e.g., "string", "integer", "boolean", "object"
    description: str
    required: bool = True
    default: Any = None
    enum_values: Optional[List[str]] = None


class AgentSkill(ABC):
    """
    Base class for all Agent Skills.

    A skill represents a reusable piece of intelligence that can be:
    - Invoked by any subagent
    - Composed with other skills
    - Discovered through the skill registry

    Example:
        class MySkill(AgentSkill):
            name = "my_skill"
            description = "Does something useful"
            category = SkillCategory.UTILITY

            def execute(self, **kwargs) -> SkillResult:
                # Implementation
                return SkillResult(success=True, data=result)
    """

    # Skill metadata - override in subclasses
    name: str = "base_skill"
    description: str = "Base skill description"
    category: SkillCategory = SkillCategory.UTILITY
    version: str = "1.0.0"

    # Parameter definitions
    parameters: List[SkillParameter] = []

    # Execution settings
    requires_auth: bool = False
    is_destructive: bool = False
    cacheable: bool = False
    cache_ttl_seconds: int = 300

    def __init__(self):
        """Initialize the skill."""
        self._execution_count = 0
        self._last_execution: Optional[datetime] = None
        self._logger = logging.getLogger(f"skill.{self.name}")

    @abstractmethod
    def execute(self, **kwargs) -> SkillResult:
        """
        Execute the skill with given parameters.

        Args:
            **kwargs: Skill-specific parameters

        Returns:
            SkillResult with execution outcome
        """
        pass

    def validate_params(self, **kwargs) -> tuple[bool, Optional[str]]:
        """
        Validate input parameters against skill definition.

        Returns:
            Tuple of (is_valid, error_message)
        """
        for param in self.parameters:
            if param.required and param.name not in kwargs:
                return False, f"Missing required parameter: {param.name}"

            if param.name in kwargs and param.enum_values:
                if kwargs[param.name] not in param.enum_values:
                    return False, f"Invalid value for {param.name}. Must be one of: {param.enum_values}"

        return True, None

    def invoke(self, **kwargs) -> SkillResult:
        """
        Public method to invoke the skill with validation and logging.

        This wraps execute() with:
        - Parameter validation
        - Execution timing
        - Error handling
        - Logging
        """
        start_time = datetime.now()

        # Validate parameters
        is_valid, error_msg = self.validate_params(**kwargs)
        if not is_valid:
            return SkillResult(
                success=False,
                error=error_msg,
                message=f"Parameter validation failed: {error_msg}"
            )

        try:
            self._logger.info(f"Executing skill: {self.name} with params: {kwargs}")
            result = self.execute(**kwargs)

            # Update execution metrics
            self._execution_count += 1
            self._last_execution = datetime.now()

            # Calculate execution time
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            result.execution_time_ms = execution_time

            self._logger.info(f"Skill {self.name} completed in {execution_time:.2f}ms")
            return result

        except Exception as e:
            self._logger.error(f"Skill {self.name} failed: {str(e)}")
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            return SkillResult(
                success=False,
                error=str(e),
                message=f"Skill execution failed: {str(e)}",
                execution_time_ms=execution_time
            )

    def get_schema(self) -> Dict[str, Any]:
        """Get the skill's JSON schema for discovery."""
        return {
            "name": self.name,
            "description": self.description,
            "category": self.category.value,
            "version": self.version,
            "parameters": [
                {
                    "name": p.name,
                    "type": p.type,
                    "description": p.description,
                    "required": p.required,
                    "default": p.default,
                    "enum": p.enum_values,
                }
                for p in self.parameters
            ],
            "requires_auth": self.requires_auth,
            "is_destructive": self.is_destructive,
            "cacheable": self.cacheable,
        }

    def __repr__(self) -> str:
        return f"<AgentSkill: {self.name} v{self.version}>"


class FunctionalSkill(AgentSkill):
    """
    A skill wrapper for simple functions.

    This allows wrapping existing functions as skills without
    creating a full class.

    Example:
        def my_function(x: int, y: int) -> int:
            return x + y

        skill = FunctionalSkill(
            name="add_numbers",
            description="Adds two numbers",
            func=my_function,
            parameters=[
                SkillParameter("x", "integer", "First number"),
                SkillParameter("y", "integer", "Second number"),
            ]
        )
    """

    def __init__(
        self,
        name: str,
        description: str,
        func: Callable,
        parameters: List[SkillParameter] = None,
        category: SkillCategory = SkillCategory.UTILITY,
        **kwargs
    ):
        self.name = name
        self.description = description
        self.category = category
        self.parameters = parameters or []
        self._func = func

        # Apply any additional attributes
        for key, value in kwargs.items():
            setattr(self, key, value)

        super().__init__()

    def execute(self, **kwargs) -> SkillResult:
        """Execute the wrapped function."""
        try:
            result = self._func(**kwargs)
            return SkillResult(
                success=True,
                data=result,
                message=f"Successfully executed {self.name}"
            )
        except Exception as e:
            return SkillResult(
                success=False,
                error=str(e),
                message=f"Failed to execute {self.name}: {str(e)}"
            )
