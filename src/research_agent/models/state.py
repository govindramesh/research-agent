from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from research_agent.models.domain import (
    Critique,
    Paper,
    ResearchPlan,
    ToolCallRecord,
)


class HistoryEntry(BaseModel):
    agent: str
    summary: str


class WorkflowEvent(BaseModel):
    type: str
    payload: dict[str, Any] = Field(default_factory=dict)


class ResearchState(BaseModel):
    topic: str
    constraints: list[str] = Field(default_factory=list)
    status: str = "submitted"
    revision_count: int = 0
    max_revision_cycles: int = 1
    plan: ResearchPlan | None = None
    papers: list[Paper] = Field(default_factory=list)
    hypotheses: list[str] = Field(default_factory=list)
    critique: Critique | None = None
    decision: str | None = None
    approval_prompt: str | None = None
    artifact_files: list[str] = Field(default_factory=list)
    research_context_file: str | None = None
    research_context: str | None = None
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)
    events: list[WorkflowEvent] = Field(default_factory=list)
    history: list[HistoryEntry] = Field(default_factory=list)
