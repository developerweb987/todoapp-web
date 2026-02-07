"""
Intelligence API Router - Exposes the Reusable Intelligence system via REST endpoints.

This router provides:
- Skill discovery and invocation
- Subagent interaction
- Orchestrator access
- Intelligence system status
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime

from ...intelligence import (
    skill_registry,
    AgentOrchestrator,
    agent_orchestrator,
)
from ...intelligence.skills.base import SkillCategory

router = APIRouter(prefix="/intelligence", tags=["intelligence"])


# Request/Response Models

class SkillInvokeRequest(BaseModel):
    """Request model for invoking a skill."""
    skill_name: str = Field(..., description="Name of the skill to invoke")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Parameters for the skill")


class SkillInvokeResponse(BaseModel):
    """Response model for skill invocation."""
    success: bool
    data: Any = None
    message: str = ""
    error: Optional[str] = None
    execution_time_ms: float = 0.0


class AgentProcessRequest(BaseModel):
    """Request model for processing an intent through an agent."""
    intent: str = Field(..., description="The user's intent in natural language")
    user_id: int = Field(default=1, description="User ID for context")
    agent_name: Optional[str] = Field(None, description="Specific agent to use (optional)")


class AgentProcessResponse(BaseModel):
    """Response model for agent processing."""
    success: bool
    agent_name: str
    action_taken: str
    data: Any = None
    message: str = ""
    confidence: float = 1.0
    suggestions: List[str] = []
    skills_used: List[str] = []
    execution_time_ms: float = 0.0


class SkillSchema(BaseModel):
    """Schema for a skill."""
    name: str
    description: str
    category: str
    version: str
    parameters: List[Dict[str, Any]]
    requires_auth: bool
    is_destructive: bool
    cacheable: bool


class AgentSchema(BaseModel):
    """Schema for a subagent."""
    name: str
    description: str
    version: str
    capabilities: List[str]
    required_skills: List[str]
    optional_skills: List[str]


# Skill Endpoints

@router.get("/skills", response_model=List[SkillSchema])
async def list_skills(
    category: Optional[str] = Query(None, description="Filter by category")
):
    """
    List all available skills.

    Optionally filter by category (task_management, analysis, scheduling, utility).
    """
    if category:
        try:
            cat_enum = SkillCategory(category)
            skills = skill_registry.get_by_category(cat_enum)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid category: {category}. Valid categories: {[c.value for c in SkillCategory]}"
            )
    else:
        skills = skill_registry.list_all()

    return [skill.get_schema() for skill in skills]


@router.get("/skills/{skill_name}", response_model=SkillSchema)
async def get_skill(skill_name: str):
    """Get details about a specific skill."""
    schema = skill_registry.get_schema(skill_name)
    if not schema:
        raise HTTPException(status_code=404, detail=f"Skill not found: {skill_name}")
    return schema


@router.post("/skills/invoke", response_model=SkillInvokeResponse)
async def invoke_skill(request: SkillInvokeRequest):
    """
    Invoke a skill directly by name.

    This bypasses the agent layer and calls skills directly.
    Useful for programmatic access to specific capabilities.
    """
    result = skill_registry.invoke(request.skill_name, **request.parameters)

    return SkillInvokeResponse(
        success=result.success,
        data=result.data,
        message=result.message,
        error=result.error,
        execution_time_ms=result.execution_time_ms
    )


@router.get("/skills/search/{query}")
async def search_skills(query: str):
    """Search skills by name or description."""
    skills = skill_registry.search(query)
    return {
        "query": query,
        "count": len(skills),
        "skills": [skill.get_schema() for skill in skills]
    }


# Agent Endpoints

@router.get("/agents", response_model=List[AgentSchema])
async def list_agents():
    """List all available subagents."""
    return agent_orchestrator.list_agents()


@router.get("/agents/{agent_name}", response_model=AgentSchema)
async def get_agent(agent_name: str):
    """Get details about a specific agent."""
    agent = agent_orchestrator.get_agent(agent_name)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent not found: {agent_name}")
    return agent.get_schema()


@router.post("/agents/process", response_model=AgentProcessResponse)
async def process_intent(request: AgentProcessRequest):
    """
    Process a natural language intent through the intelligence system.

    The orchestrator will automatically route to the best agent,
    or you can specify a specific agent to use.
    """
    context = {"user_id": request.user_id}

    if request.agent_name:
        # Use specific agent
        agent = agent_orchestrator.get_agent(request.agent_name)
        if not agent:
            raise HTTPException(status_code=404, detail=f"Agent not found: {request.agent_name}")
        response = agent.process(request.intent, context)
    else:
        # Let orchestrator route
        response = agent_orchestrator.process(request.intent, context)

    return AgentProcessResponse(
        success=response.success,
        agent_name=response.agent_name,
        action_taken=response.action_taken,
        data=response.data,
        message=response.message,
        confidence=response.confidence,
        suggestions=response.suggestions,
        skills_used=response.skills_used,
        execution_time_ms=response.execution_time_ms
    )


@router.post("/agents/{agent_name}/process", response_model=AgentProcessResponse)
async def process_with_agent(agent_name: str, request: AgentProcessRequest):
    """Process an intent with a specific agent."""
    agent = agent_orchestrator.get_agent(agent_name)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent not found: {agent_name}")

    context = {"user_id": request.user_id}
    response = agent.process(request.intent, context)

    return AgentProcessResponse(
        success=response.success,
        agent_name=response.agent_name,
        action_taken=response.action_taken,
        data=response.data,
        message=response.message,
        confidence=response.confidence,
        suggestions=response.suggestions,
        skills_used=response.skills_used,
        execution_time_ms=response.execution_time_ms
    )


# Orchestrator Endpoints

@router.get("/status")
async def get_intelligence_status():
    """
    Get the status of the intelligence system.

    Returns information about registered agents, available skills,
    and system capabilities.
    """
    orchestrator_status = agent_orchestrator.get_status()
    registry_summary = skill_registry.get_summary()

    return {
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat(),
        "orchestrator": orchestrator_status,
        "skills": registry_summary,
        "capabilities": {
            "task_management": True,
            "productivity_analysis": True,
            "smart_scheduling": True,
        }
    }


@router.post("/multi-agent")
async def process_multi_agent(request: AgentProcessRequest):
    """
    Process an intent through multiple agents for comprehensive results.

    Returns responses from all agents that can handle the intent.
    """
    context = {"user_id": request.user_id}
    responses = agent_orchestrator.process_multi_agent(request.intent, context)

    return {
        "intent": request.intent,
        "responses": {
            name: {
                "success": resp.success,
                "action_taken": resp.action_taken,
                "message": resp.message,
                "data": resp.data,
            }
            for name, resp in responses.items()
        }
    }


# Convenience Endpoints for Common Operations

@router.get("/quick/productivity/{user_id}")
async def quick_productivity_check(user_id: int = 1):
    """Quick productivity check for a user."""
    response = agent_orchestrator.process(
        "How is my productivity?",
        {"user_id": user_id}
    )
    return {
        "success": response.success,
        "summary": response.message,
        "data": response.data,
        "suggestions": response.suggestions
    }


@router.get("/quick/next-task/{user_id}")
async def quick_next_task(user_id: int = 1):
    """Get the next recommended task for a user."""
    response = agent_orchestrator.process(
        "What should I work on next?",
        {"user_id": user_id}
    )
    return {
        "success": response.success,
        "recommendation": response.message,
        "data": response.data,
        "suggestions": response.suggestions
    }


@router.get("/quick/daily-plan/{user_id}")
async def quick_daily_plan(user_id: int = 1):
    """Get a daily plan for a user."""
    response = agent_orchestrator.process(
        "Plan my day",
        {"user_id": user_id}
    )
    return {
        "success": response.success,
        "plan": response.message,
        "data": response.data,
        "suggestions": response.suggestions
    }
