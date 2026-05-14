from __future__ import annotations

from pydantic import BaseModel, Field

from research_agent.models.domain import Critique, Hypothesis, Paper, RepoSpec, ResearchPlan, ResearchSynthesis


class HistoryEntry(BaseModel):
    agent: str
    summary: str


class ResearchState(BaseModel):
    topic: str
    constraints: list[str] = Field(default_factory=list)
    plan: ResearchPlan | None = None
    papers: list[Paper] = Field(default_factory=list)
    synthesis: ResearchSynthesis | None = None
    hypotheses: list[Hypothesis] = Field(default_factory=list)
    critique: Critique | None = None
    decision: str | None = None
    repo_spec: RepoSpec | None = None
    repo_files: dict[str, str] | None = None
    history: list[HistoryEntry] = Field(default_factory=list)
