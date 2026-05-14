from research_agent.agents.critic import CriticAgent
from research_agent.agents.engineering import EngineeringAgent
from research_agent.agents.hypothesis import HypothesisAgent
from research_agent.agents.planner import PlannerAgent
from research_agent.agents.publisher import PublisherAgent
from research_agent.agents.repo_builder import RepoBuilderAgent
from research_agent.agents.research import ResearchAgent
from research_agent.models.state import ResearchState


class ResearchWorkflow:
    """Deterministic state transition pipeline for research generation."""

    def __init__(self) -> None:
        self.pre_review_agents = [
            PlannerAgent(),
            ResearchAgent(),
            HypothesisAgent(),
            CriticAgent(),
        ]
        self.post_approval_agents = [
            EngineeringAgent(),
            RepoBuilderAgent(),
            PublisherAgent(),
        ]

    def run(self, initial_state: ResearchState) -> ResearchState:
        state = initial_state
        for agent in self.pre_review_agents:
            state = agent.run(state)
        return state

    def run_post_approval(self, approved_state: ResearchState) -> ResearchState:
        state = approved_state
        for agent in self.post_approval_agents:
            state = agent.run(state)
        return state
