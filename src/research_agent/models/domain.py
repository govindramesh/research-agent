from __future__ import annotations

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


class LiteratureCluster(BaseModel):
    name: str
    summary: str
    paper_titles: list[str] = Field(default_factory=list)


class ResearchSynthesis(BaseModel):
    clusters: list[LiteratureCluster] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)


class Hypothesis(BaseModel):
    title: str
    description: str
    supporting_papers: list[str] = Field(default_factory=list)
    proposed_experiment: str


class Critique(BaseModel):
    score: float
    novelty: float
    feasibility: float
    implementation_complexity: float
    evidentiary_support: float
    logical_consistency: float
    overlap_with_existing_work: float
    concerns: list[str] = Field(default_factory=list)
    recommendation: str


class RepoSpec(BaseModel):
    name: str
    summary: str
    modules: list[str] = Field(default_factory=list)
    deliverables: list[str] = Field(default_factory=list)
