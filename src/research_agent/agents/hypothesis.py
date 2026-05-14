from research_agent.agents.base import Agent
from research_agent.models.domain import Hypothesis
from research_agent.models.state import HistoryEntry, ResearchState


class HypothesisAgent(Agent):
    name = "hypothesis"

    def run(self, state: ResearchState) -> ResearchState:
        paper_titles = [paper.title for paper in state.papers]
        state.hypotheses = [
            Hypothesis(
                title=f"{state.topic.title()} with adaptive critique loops",
                description=(
                    "Introduce a critique-aware controller that adjusts planning based on "
                    "retrieval confidence and prior failure modes."
                ),
                supporting_papers=paper_titles,
                proposed_experiment=(
                    "Compare a baseline pipeline against a critique-aware variant across "
                    "two benchmark tasks."
                ),
            )
        ]
        state.history.append(
            HistoryEntry(agent=self.name, summary="Generated grounded research hypotheses.")
        )
        return state
