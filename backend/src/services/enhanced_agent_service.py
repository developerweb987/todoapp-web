"""
Enhanced Agent Service - Integrates the legacy agent with the new Intelligence system.

This service bridges the existing Google Gemini agent with the new
Reusable Intelligence system (subagents and skills).
"""

import os
import json
import re
import warnings
from typing import Dict, Any, List, Optional

import google.generativeai as genai

from ..intelligence import agent_orchestrator, skill_registry
from ..intelligence.subagents.base import SubagentResponse
from .error_handler import error_handler

# Suppress deprecation warnings
warnings.filterwarnings("ignore", category=FutureWarning)


class EnhancedAgentService:
    """
    Enhanced service that combines Google Gemini NLP with the Reusable Intelligence system.

    This service:
    1. Uses Gemini for natural language understanding
    2. Routes to specialized subagents for domain-specific tasks
    3. Falls back to skill-based execution for direct actions
    4. Provides comprehensive responses with suggestions

    Usage:
        service = EnhancedAgentService()
        response = service.process_message("What should I work on next?", user_id=1)
    """

    def __init__(self):
        """Initialize the enhanced agent service."""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name="gemini-1.5-flash")

        # System prompt for the enhanced agent
        self.system_prompt = """You are an intelligent AI assistant for a todo application.
You have access to specialized agents for different tasks:

1. **Task Management Agent**: Handles creating, listing, updating, completing, and deleting tasks.
2. **Productivity Analysis Agent**: Analyzes productivity patterns, completion rates, and provides insights.
3. **Smart Scheduling Agent**: Helps prioritize tasks, plan your day, and find optimal schedules.

When the user makes a request, determine if it should be handled by:
- A specialized agent (task management, productivity, or scheduling)
- Direct action (clear task operations)

For task operations, respond with JSON in this format:
{
    "route_to": "agent" | "skill",
    "target": "task_management_agent" | "productivity_analysis_agent" | "smart_scheduling_agent" | "skill_name",
    "intent": "the user's intent in natural language",
    "extracted_params": {
        "title": "task title if mentioned",
        "task_id": "task ID if mentioned",
        "priority": "priority if mentioned",
        "status": "status if mentioned"
    }
}

For general conversation or unclear requests, respond naturally without JSON.
Be helpful, concise, and proactive in offering suggestions."""

    def process_message(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]] = None,
        user_id: int = 1
    ) -> str:
        """
        Process a user message through the enhanced intelligence system.

        Args:
            user_message: The message from the user
            conversation_history: Previous conversation for context
            user_id: The user's ID

        Returns:
            Response string for the user
        """
        # First, try to route through the orchestrator for known patterns
        orchestrator_result = self._try_orchestrator(user_message, user_id)

        if orchestrator_result:
            return self._format_agent_response(orchestrator_result)

        # If orchestrator couldn't handle it, use Gemini for NLP understanding
        return self._process_with_gemini(user_message, conversation_history, user_id)

    def _try_orchestrator(self, message: str, user_id: int) -> Optional[SubagentResponse]:
        """
        Try to handle the message through the orchestrator.

        Returns SubagentResponse if an agent can handle it, None otherwise.
        """
        result = agent_orchestrator.find_best_agent(message)

        if result:
            agent, confidence = result
            # Only route if confidence is high enough
            if confidence >= 0.6:
                return agent.process(message, {"user_id": user_id})

        return None

    def _process_with_gemini(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]] = None,
        user_id: int = 1
    ) -> str:
        """
        Process message through Gemini for complex NLP understanding.
        """
        # Build conversation history for Gemini
        gemini_history = [
            {"role": "user", "parts": [self.system_prompt]},
            {"role": "model", "parts": ["Understood. I will route requests appropriately and provide helpful responses."]}
        ]

        if conversation_history:
            for msg in conversation_history:
                role = "user" if msg.get("role") == "user" else "model"
                gemini_history.append({
                    "role": role,
                    "parts": [msg.get("content", "")]
                })

        # Create chat and send message
        chat = self.model.start_chat(history=gemini_history)
        response = chat.send_message(user_message)
        response_text = response.text

        # Check if Gemini returned a routing instruction
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)

        if json_match:
            try:
                parsed = json.loads(json_match.group())

                if "route_to" in parsed:
                    return self._handle_routing(parsed, user_id)

            except json.JSONDecodeError:
                pass

        # Return Gemini's natural language response
        return response_text

    def _handle_routing(self, routing_info: Dict[str, Any], user_id: int) -> str:
        """
        Handle routing instructions from Gemini.
        """
        route_type = routing_info.get("route_to")
        target = routing_info.get("target")
        intent = routing_info.get("intent", "")
        params = routing_info.get("extracted_params", {})

        if route_type == "agent":
            # Route to a specific subagent
            agent = agent_orchestrator.get_agent(target)
            if agent:
                response = agent.process(intent, {"user_id": user_id, **params})
                return self._format_agent_response(response)

        elif route_type == "skill":
            # Invoke a skill directly
            result = skill_registry.invoke(target, user_id=user_id, **params)
            if result.success:
                return f"{result.message}\n\n{json.dumps(result.data, indent=2) if result.data else ''}"
            else:
                return f"I encountered an issue: {result.error or result.message}"

        # Fallback to orchestrator
        response = agent_orchestrator.process(intent, {"user_id": user_id})
        return self._format_agent_response(response)

    def _format_agent_response(self, response: SubagentResponse) -> str:
        """
        Format a SubagentResponse into a user-friendly string.
        """
        parts = [response.message]

        # Add suggestions if available
        if response.suggestions:
            parts.append("\n💡 Suggestions:")
            for suggestion in response.suggestions[:3]:
                parts.append(f"  • {suggestion}")

        # Add skills used info (optional, for transparency)
        if response.skills_used:
            parts.append(f"\n[Used: {', '.join(response.skills_used)}]")

        return "\n".join(parts)

    def get_available_capabilities(self) -> Dict[str, Any]:
        """
        Get information about available intelligence capabilities.
        """
        return {
            "agents": agent_orchestrator.list_agents(),
            "skills": skill_registry.get_summary(),
            "status": agent_orchestrator.get_status(),
        }


# Global instance
enhanced_agent_service = EnhancedAgentService() if os.getenv("GEMINI_API_KEY") else None
