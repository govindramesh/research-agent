import logging

from research_agent.agents.critic import CriticAgent
from research_agent.models.state import ResearchState
from research_agent.tools.base import ToolResponse
from research_agent.tools.file_tools import FileTool

logger = logging.getLogger(__name__)


class CriticTool:
    name = "critic"

    def __init__(
        self, critic_agent: CriticAgent | None = None, file_tool: FileTool | None = None
    ) -> None:
        self.critic_agent = critic_agent or CriticAgent()
        self.file_tool = file_tool or FileTool()

    def __call__(self, topic: str, hypotheses: list[str], context_file: str) -> ToolResponse:
        if not context_file:
            raise ValueError("CriticTool requires an explicit context_file path.")
        context_text = str(self.file_tool.read(context_file).data["content"])
        state = ResearchState(
            topic=topic,
            research_context_file=context_file,
            research_context=context_text,
            hypotheses=hypotheses,
        )
        state = self.critic_agent.run(state)
        critique = state.critique
        logger.info(
            "critic tool result topic=%r context_file=%s hypothesis_count=%d "
            "overall_score=%s novelty=%s feasibility=%s literature_support=%s "
            "scope_specificity=%s comments=%r",
            topic,
            context_file,
            len(hypotheses),
            critique.overall_score if critique else None,
            critique.novelty if critique else None,
            critique.feasibility if critique else None,
            critique.literature_support if critique else None,
            critique.scope_specificity if critique else None,
            critique.comments if critique else None,
        )
        return ToolResponse(
            tool_name=self.name,
            summary=(f"Critic overall score: {critique.overall_score if critique else 'unknown'}."),
            data={"critique": critique.model_dump() if critique else None},
            next_steps=[
                "Use the ratings and comments to decide whether to call human approval, revise the hypothesis, or do more research.",
                "Call human approval only if novelty, feasibility, literature support, scope/specificity, and overall score are strong enough.",
            ],
        )
