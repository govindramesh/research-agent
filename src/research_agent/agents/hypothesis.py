import logging

from research_agent.agents.base import Agent
from research_agent.models.api import ChatCompletionRequest, ChatMessage
from research_agent.models.state import HistoryEntry, ResearchState
from research_agent.services.inference import InferenceClient

logger = logging.getLogger(__name__)


class HypothesisAgent(Agent):
    name = "hypothesis"

    def __init__(self, inference_client: InferenceClient | None = None) -> None:
        self.inference_client = inference_client or InferenceClient()

    def run(self, state: ResearchState) -> ResearchState:
        hypothesis, source = self._generate_hypothesis(state)
        state.hypotheses = [hypothesis]
        state.history.append(
            HistoryEntry(
                agent=self.name,
                summary=f"Generated grounded research hypothesis via {source}.",
            )
        )
        return state

    def _generate_hypothesis(self, state: ResearchState) -> tuple[str, str]:
        request = ChatCompletionRequest(
            messages=[
                ChatMessage(
                    role="system",
                    content=(
                        "You are a research hypothesis agent. Return only the hypothesis as a "
                        "single concise string. Do not return JSON, markdown, titles, supporting "
                        "papers, experiments, or any extra fields."
                    ),
                ),
                ChatMessage(role="user", content=self._build_user_prompt(state)),
            ],
            temperature=0.3,
            max_tokens=700,
        )

        response = self.inference_client.chat_sync(request)
        content = self._extract_content(response)
        logger.info("hypothesis agent received model output topic=%r", state.topic)
        return self._parse_hypothesis(content), "model"

    def _build_user_prompt(self, state: ResearchState) -> str:
        paper_titles = "\n".join(f"- {paper.title}" for paper in state.papers[:8]) or "- none"
        background_context = state.research_context or "not provided"
        return (
            f"Topic: {state.topic}\n"
            f"Background research file: {state.research_context_file or 'not provided'}\n"
            "Background research file content:\n"
            f"{background_context}\n"
            "Retrieved papers:\n"
            f"{paper_titles}\n"
            "Your task is to generate one grounded, testable research hypothesis based on the provided information."
        )

    def _extract_content(self, response: ChatCompletionRequest | object) -> str:
        choices = getattr(response, "choices", [])
        if not choices:
            raise ValueError("Inference response did not include any choices.")
        content = choices[0].message.content.strip()
        if not content:
            raise ValueError("Inference response was empty.")
        return content

    def _parse_hypothesis(self, content: str) -> str:
        stripped = content.strip()
        if not stripped:
            raise ValueError("Hypothesis output was empty.")
        if stripped.startswith("["):
            raise ValueError("Hypothesis output must be a single string, not an array.")
        return stripped
