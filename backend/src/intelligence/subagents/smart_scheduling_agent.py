"""
Smart Scheduling Agent - Specialized agent for intelligent task scheduling.

This subagent handles:
- Task prioritization and ordering
- Schedule optimization
- Time estimation
- Workload balancing
"""

import re
from typing import Dict, Any, List, Optional
from datetime import datetime

from .base import BaseSubagent, SubagentResponse, AgentCapability
from ..skills.registry import SkillRegistry


class SmartSchedulingAgent(BaseSubagent):
    """
    Specialized agent for smart task scheduling.

    This agent:
    - Suggests optimal task ordering
    - Estimates task durations
    - Finds available time slots
    - Optimizes overall schedule
    """

    name = "smart_scheduling_agent"
    description = "Provides intelligent scheduling and task prioritization recommendations"
    version = "1.0.0"
    capabilities = [
        AgentCapability.SCHEDULING,
        AgentCapability.PLANNING,
        AgentCapability.RECOMMENDATIONS,
        AgentCapability.NATURAL_LANGUAGE,
    ]

    required_skills = [
        "suggest_task_order",
        "estimate_task_duration",
        "find_available_slots",
        "optimize_schedule",
    ]
    optional_skills = ["list_tasks", "identify_overdue_tasks"]

    # Intent patterns for scheduling operations
    INTENT_PATTERNS = {
        "order": [
            r"(?:what|which).*(?:should i|to)\s+(?:do|work on|start)\s+(?:first|next)",
            r"(?:prioritize|order|rank).*(?:my\s+)?tasks?",
            r"what(?:'s| is)\s+(?:most\s+)?(?:important|urgent)",
            r"(?:suggest|recommend).*(?:order|priority|sequence)",
            r"help me (?:decide|prioritize|order)",
        ],
        "estimate": [
            r"how long.*(?:take|need|require)",
            r"(?:estimate|predict).*(?:time|duration)",
            r"when (?:can|will|should).*(?:finish|complete|done)",
            r"time.*(?:estimate|estimation)",
        ],
        "slots": [
            r"(?:when|what).*(?:free|available|open)\s+(?:time|slot)",
            r"(?:find|show|suggest).*(?:time|slot).*(?:for|to)",
            r"(?:best|good)\s+time\s+(?:to|for)",
            r"schedule.*(?:new\s+)?task",
        ],
        "optimize": [
            r"(?:optimize|improve|better).*(?:my\s+)?(?:schedule|planning|workflow)",
            r"(?:help|how).*(?:plan|organize|manage).*(?:better|efficiently)",
            r"(?:review|check|analyze).*(?:my\s+)?(?:schedule|workload)",
            r"(?:am i|is my).*(?:schedule|workload).*(?:ok|good|balanced)",
            r"(?:too much|overloaded|overwhelmed)",
        ],
        "next": [
            r"what(?:'s| should be)\s+next",
            r"(?:what|which).*(?:next|now)",
            r"i(?:'m| am)\s+(?:done|finished).*what.*(?:next|now)",
        ],
        "plan_day": [
            r"plan\s+(?:my\s+)?(?:day|today|tomorrow)",
            r"(?:what|how).*(?:should|can).*(?:today|tomorrow)",
            r"(?:daily|day)\s+(?:plan|schedule|agenda)",
        ],
    }

    def __init__(self, skill_registry: SkillRegistry):
        super().__init__(skill_registry)
        self._compile_patterns()

    def _compile_patterns(self):
        """Pre-compile regex patterns."""
        self._compiled_patterns = {}
        for intent, patterns in self.INTENT_PATTERNS.items():
            self._compiled_patterns[intent] = [
                re.compile(p, re.IGNORECASE) for p in patterns
            ]

    def can_handle(self, intent: str) -> tuple[bool, float]:
        """
        Determine if this agent can handle the given intent.
        """
        intent_lower = intent.lower()

        # Check against patterns
        for action, patterns in self._compiled_patterns.items():
            for pattern in patterns:
                if pattern.search(intent_lower):
                    confidence = 0.9 if pattern.match(intent_lower) else 0.75
                    return True, confidence

        # Check for scheduling-related keywords
        scheduling_keywords = [
            "schedule", "prioritize", "order", "plan", "next",
            "first", "optimize", "when", "time", "slot",
            "duration", "estimate", "workload"
        ]
        if any(kw in intent_lower for kw in scheduling_keywords):
            return True, 0.6

        return False, 0.0

    def process(self, intent: str, context: Dict[str, Any] = None) -> SubagentResponse:
        """
        Process a scheduling intent.
        """
        start_time = datetime.now()
        context = context or {}
        user_id = context.get("user_id", 1)

        # Determine the action type
        action = self._detect_action(intent)

        try:
            if action == "order" or action == "next":
                response = self._handle_task_order(intent, user_id)
            elif action == "estimate":
                response = self._handle_duration_estimate(intent, user_id)
            elif action == "slots":
                response = self._handle_find_slots(intent, user_id)
            elif action == "optimize":
                response = self._handle_optimize(intent, user_id)
            elif action == "plan_day":
                response = self._handle_plan_day(intent, user_id)
            else:
                # Default to task ordering
                response = self._handle_task_order(intent, user_id)

            response.execution_time_ms = (datetime.now() - start_time).total_seconds() * 1000
            return response

        except Exception as e:
            self._logger.error(f"Error processing intent: {str(e)}")
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken=action or "error",
                message=f"Scheduling failed: {str(e)}",
                execution_time_ms=(datetime.now() - start_time).total_seconds() * 1000
            )

    def _detect_action(self, intent: str) -> Optional[str]:
        """Detect the intended action."""
        intent_lower = intent.lower()

        for action, patterns in self._compiled_patterns.items():
            for pattern in patterns:
                if pattern.search(intent_lower):
                    return action

        return None

    def _handle_task_order(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle task ordering/prioritization request."""
        # Extract strategy preference from intent
        strategy = self._extract_strategy(intent)
        max_tasks = self._extract_count(intent) or 5

        result = self.use_skill(
            "suggest_task_order",
            user_id=user_id,
            strategy=strategy,
            max_tasks=max_tasks
        )

        if result.success:
            data = result.data
            suggestions_list = data.get("suggestions", [])

            if not suggestions_list:
                return SubagentResponse(
                    success=True,
                    agent_name=self.name,
                    action_taken="task_order",
                    data=data,
                    message="You have no pending tasks. Great job staying on top of things!",
                    skills_used=["suggest_task_order"]
                )

            # Generate human-friendly message
            message_parts = [f"Here's your recommended task order using the '{strategy}' strategy:\n"]
            for item in suggestions_list[:5]:
                message_parts.append(
                    f"  {item['order']}. {item['title']} ({item['reasoning']})"
                )

            top_task = suggestions_list[0]
            suggestions = [
                f"Start with: {top_task['title']}",
                f"Using '{strategy}' strategy based on your request.",
            ]

            if data.get("total_pending", 0) > max_tasks:
                suggestions.append(f"Showing top {max_tasks} of {data['total_pending']} pending tasks.")

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="task_order",
                data=data,
                message="\n".join(message_parts),
                confidence=0.85,
                suggestions=suggestions,
                skills_used=["suggest_task_order"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="task_order",
                message=result.error or "Unable to suggest task order.",
                skills_used=["suggest_task_order"]
            )

    def _handle_duration_estimate(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle task duration estimation request."""
        task_id = self._extract_task_id(intent)

        result = self.use_skill(
            "estimate_task_duration",
            task_id=task_id,
            user_id=user_id
        )

        if result.success:
            data = result.data

            if task_id:
                # Specific task estimate
                hours = data.get("estimated_hours", 0)
                confidence = data.get("confidence", "low")
                title = data.get("task_title", f"Task {task_id}")

                if hours < 1:
                    time_str = f"{int(hours * 60)} minutes"
                elif hours < 24:
                    time_str = f"{hours:.1f} hours"
                else:
                    time_str = f"{hours / 24:.1f} days"

                message = f"Estimated time for '{title}': {time_str} (confidence: {confidence})"
                suggestions = []
                if confidence == "low":
                    suggestions.append("Low confidence due to limited historical data.")
                    suggestions.append("Complete more tasks to improve estimates.")
            else:
                # General estimates by priority
                estimates = data.get("estimates_by_priority", {})
                message_parts = ["Average task duration by priority:"]
                for priority, hours in estimates.items():
                    if hours < 24:
                        message_parts.append(f"  • {priority.capitalize()}: {hours:.1f} hours")
                    else:
                        message_parts.append(f"  • {priority.capitalize()}: {hours / 24:.1f} days")
                message = "\n".join(message_parts)
                suggestions = [data.get("note", "")]

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="duration_estimate",
                data=data,
                message=message,
                suggestions=suggestions,
                skills_used=["estimate_task_duration"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="duration_estimate",
                message=result.error or "Unable to estimate duration.",
                skills_used=["estimate_task_duration"]
            )

    def _handle_find_slots(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle finding available time slots."""
        days_ahead = self._extract_days_ahead(intent) or 7
        hours_needed = self._extract_hours_needed(intent) or 2

        result = self.use_skill(
            "find_available_slots",
            user_id=user_id,
            days_ahead=days_ahead,
            hours_needed=hours_needed
        )

        if result.success:
            data = result.data
            slots = data.get("slots", [])
            best_slot = data.get("best_slot", {})

            # Generate message
            recommended_slots = [s for s in slots if s.get("recommended")]
            message_parts = [f"Schedule analysis for the next {days_ahead} days:"]

            if best_slot:
                message_parts.append(f"\n📅 Best day for new tasks: {best_slot.get('day_name')} ({best_slot.get('date')})")

            message_parts.append(f"\nFound {len(recommended_slots)} recommended days with light workload.")

            # List recommended days
            if recommended_slots:
                message_parts.append("\nRecommended days:")
                for slot in recommended_slots[:3]:
                    status = "✅ Free" if slot["tasks_due"] == 0 else f"⚠️ {slot['tasks_due']} tasks due"
                    message_parts.append(f"  • {slot['day_name']}: {status}")

            suggestions = [data.get("recommendation", "")]

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="find_slots",
                data=data,
                message="\n".join(message_parts),
                suggestions=suggestions,
                skills_used=["find_available_slots"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="find_slots",
                message=result.error or "Unable to find available slots.",
                skills_used=["find_available_slots"]
            )

    def _handle_optimize(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle schedule optimization request."""
        result = self.use_skill("optimize_schedule", user_id=user_id)

        if result.success:
            data = result.data
            recommendations = data.get("recommendations", [])
            actions = data.get("suggested_actions", [])
            summary = data.get("summary", {})

            # Generate message
            message_parts = ["📊 Schedule Optimization Report\n"]

            message_parts.append(f"Summary: {summary.get('overdue', 0)} overdue, "
                               f"{summary.get('in_progress', 0)} in progress, "
                               f"{summary.get('due_this_week', 0)} due this week\n")

            message_parts.append("Recommendations:")
            for rec in recommendations:
                message_parts.append(f"  {rec}")

            if actions:
                message_parts.append("\nSuggested Actions:")
                for action in actions[:3]:
                    message_parts.append(
                        f"  • {action['task_title']}: {action['action'].replace('_', ' ')} ({action['reason']})"
                    )

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="optimize",
                data=data,
                message="\n".join(message_parts),
                suggestions=recommendations,
                skills_used=["optimize_schedule"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="optimize",
                message=result.error or "Unable to optimize schedule.",
                skills_used=["optimize_schedule"]
            )

    def _handle_plan_day(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle daily planning request."""
        # Combine task ordering and schedule optimization
        order_result = self.use_skill(
            "suggest_task_order",
            user_id=user_id,
            strategy="balanced",
            max_tasks=5
        )

        optimize_result = self.use_skill("optimize_schedule", user_id=user_id)

        skills_used = ["suggest_task_order", "optimize_schedule"]

        if order_result.success:
            suggestions_list = order_result.data.get("suggestions", [])
            recommendations = []
            if optimize_result.success:
                recommendations = optimize_result.data.get("recommendations", [])

            # Generate daily plan
            message_parts = ["📋 Your Daily Plan\n"]

            if not suggestions_list:
                message_parts.append("No pending tasks for today. You're all caught up!")
            else:
                message_parts.append("Today's Priority Tasks:")
                for i, task in enumerate(suggestions_list[:5], 1):
                    message_parts.append(f"  {i}. {task['title']}")
                    if task.get("reasoning"):
                        message_parts.append(f"     → {task['reasoning']}")

            if recommendations:
                message_parts.append("\n💡 Tips for Today:")
                for rec in recommendations[:2]:
                    message_parts.append(f"  {rec}")

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="plan_day",
                data={
                    "tasks": suggestions_list[:5],
                    "recommendations": recommendations,
                },
                message="\n".join(message_parts),
                suggestions=recommendations[:3] if recommendations else ["Start with your highest priority task!"],
                skills_used=skills_used
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="plan_day",
                message="Unable to create daily plan.",
                skills_used=skills_used
            )

    # Helper methods

    def _extract_strategy(self, intent: str) -> str:
        """Extract scheduling strategy from intent."""
        intent_lower = intent.lower()

        if "urgent" in intent_lower or "deadline" in intent_lower:
            return "urgent_first"
        elif "quick" in intent_lower or "easy" in intent_lower or "win" in intent_lower:
            return "quick_wins"

        return "balanced"

    def _extract_task_id(self, intent: str) -> Optional[int]:
        """Extract task ID from intent."""
        patterns = [
            r"task\s*#?\s*(\d+)",
            r"id\s*#?\s*(\d+)",
            r"#(\d+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, intent, re.IGNORECASE)
            if match:
                return int(match.group(1))

        return None

    def _extract_count(self, intent: str) -> Optional[int]:
        """Extract count/limit from intent."""
        patterns = [
            r"(?:top|first|next)\s+(\d+)",
            r"(\d+)\s+tasks?",
        ]

        for pattern in patterns:
            match = re.search(pattern, intent, re.IGNORECASE)
            if match:
                return int(match.group(1))

        return None

    def _extract_days_ahead(self, intent: str) -> Optional[int]:
        """Extract days ahead from intent."""
        intent_lower = intent.lower()

        if "today" in intent_lower:
            return 1
        elif "tomorrow" in intent_lower:
            return 2
        elif "week" in intent_lower:
            return 7
        elif "month" in intent_lower:
            return 30

        match = re.search(r"(\d+)\s*days?", intent_lower)
        if match:
            return int(match.group(1))

        return None

    def _extract_hours_needed(self, intent: str) -> Optional[int]:
        """Extract hours needed from intent."""
        match = re.search(r"(\d+)\s*hours?", intent.lower())
        if match:
            return int(match.group(1))
        return None
