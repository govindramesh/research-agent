from research_agent.agents.base import Agent
from research_agent.models.domain import RepoSpec
from research_agent.models.state import HistoryEntry, ResearchState


class EngineeringAgent(Agent):
    name = "engineering"

    def run(self, state: ResearchState) -> ResearchState:
        title = state.hypotheses[0].title if state.hypotheses else state.topic
        state.repo_spec = RepoSpec(
            name=title.lower().replace(" ", "-"),
            summary="Experiment repository scaffold for an approved research direction.",
            modules=[
                "training pipeline",
                "evaluation pipeline",
                "dataset loader",
                "configuration system",
            ],
            deliverables=["README", "configs", "experiment entrypoints"],
        )
        state.history.append(
            HistoryEntry(agent=self.name, summary="Built repository specification.")
        )
        return state
