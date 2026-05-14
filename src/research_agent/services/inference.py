from __future__ import annotations

from dataclasses import dataclass

import httpx

from research_agent.models.api import ChatCompletionRequest, ChatCompletionResponse
from research_agent.models.settings import InferenceSettings


@dataclass(slots=True)
class InferenceConfig:
    base_url: str = "http://127.0.0.1:8080/v1"
    model: str = "mlx-community/Meta-Llama-3.1-8B-Instruct-4bit"
    timeout_seconds: float = 120.0

    @classmethod
    def from_settings(cls, settings: InferenceSettings | None = None) -> "InferenceConfig":
        resolved = settings or InferenceSettings.from_env()
        return cls(
            base_url=resolved.base_url.rstrip("/"),
            model=resolved.model,
            timeout_seconds=resolved.timeout_seconds,
        )


class InferenceClient:
    """OpenAI-compatible client for a local mlx_lm.server instance."""

    def __init__(self, config: InferenceConfig | None = None) -> None:
        self.config = config or InferenceConfig.from_settings()

    async def chat(self, request: ChatCompletionRequest) -> ChatCompletionResponse:
        payload = request.model_dump()
        if payload["model"] is None:
            payload["model"] = self.config.model

        async with httpx.AsyncClient(timeout=self.config.timeout_seconds) as client:
            response = await client.post(
                f"{self.config.base_url}/chat/completions",
                json=payload,
            )
            response.raise_for_status()
            return ChatCompletionResponse.model_validate(response.json())
