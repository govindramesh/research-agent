from research_agent.agents.base import Agent
from research_agent.models.state import HistoryEntry, ResearchState


class RepoBuilderAgent(Agent):
    name = "repo_builder"

    def run(self, state: ResearchState) -> ResearchState:
        if state.repo_spec is None:
            return state

        state.repo_files = {
            "README.md": "# Generated Research Repository\n",
            "configs/default.yaml": "experiment:\n  name: placeholder\n",
            "src/train.py": 'def main() -> None:\n    print("train")\n',
        }
        state.history.append(
            HistoryEntry(agent=self.name, summary="Prepared generated repository file map.")
        )
        return state
