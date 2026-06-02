from __future__ import annotations

import json
import logging

from research_agent.agents.base import Agent
from research_agent.models.api import ChatCompletionRequest, ChatMessage
from research_agent.models.domain import Critique
from research_agent.models.state import HistoryEntry, ResearchState
from research_agent.services.inference import InferenceClient

logger = logging.getLogger(__name__)


class CriticAgent(Agent):
    name = "critic"

    def __init__(self, inference_client: InferenceClient | None = None) -> None:
        self.inference_client = inference_client or InferenceClient()

    def run(self, state: ResearchState) -> ResearchState:
        critique, source = self._generate_critique(state)
        state.critique = critique
        state.decision = "pending_human_review"
        state.history.append(
            HistoryEntry(
                agent=self.name,
                summary=f"Produced structured critique for review via {source}.",
            )
        )
        return state

    def _generate_critique(self, state: ResearchState) -> tuple[Critique, str]:
        request = ChatCompletionRequest(
            messages=[
                ChatMessage(
                    role="system",
                    content=(
                        "You are a research critic. Return only valid JSON with keys "
                        '"novelty", "feasibility", "literature_support", '
                        '"scope_specificity", "overall_score", and "comments". '
                        "The five rating fields must be numbers on a 0.0 to "
                        "10.0 scale, where 0.0 is worst and 10.0 is best. Comments must be "
                        "natural-language text explaining the ratings and noting whether the "
                        "planner should consider more research, hypothesis revision, or human review."
                    ),
                ),
                ChatMessage(role="user", content=self._build_user_prompt(state)),
            ],
            temperature=0.2,
            max_tokens=700,
        )

        response = self.inference_client.chat_sync(request)
        content = self._extract_content(response)
        logger.info("critic agent received model output topic=%r", state.topic)
        return self._parse_critique(content), "model"

    def _build_user_prompt(self, state: ResearchState) -> str:
        hypothesis_text = (
            "\n".join([f"- {hypothesis}" for hypothesis in state.hypotheses])
            or "No hypotheses provided."
        )
        background_context = state.research_context or "not provided"
        return (
            f"Topic: {state.topic}\n"
            f"Background research file: {state.research_context_file or 'not provided'}\n"
            "Background research file content:\n"
            f"{background_context}\n"
            "Hypotheses:\n"
            f"{hypothesis_text}\n"
            "Critique the hypothesis only for novelty, feasibility, literature support, "
            "scope/specificity, and overall quality. Rate every numeric field on a 0.0 "
            "to 10.0 scale and include natural-language comments."
        )

    def _extract_content(self, response: ChatCompletionRequest | object) -> str:
        choices = getattr(response, "choices", [])
        if not choices:
            raise ValueError("Inference response did not include any choices.")
        content = choices[0].message.content.strip()
        if not content:
            raise ValueError("Inference response was empty.")
        return content

    def _parse_critique(self, content: str) -> Critique:
        start = content.find("{")
        end = content.rfind("}")
        if start == -1 or end == -1 or end < start:
            raise ValueError("Critique output did not contain a JSON object.")
        payload = json.loads(content[start : end + 1])
        return Critique.model_validate(payload)
