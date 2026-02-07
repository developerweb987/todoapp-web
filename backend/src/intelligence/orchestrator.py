"""
Agent Orchestrator - Routes requests to appropriate subagents.

The orchestrator:
- Receives user intents
- Selects the best subagent to handle each request
- Coordinates multi-agent workflows
- Provides a unified interface for the system
"""

import logging
from typing import Dict, Any, List, Optional, Type
from datetime import datetime

from .skills.registry import skill_registry, SkillRegistry
from .subagents.base import BaseSubagent, SubagentResponse
from .subagents.task_management_agent import TaskManagementAgent
from .subagents.productivity_analysis_agent import ProductivityAnalysisAgent
from .subagents.smart_scheduling_agent import SmartSchedulingAgent

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Central orchestrator for routing requests to specialized subagents.

    The orchestrator:
    - Maintains a registry of available subagents
    - Routes intents to the most appropriate agent
    - Handles fallback when no agent can handle a request
    - Provides unified response formatting

    Usage:
        orchestrator = AgentOrchestrator()
        response = orchestrator.process("What should I work on next?", {"user_id": 1})
    """

    def __init__(self, skill_reg: SkillRegistry = None):
        """
        Initialize the orchestrator with subagents.

        Args:
            skill_reg: Optional custom skill registry. Uses global if not provided.
        """
        self._skill_registry = skill_reg or skill_registry
        self._subagents: Dict[str, BaseSubagent] = {}
        self._logger = logging.getLogger("orchestrator")

        # Initialize default subagents
        self._initialize_default_agents()

    def _initialize_default_agents(self):
        """Initialize the default set of subagents."""
        # Task Management Agent
        self.register_agent(TaskManagementAgent(self._skill_registry))

        # Productivity Analysis Agent
        self.register_agent(ProductivityAnalysisAgent(self._skill_registry))

        # Smart Scheduling Agent
        self.register_agent(SmartSchedulingAgent(self._skill_registry))

        self._logger.info(f"Initialized {len(self._subagents)} subagents")

    def register_agent(self, agent: BaseSubagent) -> bool:
        """
        Register a subagent with the orchestrator.

        Args:
            agent: The subagent instance to register

        Returns:
            True if registration successful
        """
        if agent.name in self._subagents:
            self._logger.warning(f"Agent '{agent.name}' already registered, replacing")

        self._subagents[agent.name] = agent
        self._logger.info(f"Registered agent: {agent.name}")
        return True

    def unregister_agent(self, agent_name: str) -> bool:
        """
        Remove an agent from the orchestrator.

        Args:
            agent_name: Name of the agent to remove

        Returns:
            True if removed, False if not found
        """
        if agent_name in self._subagents:
            del self._subagents[agent_name]
            return True
        return False

    def get_agent(self, agent_name: str) -> Optional[BaseSubagent]:
        """Get an agent by name."""
        return self._subagents.get(agent_name)

    def list_agents(self) -> List[Dict[str, Any]]:
        """Get information about all registered agents."""
        return [agent.get_schema() for agent in self._subagents.values()]

    def find_best_agent(self, intent: str) -> Optional[tuple[BaseSubagent, float]]:
        """
        Find the best agent to handle an intent.

        Args:
            intent: The user's intent/request

        Returns:
            Tuple of (best_agent, confidence) or None if no agent can handle it
        """
        best_agent = None
        best_confidence = 0.0

        for agent in self._subagents.values():
            can_handle, confidence = agent.can_handle(intent)
            if can_handle and confidence > best_confidence:
                best_agent = agent
                best_confidence = confidence

        if best_agent:
            return (best_agent, best_confidence)
        return None

    def process(self, intent: str, context: Dict[str, Any] = None) -> SubagentResponse:
        """
        Process an intent by routing to the appropriate subagent.

        This is the main entry point for the orchestrator.

        Args:
            intent: The user's intent/request in natural language
            context: Additional context (user_id, conversation_history, etc.)

        Returns:
            SubagentResponse from the handling agent
        """
        start_time = datetime.now()
        context = context or {}

        self._logger.info(f"Processing intent: '{intent[:50]}...' with context: {list(context.keys())}")

        # Find the best agent to handle this intent
        result = self.find_best_agent(intent)

        if result:
            agent, confidence = result
            self._logger.info(f"Routing to agent '{agent.name}' with confidence {confidence:.2f}")

            try:
                response = agent.process(intent, context)
                response.confidence = confidence
                response.metadata["routed_by"] = "orchestrator"
                response.metadata["selection_confidence"] = confidence
                return response

            except Exception as e:
                self._logger.error(f"Agent '{agent.name}' failed: {str(e)}")
                return SubagentResponse(
                    success=False,
                    agent_name=agent.name,
                    action_taken="error",
                    message=f"An error occurred while processing your request: {str(e)}",
                    execution_time_ms=(datetime.now() - start_time).total_seconds() * 1000
                )
        else:
            # No agent can handle this intent
            self._logger.info("No suitable agent found for intent")
            return self._handle_unknown_intent(intent, context)

    def _handle_unknown_intent(self, intent: str, context: Dict[str, Any]) -> SubagentResponse:
        """
        Handle intents that no agent can process.

        Provides helpful suggestions about available capabilities.
        """
        capabilities = []
        for agent in self._subagents.values():
            capabilities.extend(agent.get_capabilities())

        suggestions = [
            "I can help you with:",
            "• Task management (add, list, complete, delete tasks)",
            "• Productivity analysis (statistics, trends, insights)",
            "• Smart scheduling (prioritize tasks, plan your day)",
            "",
            "Try asking things like:",
            "• 'Add a task to buy groceries'",
            "• 'What's my productivity like?'",
            "• 'What should I work on next?'",
        ]

        return SubagentResponse(
            success=True,
            agent_name="orchestrator",
            action_taken="help",
            message="I'm not sure how to help with that specific request.",
            suggestions=suggestions,
            metadata={"available_capabilities": list(set(capabilities))}
        )

    def process_with_fallback(
        self,
        intent: str,
        context: Dict[str, Any] = None,
        fallback_agents: List[str] = None
    ) -> SubagentResponse:
        """
        Process an intent with fallback agents if the primary fails.

        Args:
            intent: The user's intent
            context: Additional context
            fallback_agents: List of agent names to try as fallbacks

        Returns:
            SubagentResponse from the first successful agent
        """
        # Try primary routing first
        response = self.process(intent, context)

        if response.success:
            return response

        # Try fallback agents
        if fallback_agents:
            for agent_name in fallback_agents:
                agent = self.get_agent(agent_name)
                if agent:
                    try:
                        response = agent.process(intent, context)
                        if response.success:
                            response.metadata["fallback_used"] = True
                            return response
                    except Exception as e:
                        self._logger.warning(f"Fallback agent '{agent_name}' failed: {str(e)}")
                        continue

        return response

    def process_multi_agent(
        self,
        intent: str,
        context: Dict[str, Any] = None,
        agent_names: List[str] = None
    ) -> Dict[str, SubagentResponse]:
        """
        Process an intent with multiple agents and combine results.

        Useful for getting comprehensive information from different perspectives.

        Args:
            intent: The user's intent
            context: Additional context
            agent_names: Specific agents to use (uses all if not specified)

        Returns:
            Dictionary mapping agent names to their responses
        """
        context = context or {}
        agents_to_use = agent_names or list(self._subagents.keys())
        results = {}

        for agent_name in agents_to_use:
            agent = self.get_agent(agent_name)
            if agent:
                can_handle, confidence = agent.can_handle(intent)
                if can_handle:
                    try:
                        results[agent_name] = agent.process(intent, context)
                    except Exception as e:
                        self._logger.error(f"Agent '{agent_name}' failed in multi-agent: {str(e)}")
                        results[agent_name] = SubagentResponse(
                            success=False,
                            agent_name=agent_name,
                            action_taken="error",
                            message=str(e)
                        )

        return results

    def get_status(self) -> Dict[str, Any]:
        """Get the orchestrator's status and statistics."""
        return {
            "agents_registered": len(self._subagents),
            "agents": list(self._subagents.keys()),
            "skills_available": len(self._skill_registry),
            "skill_categories": self._skill_registry.get_summary().get("categories", {}),
        }


# Global orchestrator instance for easy access
agent_orchestrator = AgentOrchestrator()
