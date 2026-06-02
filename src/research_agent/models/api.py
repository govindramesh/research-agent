from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from research_agent.models.domain import (
    Critique,
    ResearchPlan,
    ToolCallRecord,
)
from research_agent.models.state import HistoryEntry, ResearchState, WorkflowEvent


class ResearchRequest(BaseModel):
    topic: str
    constraints: list[str] = Field(default_factory=list)


class ResearchResponse(BaseModel):
    topic: str
    status: str
    plan: ResearchPlan | None = None
    hypotheses: list[str] = Field(default_factory=list)
    critique: Critique | None = None
    decision: str | None = None
    approval_prompt: str | None = None
    research_context_file: str | None = None
    artifact_files: list[str] = Field(default_factory=list)
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)
    events: list[WorkflowEvent] = Field(default_factory=list)
    history: list[HistoryEntry] = Field(default_factory=list)

    @classmethod
    def from_state(cls, state: ResearchState) -> "ResearchResponse":
        return cls(
            topic=state.topic,
            status=state.status,
            plan=state.plan,
            hypotheses=state.hypotheses,
            critique=state.critique,
            decision=state.decision,
            approval_prompt=state.approval_prompt,
            research_context_file=state.research_context_file,
            artifact_files=state.artifact_files,
            tool_calls=state.tool_calls,
            events=state.events,
            history=state.history,
        )


class ChatToolFunctionCall(BaseModel):
    name: str
    arguments: str


class ChatToolCall(BaseModel):
    id: str | None = None
    type: Literal["function"] = "function"
    function: ChatToolFunctionCall


class ChatMessage(BaseModel):
    role: str
    content: str | None = None
    tool_calls: list[ChatToolCall] | None = None


class ChatToolFunctionSchema(BaseModel):
    name: str
    description: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class ChatToolSchema(BaseModel):
    type: Literal["function"] = "function"
    function: ChatToolFunctionSchema


class ChatCompletionRequest(BaseModel):
    model: str | None = None
    messages: list[ChatMessage]
    temperature: float = 0.0
    max_tokens: int = 512
    tools: list[ChatToolSchema] | None = None
    tool_choice: str | dict[str, Any] | None = None


class ChatCompletionChoice(BaseModel):
    index: int
    finish_reason: str | None = None
    message: ChatMessage


class ChatCompletionResponse(BaseModel):
    id: str | None = None
    model: str | None = None
    choices: list[ChatCompletionChoice] = Field(default_factory=list)
