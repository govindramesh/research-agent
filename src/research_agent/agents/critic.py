from research_agent.agents.base import Agent
from research_agent.models.domain import Critique
from research_agent.models.state import HistoryEntry, ResearchState


class CriticAgent(Agent):
    name = "critic"

    def run(self, state: ResearchState) -> ResearchState:
        state.critique = Critique(
            score=7.8,
            novelty=8.1,
            feasibility=7.2,
            implementation_complexity=6.9,
            evidentiary_support=7.4,
            logical_consistency=8.0,
            overlap_with_existing_work=5.5,
            concerns=[
                "Novelty claim should be validated against more recent work.",
                "Experiment plan needs clearer dataset selection criteria.",
            ],
            recommendation="revise",
        )
        state.decision = "pending_human_review"
        state.history.append(
            HistoryEntry(agent=self.name, summary="Produced structured critique for review.")
        )
        return state
