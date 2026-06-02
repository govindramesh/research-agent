from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class PlannerAction(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class ToolResponse(BaseModel):
    tool_name: str
    summary: str
    data: dict[str, Any] = Field(default_factory=dict)
    next_steps: list[str] = Field(default_factory=list)
