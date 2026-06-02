from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from research_agent.models.api import ChatCompletionRequest, ChatCompletionResponse
from research_agent.models.settings import InferenceSettings

import logging

logger = logging.getLogger(__name__)


LOCAL_PROVIDER_ALIASES = {"local", "mlx", "mlx_lm", "mlx_lm_server"}
OPENAI_PROVIDER = "openai"


@dataclass(slots=True)
class InferenceConfig:
    provider: str = "local"
    base_url: str = "http://127.0.0.1:8080/v1"
    model: str = "mlx-community/Qwen3.5-9B-MLX-4bit"
    api_key: str | None = None
    organization: str | None = None
    project: str | None = None
    timeout_seconds: float = 300.0

    def __post_init__(self) -> None:
        self.provider = self.normalize_provider(self.provider)
        self.base_url = self.base_url.rstrip("/")

    @classmethod
    def from_settings(cls, settings: InferenceSettings | None = None) -> "InferenceConfig":
        resolved = settings or InferenceSettings.from_env()
        provider = cls.normalize_provider(resolved.provider)
        base_url = resolved.openai_base_url if provider == OPENAI_PROVIDER else resolved.base_url
        return cls(
            provider=provider,
            base_url=base_url.rstrip("/"),
            model=resolved.model,
            api_key=resolved.openai_api_key if provider == OPENAI_PROVIDER else None,
            organization=resolved.openai_organization if provider == OPENAI_PROVIDER else None,
            project=resolved.openai_project if provider == OPENAI_PROVIDER else None,
            timeout_seconds=resolved.timeout_seconds,
        )

    @staticmethod
    def normalize_provider(provider: str) -> str:
        normalized = provider.strip().lower()
        if normalized in LOCAL_PROVIDER_ALIASES:
            return "local"
        if normalized == OPENAI_PROVIDER:
            return OPENAI_PROVIDER
        supported = ", ".join(sorted([*LOCAL_PROVIDER_ALIASES, OPENAI_PROVIDER]))
        raise ValueError(
            f"Unsupported inference provider {provider!r}. Supported values: {supported}."
        )


class InferenceClient:
    """OpenAI-compatible chat client for local MLX or OpenAI-hosted inference."""

    def __init__(self, config: InferenceConfig | None = None) -> None:
        self.config = config or InferenceConfig.from_settings()

    def chat_sync(self, request: ChatCompletionRequest) -> ChatCompletionResponse:
        payload = self._build_payload(request)
        logger.info(
            "sending inference request provider=%s model=%s messages=%d",
            self.config.provider,
            payload["model"],
            len(payload["messages"]),
        )
        with httpx.Client(timeout=self.config.timeout_seconds) as client:
            response = client.post(
                f"{self.config.base_url}/chat/completions",
                json=payload,
                headers=self._headers(),
            )
            self._raise_for_status(response)
            return ChatCompletionResponse.model_validate(response.json())

    async def chat(self, request: ChatCompletionRequest) -> ChatCompletionResponse:
        payload = self._build_payload(request)
        async with httpx.AsyncClient(timeout=self.config.timeout_seconds) as client:
            response = await client.post(
                f"{self.config.base_url}/chat/completions",
                json=payload,
                headers=self._headers(),
            )
            self._raise_for_status(response)
            return ChatCompletionResponse.model_validate(response.json())

    def _build_payload(self, request: ChatCompletionRequest) -> dict[str, Any]:
        payload = request.model_dump(exclude_none=True)
        if payload.get("model") is None:
            payload["model"] = self.config.model
        if self.config.provider == OPENAI_PROVIDER and "max_tokens" in payload:
            payload["max_completion_tokens"] = payload.pop("max_tokens")
        return payload

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.config.provider == OPENAI_PROVIDER:
            if not self.config.api_key:
                raise ValueError(
                    "OPENAI_API_KEY is required when using the openai inference provider."
                )
            headers["Authorization"] = f"Bearer {self.config.api_key}"
            if self.config.organization:
                headers["OpenAI-Organization"] = self.config.organization
            if self.config.project:
                headers["OpenAI-Project"] = self.config.project
        return headers

    def _raise_for_status(self, response: httpx.Response) -> None:
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError:
            logger.error(
                "inference request failed provider=%s status=%s body=%s",
                self.config.provider,
                response.status_code,
                response.text,
            )
            raise
