import logging

from research_agent.agents.hypothesis import HypothesisAgent
from research_agent.models.state import ResearchState
from research_agent.tools.base import ToolResponse
from research_agent.tools.file_tools import FileTool

logger = logging.getLogger(__name__)


class HypothesisTool:
    name = "hypothesis"

    def __init__(
        self,
        hypothesis_agent: HypothesisAgent | None = None,
        file_tool: FileTool | None = None,
    ) -> None:
        self.hypothesis_agent = hypothesis_agent or HypothesisAgent()
        self.file_tool = file_tool or FileTool()

    def __call__(self, topic: str, context_file: str) -> ToolResponse:
        if not context_file:
            raise ValueError("HypothesisTool requires an explicit context_file path.")
        context_text = str(self.file_tool.read(context_file).data["content"])
        state = ResearchState(
            topic=topic,
            research_context_file=context_file,
            research_context=context_text,
        )
        state = self.hypothesis_agent.run(state)
        hypothesis = state.hypotheses[0]
        logger.info(
            "hypothesis tool result topic=%r context_file=%s hypothesis=%r",
            topic,
            context_file,
            hypothesis,
        )
        return ToolResponse(
            tool_name=self.name,
            summary="Generated one hypothesis from research context.",
            data={"hypothesis": hypothesis},
            next_steps=[
                "Check whether the hypothesis matches the user topic and do more research if needed.",
                "If the hypothesis is viable, call the critic tool to rate novelty, feasibility, literature support, and overall quality.",
            ],
        )
