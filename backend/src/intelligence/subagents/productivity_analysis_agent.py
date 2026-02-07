"""
Productivity Analysis Agent - Specialized agent for analyzing productivity.

This subagent handles:
- Productivity metrics and trends
- Task completion analysis
- Identifying bottlenecks and patterns
- Providing actionable insights
"""

import re
from typing import Dict, Any, List, Optional
from datetime import datetime

from .base import BaseSubagent, SubagentResponse, AgentCapability
from ..skills.registry import SkillRegistry


class ProductivityAnalysisAgent(BaseSubagent):
    """
    Specialized agent for productivity analysis.

    This agent:
    - Analyzes task completion patterns
    - Identifies productivity trends
    - Provides actionable recommendations
    - Generates reports and insights
    """

    name = "productivity_analysis_agent"
    description = "Analyzes task completion patterns and provides productivity insights"
    version = "1.0.0"
    capabilities = [
        AgentCapability.ANALYSIS,
        AgentCapability.RECOMMENDATIONS,
        AgentCapability.NATURAL_LANGUAGE,
    ]

    required_skills = [
        "analyze_productivity",
        "get_task_statistics",
        "identify_overdue_tasks",
        "calculate_completion_rate",
    ]
    optional_skills = ["list_tasks"]

    # Intent patterns for analysis operations
    INTENT_PATTERNS = {
        "productivity": [
            r"(?:how|what).*(?:my\s+)?productivity",
            r"(?:analyze|check|show).*(?:my\s+)?productivity",
            r"am i (?:being\s+)?productive",
            r"productivity\s+(?:report|analysis|stats)",
        ],
        "statistics": [
            r"(?:task|todo)\s+(?:stats|statistics)",
            r"(?:show|get|what are).*(?:my\s+)?(?:stats|numbers)",
            r"how many tasks",
            r"(?:task|completion)\s+summary",
        ],
        "overdue": [
            r"(?:overdue|late|past due)\s+tasks?",
            r"what(?:'s| is).*(?:overdue|late)",
            r"(?:am i|do i have).*(?:behind|late)",
            r"missed\s+(?:deadlines?|due dates?)",
        ],
        "completion_rate": [
            r"(?:completion|success)\s+rate",
            r"how (?:many|much).*complet(?:ed|ing)",
            r"(?:what|how).*(?:my\s+)?progress",
            r"(?:task|goal)\s+progress",
        ],
        "trends": [
            r"(?:productivity|completion)\s+trend",
            r"(?:am i|how am i)\s+doing.*(?:lately|recently|this week)",
            r"(?:compare|vs|versus).*(?:last|previous)",
            r"getting (?:better|worse)",
        ],
        "insights": [
            r"(?:give|show|what are).*(?:insights?|recommendations?|tips?)",
            r"how can i (?:improve|do better|be more productive)",
            r"what should i (?:focus on|prioritize)",
            r"help me (?:improve|be more productive)",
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

        # Check for analysis-related keywords
        analysis_keywords = [
            "productivity", "analysis", "statistics", "progress",
            "completion", "rate", "trend", "insight", "overdue",
            "performance", "metrics", "report"
        ]
        if any(kw in intent_lower for kw in analysis_keywords):
            return True, 0.6

        return False, 0.0

    def process(self, intent: str, context: Dict[str, Any] = None) -> SubagentResponse:
        """
        Process a productivity analysis intent.
        """
        start_time = datetime.now()
        context = context or {}
        user_id = context.get("user_id", 1)

        # Determine the action type
        action = self._detect_action(intent)

        try:
            if action == "productivity":
                response = self._handle_productivity_analysis(intent, user_id)
            elif action == "statistics":
                response = self._handle_statistics(intent, user_id)
            elif action == "overdue":
                response = self._handle_overdue(intent, user_id)
            elif action == "completion_rate":
                response = self._handle_completion_rate(intent, user_id)
            elif action == "trends":
                response = self._handle_trends(intent, user_id)
            elif action == "insights":
                response = self._handle_insights(intent, user_id)
            else:
                # Default to general analysis
                response = self._handle_productivity_analysis(intent, user_id)

            response.execution_time_ms = (datetime.now() - start_time).total_seconds() * 1000
            return response

        except Exception as e:
            self._logger.error(f"Error processing intent: {str(e)}")
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken=action or "error",
                message=f"Analysis failed: {str(e)}",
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

    def _handle_productivity_analysis(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle comprehensive productivity analysis."""
        # Extract time period if mentioned
        days = self._extract_time_period(intent)

        result = self.use_skill(
            "analyze_productivity",
            user_id=user_id,
            days=days
        )

        if result.success:
            data = result.data
            insights = data.get("insights", [])

            # Generate human-friendly summary
            completion_rate = data.get("completion_rate_percent", 0)
            message = self._generate_productivity_summary(data)

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="productivity_analysis",
                data=data,
                message=message,
                confidence=0.9,
                suggestions=insights,
                skills_used=["analyze_productivity"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="productivity_analysis",
                message=result.error or "Unable to analyze productivity.",
                skills_used=["analyze_productivity"]
            )

    def _handle_statistics(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle task statistics request."""
        result = self.use_skill("get_task_statistics", user_id=user_id)

        if result.success:
            data = result.data
            message = self._generate_statistics_summary(data)

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="statistics",
                data=data,
                message=message,
                skills_used=["get_task_statistics"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="statistics",
                message=result.error or "Unable to retrieve statistics.",
                skills_used=["get_task_statistics"]
            )

    def _handle_overdue(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle overdue tasks inquiry."""
        result = self.use_skill("identify_overdue_tasks", user_id=user_id)

        if result.success:
            data = result.data
            overdue_count = data.get("overdue_count", 0)
            urgent_count = data.get("urgent_count", 0)

            suggestions = []
            if overdue_count > 0:
                suggestions.append("Focus on clearing overdue tasks first.")
                suggestions.append("Consider breaking large tasks into smaller pieces.")
            if urgent_count > 0:
                suggestions.append(f"You have {urgent_count} tasks due within 24 hours.")

            if overdue_count == 0 and urgent_count == 0:
                message = "Great news! You have no overdue or urgent tasks."
            else:
                message = result.message

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="overdue_check",
                data=data,
                message=message,
                suggestions=suggestions,
                skills_used=["identify_overdue_tasks"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="overdue_check",
                message=result.error or "Unable to check overdue tasks.",
                skills_used=["identify_overdue_tasks"]
            )

    def _handle_completion_rate(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle completion rate inquiry."""
        period = self._extract_period_name(intent)

        result = self.use_skill(
            "calculate_completion_rate",
            user_id=user_id,
            period=period
        )

        if result.success:
            data = result.data
            rate = data.get("completion_rate_percent", 0)
            trend = data.get("trend", 0)
            trend_dir = data.get("trend_direction", "stable")

            suggestions = []
            if rate < 50:
                suggestions.append("Try breaking tasks into smaller, achievable goals.")
                suggestions.append("Set realistic deadlines to improve completion rate.")
            elif rate >= 80:
                suggestions.append("Excellent work! Keep up the momentum.")

            if trend_dir == "down":
                suggestions.append("Your completion rate has decreased. Review your workload.")
            elif trend_dir == "up":
                suggestions.append("Great improvement! Your productivity is trending upward.")

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="completion_rate",
                data=data,
                message=result.message,
                suggestions=suggestions,
                skills_used=["calculate_completion_rate"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="completion_rate",
                message=result.error or "Unable to calculate completion rate.",
                skills_used=["calculate_completion_rate"]
            )

    def _handle_trends(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle productivity trends inquiry."""
        # Use both completion rate and productivity analysis for trends
        completion_result = self.use_skill(
            "calculate_completion_rate",
            user_id=user_id,
            period="week"
        )
        productivity_result = self.use_skill(
            "analyze_productivity",
            user_id=user_id,
            days=14  # Two weeks for trend
        )

        if completion_result.success and productivity_result.success:
            trend_data = {
                "completion_trend": completion_result.data,
                "productivity_analysis": productivity_result.data,
            }

            trend_dir = completion_result.data.get("trend_direction", "stable")
            trend_value = completion_result.data.get("trend", 0)

            if trend_dir == "up":
                message = f"Your productivity is improving! ↑{abs(trend_value):.1f}% from last week."
            elif trend_dir == "down":
                message = f"Your productivity has dipped slightly. ↓{abs(trend_value):.1f}% from last week."
            else:
                message = "Your productivity has been consistent this week."

            suggestions = productivity_result.data.get("insights", [])

            return SubagentResponse(
                success=True,
                agent_name=self.name,
                action_taken="trends",
                data=trend_data,
                message=message,
                suggestions=suggestions,
                skills_used=["calculate_completion_rate", "analyze_productivity"]
            )
        else:
            return SubagentResponse(
                success=False,
                agent_name=self.name,
                action_taken="trends",
                message="Unable to analyze trends. Need more historical data.",
                skills_used=["calculate_completion_rate", "analyze_productivity"]
            )

    def _handle_insights(self, intent: str, user_id: int) -> SubagentResponse:
        """Handle request for productivity insights and recommendations."""
        # Gather comprehensive data
        productivity_result = self.use_skill(
            "analyze_productivity",
            user_id=user_id,
            days=30
        )
        stats_result = self.use_skill("get_task_statistics", user_id=user_id)
        overdue_result = self.use_skill("identify_overdue_tasks", user_id=user_id)

        all_insights = []
        skills_used = []

        if productivity_result.success:
            all_insights.extend(productivity_result.data.get("insights", []))
            skills_used.append("analyze_productivity")

        if stats_result.success:
            skills_used.append("get_task_statistics")
            stats = stats_result.data
            if stats.get("overdue_tasks", 0) > 0:
                all_insights.append(f"Address your {stats['overdue_tasks']} overdue tasks to reduce stress.")

        if overdue_result.success:
            skills_used.append("identify_overdue_tasks")
            if overdue_result.data.get("urgent_count", 0) > 0:
                all_insights.append("Prioritize tasks due in the next 24 hours.")

        # Remove duplicates while preserving order
        seen = set()
        unique_insights = []
        for insight in all_insights:
            if insight not in seen:
                seen.add(insight)
                unique_insights.append(insight)

        message = "Here are personalized insights based on your task history:"
        if not unique_insights:
            unique_insights = [
                "Keep up the good work!",
                "Consider setting more deadlines to track progress better."
            ]

        return SubagentResponse(
            success=True,
            agent_name=self.name,
            action_taken="insights",
            data={"insights": unique_insights},
            message=message,
            suggestions=unique_insights[:5],  # Top 5 insights
            skills_used=skills_used
        )

    # Helper methods

    def _extract_time_period(self, intent: str) -> int:
        """Extract time period in days from intent."""
        intent_lower = intent.lower()

        if "today" in intent_lower:
            return 1
        elif "week" in intent_lower:
            return 7
        elif "month" in intent_lower:
            return 30
        elif "year" in intent_lower:
            return 365

        # Match explicit day counts
        match = re.search(r"(\d+)\s*days?", intent_lower)
        if match:
            return int(match.group(1))

        return 30  # Default to 30 days

    def _extract_period_name(self, intent: str) -> str:
        """Extract period name (day/week/month/all) from intent."""
        intent_lower = intent.lower()

        if "today" in intent_lower:
            return "day"
        elif "week" in intent_lower:
            return "week"
        elif "month" in intent_lower:
            return "month"
        elif "all" in intent_lower or "ever" in intent_lower:
            return "all"

        return "week"  # Default

    def _generate_productivity_summary(self, data: Dict[str, Any]) -> str:
        """Generate a human-friendly productivity summary."""
        rate = data.get("completion_rate_percent", 0)
        total = data.get("total_tasks", 0)
        completed = data.get("completed_tasks", 0)
        best_day = data.get("most_productive_day", "")

        parts = [f"Over the analyzed period, you completed {completed} of {total} tasks ({rate:.1f}% completion rate)."]

        if best_day:
            parts.append(f"Your most productive day is {best_day}.")

        avg_time = data.get("avg_completion_time_hours", 0)
        if avg_time > 0:
            if avg_time < 24:
                parts.append(f"Average task completion time: {avg_time:.1f} hours.")
            else:
                days = avg_time / 24
                parts.append(f"Average task completion time: {days:.1f} days.")

        return " ".join(parts)

    def _generate_statistics_summary(self, data: Dict[str, Any]) -> str:
        """Generate a human-friendly statistics summary."""
        total = data.get("total_tasks", 0)
        status_dist = data.get("status_distribution", {})
        priority_dist = data.get("priority_distribution", {})

        completed = status_dist.get("completed", 0)
        pending = status_dist.get("pending", 0)
        in_progress = status_dist.get("in_progress", 0)

        parts = [f"You have {total} total tasks:"]
        parts.append(f"{pending} pending, {in_progress} in progress, {completed} completed.")

        high_priority = priority_dist.get("high", 0)
        if high_priority > 0:
            parts.append(f"{high_priority} high-priority tasks.")

        overdue = data.get("overdue_tasks", 0)
        if overdue > 0:
            parts.append(f"⚠️ {overdue} tasks are overdue!")

        return " ".join(parts)
