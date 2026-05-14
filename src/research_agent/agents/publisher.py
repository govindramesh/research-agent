from research_agent.agents.base import Agent
from research_agent.models.state import HistoryEntry, ResearchState


class PublisherAgent(Agent):
    name = "publisher"

    def run(self, state: ResearchState) -> ResearchState:
        state.history.append(
            HistoryEntry(
                agent=self.name,
                summary="Publication step is not yet implemented in the scaffold.",
            )
        )
        return state
