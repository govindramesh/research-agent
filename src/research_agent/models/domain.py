from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ResearchPlan(BaseModel):
    subtopics: list[str] = Field(default_factory=list)
    retrieval_objectives: list[str] = Field(default_factory=list)
    search_queries: list[str] = Field(default_factory=list)


class Paper(BaseModel):
    title: str
    authors: list[str] = Field(default_factory=list)
    abstract: str
    source: str
    url: str


class Critique(BaseModel):
    novelty: float
    feasibility: float
    literature_support: float
    scope_specificity: float
    overall_score: float
    comments: str


class ToolCallRecord(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    summary: str
    next_steps: list[str] = Field(default_factory=list)
