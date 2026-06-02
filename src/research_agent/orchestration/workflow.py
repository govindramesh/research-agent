import logging

from research_agent.agents.planner import PlannerAgent
from research_agent.models.state import ResearchState
from research_agent.services.inference import InferenceClient
from research_agent.services.literature import LiteratureService
from research_agent.tools.research_tool import ResearchTool

logger = logging.getLogger(__name__)


class ResearchWorkflow:
    """Planner-led research workflow with subagents exposed as tool calls."""

    def __init__(
        self,
        inference_client: InferenceClient | None = None,
        literature_service: LiteratureService | None = None,
    ) -> None:
        self.planner = PlannerAgent(
            inference_client=inference_client,
            research_tool=ResearchTool(literature_service=literature_service),
        )

    def run(self, initial_state: ResearchState) -> ResearchState:
        logger.info("starting planner-led workflow topic=%r", initial_state.topic)
        state = self.planner.run(initial_state)
        logger.info("finished pre-review workflow topic=%r status=%s", state.topic, state.status)
        return state
