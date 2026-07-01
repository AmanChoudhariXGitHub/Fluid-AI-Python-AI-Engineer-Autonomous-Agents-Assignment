"""Pydantic models for request/response validation."""

from typing import List, Optional
from pydantic import BaseModel, Field


class AgentRequest(BaseModel):
    """Request body for the agent endpoint."""
    request: str = Field(..., description="Natural language request for document generation")


class Task(BaseModel):
    """Structured task with metadata for autonomous execution."""
    id: int = Field(..., description="Task identifier")
    name: str = Field(..., description="Task name")
    tool: str = Field(..., description="Tool to execute this task (e.g., 'llm_tool', 'timeline_tool')")
    priority: int = Field(default=1, description="Task priority (1=highest)")
    estimated_time: str = Field(default="5s", description="Estimated execution time")
    depends_on: List[int] = Field(default_factory=list, description="Task IDs this depends on")
    status: str = Field(default="pending", description="Task status")
    reason: str = Field(..., description="Reason for tool selection")


class PlannerOutput(BaseModel):
    """Output from the planner agent."""
    document_type: str
    assumptions: List[str]
    tasks: List[Task]


class ExecutorOutput(BaseModel):
    """Output from the executor agent."""
    sections: dict
    content_summary: str


class ReflectionOutput(BaseModel):
    """Output from the reflection agent."""
    is_complete: bool
    improvements: List[str]
    final_content: dict
    confidence_score: float = 0.9


class ExecutionStage(BaseModel):
    """Execution stage information."""
    stage: str
    status: str
    duration_ms: int


class ExecutionMetrics(BaseModel):
    """Execution metrics for a request."""
    execution_id: str
    planning_ms: int
    execution_ms: int
    reflection_ms: int
    doc_generation_ms: int
    total_ms: int
    stages: List[ExecutionStage]


class AgentResponse(BaseModel):
    """Final response from the agent."""
    document_type: str
    assumptions: List[str]
    tasks: List[Task]
    summary: str
    document: str
    success: bool = True
    error: Optional[str] = None
    execution_metrics: Optional[ExecutionMetrics] = None
