"""
Scheduling Skills - Reusable skills for smart task scheduling.

These skills provide intelligent scheduling capabilities that can
help users optimize their task completion workflow.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlmodel import Session, select
from collections import defaultdict

from .base import AgentSkill, SkillResult, SkillCategory, SkillParameter
from .registry import skill_registry
from ...models.task import Task, TaskStatus, TaskPriority
from ...database.database import engine


class SuggestTaskOrderSkill(AgentSkill):
    """Skill for suggesting optimal task execution order."""

    name = "suggest_task_order"
    description = "Suggests an optimal order for completing tasks based on priority, deadlines, and dependencies"
    category = SkillCategory.SCHEDULING
    version = "1.0.0"
    cacheable = True

    parameters = [
        SkillParameter("user_id", "integer", "User ID", required=False, default=1),
        SkillParameter("max_tasks", "integer", "Maximum number of tasks to suggest", required=False, default=10),
        SkillParameter("strategy", "string", "Ordering strategy", required=False,
                      default="balanced", enum_values=["urgent_first", "quick_wins", "balanced"]),
    ]

    def execute(self, **kwargs) -> SkillResult:
        user_id = kwargs.get("user_id", 1)
        max_tasks = kwargs.get("max_tasks", 10)
        strategy = kwargs.get("strategy", "balanced")

        with Session(engine) as session:
            query = select(Task).where(
                Task.user_id == user_id,
                Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS])
            )
            tasks = session.exec(query).all()

            if not tasks:
                return SkillResult(
                    success=True,
                    data={"suggestions": [], "message": "No pending tasks to order."},
                    message="No pending tasks found."
                )

            # Score each task based on strategy
            scored_tasks = []
            now = datetime.utcnow()

            for task in tasks:
                score = self._calculate_task_score(task, now, strategy)
                scored_tasks.append({
                    "task": task,
                    "score": score,
                    "reasoning": self._get_reasoning(task, score, strategy),
                })

            # Sort by score (higher = should do first)
            scored_tasks.sort(key=lambda x: x["score"], reverse=True)

            # Format suggestions
            suggestions = []
            for i, item in enumerate(scored_tasks[:max_tasks], 1):
                task = item["task"]
                suggestions.append({
                    "order": i,
                    "task_id": task.id,
                    "title": task.title,
                    "priority": task.priority.value,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "score": round(item["score"], 2),
                    "reasoning": item["reasoning"],
                })

            return SkillResult(
                success=True,
                data={
                    "strategy": strategy,
                    "suggestions": suggestions,
                    "total_pending": len(tasks),
                },
                message=f"Suggested order for {min(max_tasks, len(tasks))} tasks using '{strategy}' strategy."
            )

    def _calculate_task_score(self, task: Task, now: datetime, strategy: str) -> float:
        """Calculate priority score for a task."""
        score = 0.0

        # Base priority score
        priority_scores = {"high": 30, "medium": 20, "low": 10}
        score += priority_scores.get(task.priority.value, 15)

        # Deadline urgency
        if task.due_date:
            hours_until_due = (task.due_date - now).total_seconds() / 3600
            if hours_until_due < 0:  # Overdue
                score += 50 + abs(hours_until_due / 24) * 10  # More overdue = higher score
            elif hours_until_due < 24:
                score += 40
            elif hours_until_due < 72:
                score += 25
            elif hours_until_due < 168:  # 1 week
                score += 10

        # Strategy adjustments
        if strategy == "urgent_first":
            # Boost deadline-based scoring
            if task.due_date:
                score *= 1.5
        elif strategy == "quick_wins":
            # Assume shorter titles = simpler tasks (heuristic)
            if len(task.title) < 30:
                score += 15
        # balanced: no additional adjustments

        # In-progress tasks get a boost (finish what you started)
        if task.status == TaskStatus.IN_PROGRESS:
            score += 20

        return score

    def _get_reasoning(self, task: Task, score: float, strategy: str) -> str:
        """Generate human-readable reasoning for the score."""
        reasons = []

        if task.priority == TaskPriority.HIGH:
            reasons.append("high priority")
        if task.status == TaskStatus.IN_PROGRESS:
            reasons.append("already in progress")

        if task.due_date:
            now = datetime.utcnow()
            hours = (task.due_date - now).total_seconds() / 3600
            if hours < 0:
                reasons.append(f"overdue by {abs(int(hours / 24))} days")
            elif hours < 24:
                reasons.append("due within 24 hours")
            elif hours < 72:
                reasons.append("due soon")

        if not reasons:
            reasons.append("standard priority")

        return ", ".join(reasons).capitalize()


class EstimateTaskDurationSkill(AgentSkill):
    """Skill for estimating task completion duration."""

    name = "estimate_task_duration"
    description = "Estimates how long tasks might take based on historical completion patterns"
    category = SkillCategory.SCHEDULING
    version = "1.0.0"

    parameters = [
        SkillParameter("task_id", "integer", "Specific task ID to estimate", required=False),
        SkillParameter("user_id", "integer", "User ID for historical analysis", required=False, default=1),
    ]

    def execute(self, **kwargs) -> SkillResult:
        task_id = kwargs.get("task_id")
        user_id = kwargs.get("user_id", 1)

        with Session(engine) as session:
            # Get completed tasks for baseline
            completed_query = select(Task).where(
                Task.user_id == user_id,
                Task.status == TaskStatus.COMPLETED,
                Task.completed_at.isnot(None)
            )
            completed_tasks = session.exec(completed_query).all()

            # Calculate average duration by priority
            duration_by_priority = defaultdict(list)
            for task in completed_tasks:
                if task.completed_at and task.created_at:
                    duration_hours = (task.completed_at - task.created_at).total_seconds() / 3600
                    duration_by_priority[task.priority.value].append(duration_hours)

            avg_by_priority = {}
            for priority, durations in duration_by_priority.items():
                if durations:
                    avg_by_priority[priority] = round(sum(durations) / len(durations), 2)

            # If specific task requested
            if task_id:
                task = session.get(Task, task_id)
                if not task:
                    return SkillResult(success=False, error=f"Task {task_id} not found")

                estimated_hours = avg_by_priority.get(
                    task.priority.value,
                    24.0  # Default to 24 hours if no data
                )

                return SkillResult(
                    success=True,
                    data={
                        "task_id": task_id,
                        "task_title": task.title,
                        "priority": task.priority.value,
                        "estimated_hours": estimated_hours,
                        "confidence": "medium" if len(duration_by_priority.get(task.priority.value, [])) > 3 else "low",
                    },
                    message=f"Estimated duration for '{task.title}': {estimated_hours:.1f} hours"
                )

            # Return general estimates
            return SkillResult(
                success=True,
                data={
                    "estimates_by_priority": avg_by_priority,
                    "sample_sizes": {p: len(d) for p, d in duration_by_priority.items()},
                    "note": "Estimates based on your historical task completion patterns",
                },
                message=f"Duration estimates available for {len(avg_by_priority)} priority levels."
            )


class FindAvailableSlotsSkill(AgentSkill):
    """Skill for finding available time slots."""

    name = "find_available_slots"
    description = "Finds potential time slots for scheduling new tasks based on existing deadlines"
    category = SkillCategory.SCHEDULING
    version = "1.0.0"

    parameters = [
        SkillParameter("user_id", "integer", "User ID", required=False, default=1),
        SkillParameter("days_ahead", "integer", "Days to look ahead", required=False, default=7),
        SkillParameter("hours_needed", "integer", "Hours needed for the task", required=False, default=2),
    ]

    def execute(self, **kwargs) -> SkillResult:
        user_id = kwargs.get("user_id", 1)
        days_ahead = kwargs.get("days_ahead", 7)
        hours_needed = kwargs.get("hours_needed", 2)

        now = datetime.utcnow()
        end_date = now + timedelta(days=days_ahead)

        with Session(engine) as session:
            # Get tasks with deadlines in the window
            query = select(Task).where(
                Task.user_id == user_id,
                Task.due_date.isnot(None),
                Task.due_date >= now,
                Task.due_date <= end_date,
                Task.status != TaskStatus.COMPLETED
            )
            tasks = session.exec(query).all()

            # Map deadlines to days
            deadline_days = defaultdict(list)
            for task in tasks:
                day_key = task.due_date.strftime("%Y-%m-%d")
                deadline_days[day_key].append({
                    "id": task.id,
                    "title": task.title,
                    "priority": task.priority.value,
                })

            # Find days with fewer commitments
            available_slots = []
            current = now
            while current <= end_date:
                day_key = current.strftime("%Y-%m-%d")
                day_name = current.strftime("%A")
                task_count = len(deadline_days.get(day_key, []))

                # Simple heuristic: fewer tasks = more available
                availability = "high" if task_count == 0 else "medium" if task_count <= 2 else "low"

                available_slots.append({
                    "date": day_key,
                    "day_name": day_name,
                    "tasks_due": task_count,
                    "availability": availability,
                    "recommended": task_count <= 1,
                })

                current += timedelta(days=1)

            # Find best slot
            best_slot = min(available_slots, key=lambda x: x["tasks_due"])

            return SkillResult(
                success=True,
                data={
                    "slots": available_slots,
                    "best_slot": best_slot,
                    "hours_needed": hours_needed,
                    "recommendation": f"Best day for new tasks: {best_slot['day_name']} ({best_slot['date']})"
                },
                message=f"Found {sum(1 for s in available_slots if s['recommended'])} recommended days in the next {days_ahead} days."
            )


class OptimizeScheduleSkill(AgentSkill):
    """Skill for optimizing overall task schedule."""

    name = "optimize_schedule"
    description = "Provides recommendations for optimizing the overall task schedule"
    category = SkillCategory.SCHEDULING
    version = "1.0.0"

    parameters = [
        SkillParameter("user_id", "integer", "User ID", required=False, default=1),
    ]

    def execute(self, **kwargs) -> SkillResult:
        user_id = kwargs.get("user_id", 1)

        with Session(engine) as session:
            query = select(Task).where(
                Task.user_id == user_id,
                Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS])
            )
            tasks = session.exec(query).all()

            if not tasks:
                return SkillResult(
                    success=True,
                    data={"recommendations": ["All tasks completed! Great job."]},
                    message="No pending tasks to optimize."
                )

            now = datetime.utcnow()
            recommendations = []
            actions = []

            # Analyze overdue tasks
            overdue = [t for t in tasks if t.due_date and t.due_date < now]
            if overdue:
                recommendations.append(f"⚠️ {len(overdue)} overdue tasks need immediate attention")
                for task in overdue[:3]:
                    actions.append({
                        "action": "complete_or_reschedule",
                        "task_id": task.id,
                        "task_title": task.title,
                        "reason": "overdue",
                    })

            # Analyze high-priority tasks without deadlines
            high_no_deadline = [
                t for t in tasks
                if t.priority == TaskPriority.HIGH and not t.due_date
            ]
            if high_no_deadline:
                recommendations.append(f"📅 {len(high_no_deadline)} high-priority tasks need deadlines")
                for task in high_no_deadline[:3]:
                    actions.append({
                        "action": "set_deadline",
                        "task_id": task.id,
                        "task_title": task.title,
                        "reason": "high priority without deadline",
                    })

            # Analyze stuck in-progress tasks
            in_progress = [t for t in tasks if t.status == TaskStatus.IN_PROGRESS]
            old_in_progress = [
                t for t in in_progress
                if t.updated_at and (now - t.updated_at).days > 3
            ]
            if old_in_progress:
                recommendations.append(f"🔄 {len(old_in_progress)} tasks stuck in progress for >3 days")
                for task in old_in_progress[:3]:
                    actions.append({
                        "action": "review_progress",
                        "task_id": task.id,
                        "task_title": task.title,
                        "reason": "stalled task",
                    })

            # Analyze workload distribution
            upcoming_week = [
                t for t in tasks
                if t.due_date and t.due_date <= now + timedelta(days=7)
            ]
            if len(upcoming_week) > 10:
                recommendations.append(f"📊 Heavy workload: {len(upcoming_week)} tasks due this week. Consider rescheduling.")

            # Analyze priority balance
            high_count = sum(1 for t in tasks if t.priority == TaskPriority.HIGH)
            if high_count > len(tasks) * 0.5:
                recommendations.append("🎯 Too many high-priority tasks. Review and re-prioritize.")

            if not recommendations:
                recommendations.append("✅ Schedule looks well-balanced!")

            return SkillResult(
                success=True,
                data={
                    "total_pending": len(tasks),
                    "recommendations": recommendations,
                    "suggested_actions": actions,
                    "summary": {
                        "overdue": len(overdue),
                        "in_progress": len(in_progress),
                        "due_this_week": len(upcoming_week),
                    }
                },
                message=f"Generated {len(recommendations)} recommendations for {len(tasks)} pending tasks."
            )


# Create and register skill instances
suggest_task_order_skill = SuggestTaskOrderSkill()
estimate_task_duration_skill = EstimateTaskDurationSkill()
find_available_slots_skill = FindAvailableSlotsSkill()
optimize_schedule_skill = OptimizeScheduleSkill()

skill_registry.register(suggest_task_order_skill)
skill_registry.register(estimate_task_duration_skill)
skill_registry.register(find_available_slots_skill)
skill_registry.register(optimize_schedule_skill)
