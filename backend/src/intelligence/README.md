# Reusable Intelligence Module

**Hackathon Bonus: Reusable Intelligence – Subagents & Agent Skills (+200 points)**

This module implements a reusable intelligence system with specialized subagents and composable agent skills.

## Architecture

```
intelligence/
├── __init__.py              # Module exports
├── orchestrator.py          # Routes requests to appropriate subagents
├── skills/                  # Reusable agent skills
│   ├── __init__.py
│   ├── base.py              # AgentSkill base class
│   ├── registry.py          # Central skill registry
│   ├── task_skills.py       # Task CRUD skills
│   ├── analysis_skills.py   # Productivity analysis skills
│   └── scheduling_skills.py # Smart scheduling skills
└── subagents/               # Specialized AI agents
    ├── __init__.py
    ├── base.py              # BaseSubagent class
    ├── task_management_agent.py
    ├── productivity_analysis_agent.py
    └── smart_scheduling_agent.py
```

## Components

### 1. Agent Skills

Skills are atomic, reusable functions that can be invoked by any subagent.

**Available Skills:**

| Category | Skill Name | Description |
|----------|------------|-------------|
| Task Management | `create_task` | Creates a new task |
| Task Management | `list_tasks` | Lists tasks with filters |
| Task Management | `update_task` | Updates task properties |
| Task Management | `complete_task` | Marks task as complete |
| Task Management | `delete_task` | Deletes a task |
| Task Management | `search_tasks` | Searches tasks by text |
| Analysis | `analyze_productivity` | Comprehensive productivity analysis |
| Analysis | `get_task_statistics` | Detailed task statistics |
| Analysis | `identify_overdue_tasks` | Finds overdue/urgent tasks |
| Analysis | `calculate_completion_rate` | Calculates completion rates |
| Scheduling | `suggest_task_order` | Suggests optimal task order |
| Scheduling | `estimate_task_duration` | Estimates task duration |
| Scheduling | `find_available_slots` | Finds free time slots |
| Scheduling | `optimize_schedule` | Schedule optimization |

**Using Skills:**

```python
from intelligence.skills import skill_registry

# Invoke a skill
result = skill_registry.invoke("create_task", title="Buy groceries", priority="high")

# List available skills
skills = skill_registry.list_all()

# Search skills
matching = skill_registry.search("productivity")
```

### 2. Subagents

Subagents are specialized AI agents focused on specific domains.

**Available Subagents:**

| Agent | Domain | Capabilities |
|-------|--------|--------------|
| `task_management_agent` | Task CRUD | Create, list, update, complete, delete, search tasks |
| `productivity_analysis_agent` | Analytics | Productivity metrics, trends, insights, statistics |
| `smart_scheduling_agent` | Planning | Task prioritization, daily planning, schedule optimization |

**Using Subagents:**

```python
from intelligence.subagents import TaskManagementAgent
from intelligence.skills import skill_registry

agent = TaskManagementAgent(skill_registry)

# Check if agent can handle an intent
can_handle, confidence = agent.can_handle("add a task to buy milk")

# Process an intent
response = agent.process("add a task to buy milk", {"user_id": 1})
```

### 3. Agent Orchestrator

The orchestrator routes requests to the most appropriate subagent.

```python
from intelligence import agent_orchestrator

# Process natural language
response = agent_orchestrator.process(
    "What should I work on next?",
    {"user_id": 1}
)

# Multi-agent processing
responses = agent_orchestrator.process_multi_agent(
    "How is my productivity?",
    {"user_id": 1}
)
```

## API Endpoints

The intelligence system is exposed via REST API at `/api/v1/intelligence/`:

### Skills

- `GET /skills` - List all skills
- `GET /skills/{name}` - Get skill details
- `POST /skills/invoke` - Invoke a skill
- `GET /skills/search/{query}` - Search skills

### Agents

- `GET /agents` - List all agents
- `GET /agents/{name}` - Get agent details
- `POST /agents/process` - Process intent through orchestrator
- `POST /agents/{name}/process` - Process with specific agent

### Quick Access

- `GET /quick/productivity/{user_id}` - Quick productivity check
- `GET /quick/next-task/{user_id}` - Get next recommended task
- `GET /quick/daily-plan/{user_id}` - Get daily plan

### Status

- `GET /status` - System status and capabilities

## Example Usage

### Via API

```bash
# Get next task recommendation
curl http://localhost:8000/api/v1/intelligence/quick/next-task/1

# Process natural language
curl -X POST http://localhost:8000/api/v1/intelligence/agents/process \
  -H "Content-Type: application/json" \
  -d '{"intent": "What is my productivity like this week?", "user_id": 1}'

# Invoke a skill directly
curl -X POST http://localhost:8000/api/v1/intelligence/skills/invoke \
  -H "Content-Type: application/json" \
  -d '{"skill_name": "analyze_productivity", "parameters": {"user_id": 1, "days": 7}}'
```

### Via Python

```python
from intelligence import agent_orchestrator, skill_registry

# Natural language processing
response = agent_orchestrator.process(
    "Plan my day and tell me what to focus on",
    {"user_id": 1}
)
print(response.message)
print(response.suggestions)

# Direct skill invocation
result = skill_registry.invoke(
    "suggest_task_order",
    user_id=1,
    strategy="urgent_first",
    max_tasks=5
)
print(result.data["suggestions"])
```

## Creating Custom Skills

```python
from intelligence.skills.base import AgentSkill, SkillResult, SkillCategory, SkillParameter
from intelligence.skills.registry import skill_registry

class MyCustomSkill(AgentSkill):
    name = "my_custom_skill"
    description = "Does something useful"
    category = SkillCategory.UTILITY

    parameters = [
        SkillParameter("input", "string", "Input value", required=True),
    ]

    def execute(self, **kwargs) -> SkillResult:
        input_value = kwargs.get("input")
        # Your logic here
        return SkillResult(
            success=True,
            data={"result": f"Processed: {input_value}"},
            message="Successfully processed input"
        )

# Register the skill
skill_registry.register(MyCustomSkill())
```

## Creating Custom Subagents

```python
from intelligence.subagents.base import BaseSubagent, SubagentResponse, AgentCapability

class MyCustomAgent(BaseSubagent):
    name = "my_custom_agent"
    description = "Handles custom domain"
    capabilities = [AgentCapability.UTILITY]
    required_skills = ["my_custom_skill"]

    def can_handle(self, intent: str) -> tuple[bool, float]:
        if "custom" in intent.lower():
            return True, 0.8
        return False, 0.0

    def process(self, intent: str, context: dict) -> SubagentResponse:
        result = self.use_skill("my_custom_skill", input=intent)
        return SubagentResponse(
            success=result.success,
            agent_name=self.name,
            action_taken="custom_action",
            data=result.data,
            message=result.message,
            skills_used=["my_custom_skill"]
        )

# Register with orchestrator
from intelligence import agent_orchestrator
agent_orchestrator.register_agent(MyCustomAgent(skill_registry))
```

## Design Principles

1. **Modularity**: Skills and agents are independent, composable units
2. **Reusability**: Skills can be used by multiple agents
3. **Extensibility**: Easy to add new skills and agents
4. **Natural Language**: Agents understand natural language intents
5. **Transparency**: Responses include which skills were used
6. **Confidence Scoring**: Agents report confidence in their handling
