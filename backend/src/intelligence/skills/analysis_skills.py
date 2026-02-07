"""
Analysis Skills - Reusable skills for productivity analysis.

These skills provide analytical capabilities that can be used by
multiple subagents to understand task patterns and productivity metrics.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlmodel import Session, select
from collections import defaultdict

from .base import AgentSkill, SkillResult, SkillCategory, SkillParameter
from .registry import skill_registry
from ...models.task import Task, TaskStatus, TaskPriority
from ...database.database import engine


class AnalyzeProductivitySkill(AgentSkill):
    """Skill for analyzing overall productivity metrics."""

    name = "analyze_productivity"
    description = "Analyzes user productivity patterns including completion rates, peak hours, and trends"
    category = SkillCategory.ANALYSIS
    version = "1.0.0"
    cacheable = True
    cache_ttl_seconds = 300

    parameters = [
        SkillParameter("user_id", "integer", "User ID to analyze", required=False, default=1),
        SkillParameter("days", "integer", "Number of days to analyze", required=False, default=30),
    ]

    def execute(self, **kwargs) -> SkillResult:
        user_id = kwargs.get("user_id", 1)
        days = kwargs.get("days", 30)

        cutoff_date = datetime.utcnow() - timedelta(days=days)

        with Session(engine) as session:
            query = select(Task).where(
                Task.user_id == user_id,
                Task.created_at >= cutoff_date
            )
            tasks = session.exec(query).all()

            if not tasks:
                return SkillResult(
                    success=True,
                    data={"message": "No tasks found in the specified period"},
                    message="No tasks to analyze."
                )

            # Calculate metrics
            total_tasks = len(tasks)
            completed_tasks = [t for t in tasks if t.status == TaskStatus.COMPLETED]
            completion_rate = len(completed_tasks) / total_tasks * 100 if total_tasks > 0 else 0

            # Analyze completion times
            completion_times = []
            for task in completed_tasks:
                if task.completed_at and task.created_at:
                    completion_times.append((task.completed_at - task.created_at).total_seconds() / 3600)

            avg_completion_time = sum(completion_times) / len(completion_times) if completion_times else 0

            # Analyze by priority
            priority_breakdown = defaultdict(lambda: {"total": 0, "completed": 0})
            for task in tasks:
                priority_breakdown[task.priority.value]["total"] += 1
                if task.status == TaskStatus.COMPLETED:
                    priority_breakdown[task.priority.value]["completed"] += 1

            # Analyze by day of week
            day_breakdown = defaultdict(lambda: {"created": 0, "completed": 0})
            for task in tasks:
                day_name = task.created_at.strftime("%A")
                day_breakdown[day_name]["created"] += 1
            for task in completed_tasks:
                if task.completed_at:
                    day_name = task.completed_at.strftime("%A")
                    day_breakdown[day_name]["completed"] += 1

            # Find most productive day
            most_productive_day = max(
                day_breakdown.items(),
                key=lambda x: x[1]["completed"],
                default=(None, {"completed": 0})
            )

            analysis = {
                "period_days": days,
                "total_tasks": total_tasks,
                "completed_tasks": len(completed_tasks),
                "completion_rate_percent": round(completion_rate, 2),
                "avg_completion_time_hours": round(avg_completion_time, 2),
                "priority_breakdown": dict(priority_breakdown),
                "day_breakdown": dict(day_breakdown),
                "most_productive_day": most_productive_day[0],
                "insights": self._generate_insights(
                    completion_rate, avg_completion_time, priority_breakdown, most_productive_day[0]
                ),
            }

            return SkillResult(
                success=True,
                data=analysis,
                message=f"Productivity analysis complete. {completion_rate:.1f}% completion rate over {days} days."
            )

    def _generate_insights(self, completion_rate, avg_time, priority_breakdown, best_day):
        """Generate actionable insights from the analysis."""
        insights = []

        if completion_rate >= 80:
            insights.append("Excellent completion rate! You're staying on top of your tasks.")
        elif completion_rate >= 50:
            insights.append("Good progress. Consider breaking down larger tasks to improve completion.")
        else:
            insights.append("Completion rate could improve. Try setting smaller, more achievable goals.")

        if avg_time > 48:
            insights.append("Tasks are taking longer than expected. Consider setting intermediate deadlines.")
        elif avg_time < 24 and avg_time > 0:
            insights.append("Quick task turnaround! You're efficient at completing tasks.")

        if best_day:
            insights.append(f"You're most productive on {best_day}s. Schedule important tasks then.")

        # Check priority balance
        high_priority = priority_breakdown.get("high", {})
        if high_priority.get("total", 0) > 0:
            high_completion = high_priority.get("completed", 0) / high_priority["total"] * 100
            if high_completion < 50:
                insights.append("Focus on completing high-priority tasks first.")

        return insights


class GetTaskStatisticsSkill(AgentSkill):
    """Skill for getting detailed task statistics."""

    name = "get_task_statistics"
    description = "Retrieves detailed statistics about tasks including counts, averages, and distributions"
    category = SkillCategory.ANALYSIS
    version = "1.0.0"
    cacheable = True

    parameters = [
        SkillParameter("user_id", "integer", "User ID", required=False, default=1),
    ]

    def execute(self, **kwargs) -> SkillResult:
        user_id = kwargs.get("user_id", 1)

        with Session(engine) as session:
            query = select(Task).where(Task.user_id == user_id)
            tasks = session.exec(query).all()

            # Status distribution
            status_counts = defaultdict(int)
            for task in tasks:
                status_counts[task.status.value] += 1

            # Priority distribution
            priority_counts = defaultdict(int)
            for task in tasks:
                priority_counts[task.priority.value] += 1

            # Tasks with due dates
            tasks_with_due = [t for t in tasks if t.due_date]
            overdue_tasks = [
                t for t in tasks_with_due
                if t.due_date < datetime.utcnow() and t.status != TaskStatus.COMPLETED
            ]

            # Recent activity (last 7 days)
            week_ago = datetime.utcnow() - timedelta(days=7)
            recent_created = [t for t in tasks if t.created_at >= week_ago]
            recent_completed = [
                t for t in tasks
                if t.completed_at and t.completed_at >= week_ago
            ]

            stats = {
                "total_tasks": len(tasks),
                "status_distribution": dict(status_counts),
                "priority_distribution": dict(priority_counts),
                "tasks_with_due_date": len(tasks_with_due),
                "overdue_tasks": len(overdue_tasks),
                "recent_activity": {
                    "created_last_7_days": len(recent_created),
                    "completed_last_7_days": len(recent_completed),
                },
            }

            return SkillResult(
                success=True,
                data=stats,
                message=f"Statistics retrieved for {len(tasks)} tasks."
            )


class IdentifyOverdueTasksSkill(AgentSkill):
    """Skill for identifying overdue tasks."""

    name = "identify_overdue_tasks"
    description = "Finds all tasks that are past their due date and not completed"
    category = SkillCategory.ANALYSIS
    version = "1.0.0"

    parameters = [
        SkillParameter("user_id", "integer", "User ID", required=False, default=1),
        SkillParameter("include_urgent", "boolean", "Include tasks due within 24 hours", required=False, default=True),
    ]

    def execute(self, **kwargs) -> SkillResult:
        user_id = kwargs.get("user_id", 1)
        include_urgent = kwargs.get("include_urgent", True)

        now = datetime.utcnow()
        urgent_threshold = now + timedelta(hours=24)

        with Session(engine) as session:
            query = select(Task).where(
                Task.user_id == user_id,
                Task.due_date.isnot(None),
                Task.status != TaskStatus.COMPLETED
            )
            tasks = session.exec(query).all()

            overdue = []
            urgent = []

            for task in tasks:
                task_data = {
                    "id": task.id,
                    "title": task.title,
                    "due_date": task.due_date.isoformat(),
                    "priority": task.priority.value,
                    "status": task.status.value,
                }

                if task.due_date < now:
                    days_overdue = (now - task.due_date).days
                    task_data["days_overdue"] = days_overdue
                    overdue.append(task_data)
                elif include_urgent and task.due_date < urgent_threshold:
                    hours_until_due = (task.due_date - now).total_seconds() / 3600
                    task_data["hours_until_due"] = round(hours_until_due, 1)
                    urgent.append(task_data)

            # Sort by urgency (most overdue first, then by priority)
            overdue.sort(key=lambda x: (-x.get("days_overdue", 0), x["priority"]))
            urgent.sort(key=lambda x: (x.get("hours_until_due", 24), x["priority"]))

            result = {
                "overdue_tasks": overdue,
                "urgent_tasks": urgent,
                "overdue_count": len(overdue),
                "urgent_count": len(urgent),
            }

            message_parts = []
            if overdue:
                message_parts.append(f"{len(overdue)} overdue tasks")
            if urgent:
                message_parts.append(f"{len(urgent)} tasks due within 24 hours")
            if not message_parts:
                message_parts.append("No overdue or urgent tasks")

            return SkillResult(
                success=True,
                data=result,
                message=" and ".join(message_parts) + "."
            )


class CalculateCompletionRateSkill(AgentSkill):
    """Skill for calculating task completion rates over time."""

    name = "calculate_completion_rate"
    description = "Calculates task completion rates for different time periods"
    category = SkillCategory.ANALYSIS
    version = "1.0.0"
    cacheable = True

    parameters = [
        SkillParameter("user_id", "integer", "User ID", required=False, default=1),
        SkillParameter("period", "string", "Time period to analyze", required=False,
                      default="week", enum_values=["day", "week", "month", "all"]),
    ]

    def execute(self, **kwargs) -> SkillResult:
        user_id = kwargs.get("user_id", 1)
        period = kwargs.get("period", "week")

        period_days = {
            "day": 1,
            "week": 7,
            "month": 30,
            "all": 36500,  # ~100 years
        }

        cutoff = datetime.utcnow() - timedelta(days=period_days.get(period, 7))

        with Session(engine) as session:
            query = select(Task).where(
                Task.user_id == user_id,
                Task.created_at >= cutoff
            )
            tasks = session.exec(query).all()

            total = len(tasks)
            completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
            rate = (completed / total * 100) if total > 0 else 0

            # Calculate trend (compare to previous period)
            prev_cutoff = cutoff - timedelta(days=period_days.get(period, 7))
            prev_query = select(Task).where(
                Task.user_id == user_id,
                Task.created_at >= prev_cutoff,
                Task.created_at < cutoff
            )
            prev_tasks = session.exec(prev_query).all()
            prev_total = len(prev_tasks)
            prev_completed = sum(1 for t in prev_tasks if t.status == TaskStatus.COMPLETED)
            prev_rate = (prev_completed / prev_total * 100) if prev_total > 0 else 0

            trend = rate - prev_rate

            result = {
                "period": period,
                "total_tasks": total,
                "completed_tasks": completed,
                "completion_rate_percent": round(rate, 2),
                "previous_period_rate": round(prev_rate, 2),
                "trend": round(trend, 2),
                "trend_direction": "up" if trend > 0 else "down" if trend < 0 else "stable",
            }

            trend_msg = f"{'↑' if trend > 0 else '↓' if trend < 0 else '→'} {abs(trend):.1f}% from previous {period}"

            return SkillResult(
                success=True,
                data=result,
                message=f"Completion rate: {rate:.1f}% ({completed}/{total} tasks). {trend_msg}"
            )


# Create and register skill instances
analyze_productivity_skill = AnalyzeProductivitySkill()
get_task_statistics_skill = GetTaskStatisticsSkill()
identify_overdue_tasks_skill = IdentifyOverdueTasksSkill()
calculate_completion_rate_skill = CalculateCompletionRateSkill()

skill_registry.register(analyze_productivity_skill)
skill_registry.register(get_task_statistics_skill)
skill_registry.register(identify_overdue_tasks_skill)
skill_registry.register(calculate_completion_rate_skill)
