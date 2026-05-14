from __future__ import annotations

import os

from pydantic import BaseModel, Field


class InferenceSettings(BaseModel):
    provider: str = "mlx_lm_server"
    base_url: str = Field(default="http://127.0.0.1:8080/v1")
    model: str = Field(default="mlx-community/Meta-Llama-3.1-8B-Instruct-4bit")
    timeout_seconds: float = 120.0

    @classmethod
    def from_env(cls) -> "InferenceSettings":
        return cls(
            provider=os.getenv("RESEARCH_AGENT_INFERENCE_PROVIDER", "mlx_lm_server"),
            base_url=os.getenv("RESEARCH_AGENT_INFERENCE_BASE_URL", "http://127.0.0.1:8080/v1"),
            model=os.getenv(
                "RESEARCH_AGENT_INFERENCE_MODEL",
                "mlx-community/Meta-Llama-3.1-8B-Instruct-4bit",
            ),
            timeout_seconds=float(os.getenv("RESEARCH_AGENT_INFERENCE_TIMEOUT_SECONDS", "120")),
        )
