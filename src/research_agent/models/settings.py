from __future__ import annotations

import os

from pydantic import BaseModel, Field


class InferenceSettings(BaseModel):
    provider: str = "local"
    base_url: str = Field(default="http://127.0.0.1:8080/v1")
    model: str = Field(default="mlx-community/Qwen3.5-9B-MLX-4bit")
    openai_base_url: str = Field(default="https://api.openai.com/v1")
    openai_api_key: str | None = None
    openai_organization: str | None = None
    openai_project: str | None = None
    timeout_seconds: float = 120.0

    @classmethod
    def from_env(cls) -> "InferenceSettings":
        provider = os.getenv("RESEARCH_AGENT_INFERENCE_PROVIDER", "local")
        default_model = (
            "gpt-5.4-mini" if provider.lower() == "openai" else "mlx-community/Qwen3.5-9B-MLX-4bit"
        )
        return cls(
            provider=provider,
            base_url=os.getenv("RESEARCH_AGENT_INFERENCE_BASE_URL", "http://127.0.0.1:8080/v1"),
            model=os.getenv("RESEARCH_AGENT_INFERENCE_MODEL", default_model),
            openai_base_url=os.getenv(
                "RESEARCH_AGENT_OPENAI_BASE_URL", "https://api.openai.com/v1"
            ),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_organization=os.getenv("OPENAI_ORG_ID"),
            openai_project=os.getenv("OPENAI_PROJECT_ID"),
            timeout_seconds=float(os.getenv("RESEARCH_AGENT_INFERENCE_TIMEOUT_SECONDS", "120")),
        )
