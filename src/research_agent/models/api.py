from __future__ import annotations

from pydantic import BaseModel, Field

from research_agent.models.domain import Critique, Hypothesis, ResearchPlan, ResearchSynthesis
from research_agent.models.state import HistoryEntry, ResearchState


class ResearchRequest(BaseModel):
    topic: str
    constraints: list[str] = Field(default_factory=list)


class ResearchResponse(BaseModel):
    topic: str
    plan: ResearchPlan | None = None
    synthesis: ResearchSynthesis | None = None
    hypotheses: list[Hypothesis] = Field(default_factory=list)
    critique: Critique | None = None
    decision: str | None = None
    history: list[HistoryEntry] = Field(default_factory=list)

    @classmethod
    def from_state(cls, state: ResearchState) -> "ResearchResponse":
        return cls(
            topic=state.topic,
            plan=state.plan,
            synthesis=state.synthesis,
            hypotheses=state.hypotheses,
            critique=state.critique,
            decision=state.decision,
            history=state.history,
        )


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str | None = None
    messages: list[ChatMessage]
    temperature: float = 0.0
    max_tokens: int = 512


class ChatCompletionChoice(BaseModel):
    index: int
    finish_reason: str | None = None
    message: ChatMessage


class ChatCompletionResponse(BaseModel):
    id: str | None = None
    model: str | None = None
    choices: list[ChatCompletionChoice] = Field(default_factory=list)
