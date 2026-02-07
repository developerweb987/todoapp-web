"""
Reusable Intelligence Module for Todo Application.

This module provides:
- Subagents: Specialized AI agents for different domains
- Agent Skills: Reusable functions/tools that can be shared across agents
- Skill Registry: Central management for discovering and invoking skills
- Agent Orchestrator: Routes requests to appropriate subagents

Hackathon Bonus: Reusable Intelligence – Subagents & Agent Skills (+200 points)
"""

from .skills import skill_registry, AgentSkill
from .subagents import (
    BaseSubagent,
    TaskManagementAgent,
    ProductivityAnalysisAgent,
    SmartSchedulingAgent,
)
from .orchestrator import AgentOrchestrator

# Global orchestrator instance for convenience
agent_orchestrator = AgentOrchestrator()

__all__ = [
    # Skills
    "skill_registry",
    "AgentSkill",
    # Subagents
    "BaseSubagent",
    "TaskManagementAgent",
    "ProductivityAnalysisAgent",
    "SmartSchedulingAgent",
    # Orchestrator
    "AgentOrchestrator",
    "agent_orchestrator",
]
