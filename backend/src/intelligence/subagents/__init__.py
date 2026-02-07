"""
Subagents Module - Specialized AI agents for different domains.

Each subagent:
- Has a specific domain focus
- Uses skills from the registry
- Can be composed with other subagents
- Provides domain-specific reasoning
"""

from .base import BaseSubagent, SubagentResponse
from .task_management_agent import TaskManagementAgent
from .productivity_analysis_agent import ProductivityAnalysisAgent
from .smart_scheduling_agent import SmartSchedulingAgent

__all__ = [
    "BaseSubagent",
    "SubagentResponse",
    "TaskManagementAgent",
    "ProductivityAnalysisAgent",
    "SmartSchedulingAgent",
]
