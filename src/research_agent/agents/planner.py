from research_agent.agents.base import Agent
from research_agent.models.domain import ResearchPlan
from research_agent.models.state import HistoryEntry, ResearchState


class PlannerAgent(Agent):
    name = "planner"

    def run(self, state: ResearchState) -> ResearchState:
        topic = state.topic
        plan = ResearchPlan(
            subtopics=[
                f"{topic} foundations",
                f"{topic} methods",
                f"{topic} evaluation",
            ],
            retrieval_objectives=[
                "Find recent relevant literature",
                "Identify key approaches and limitations",
                "Surface implementation constraints",
            ],
            search_queries=[
                topic,
                f"{topic} recent papers",
                f"{topic} benchmarks",
            ],
        )
        state.plan = plan
        state.history.append(
            HistoryEntry(agent=self.name, summary="Generated initial research plan.")
        )
        return state
