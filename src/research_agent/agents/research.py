from research_agent.agents.base import Agent
from research_agent.models.domain import LiteratureCluster, Paper, ResearchSynthesis
from research_agent.models.state import HistoryEntry, ResearchState


class ResearchAgent(Agent):
    name = "research"

    def run(self, state: ResearchState) -> ResearchState:
        topic = state.topic
        papers = [
            Paper(
                title=f"Survey of {topic}",
                authors=["Placeholder Author"],
                abstract=f"Placeholder abstract for {topic}.",
                source="arxiv",
                url="https://example.com/paper-1",
            ),
            Paper(
                title=f"Benchmarking {topic}",
                authors=["Placeholder Author"],
                abstract=f"Placeholder benchmark analysis for {topic}.",
                source="semantic_scholar",
                url="https://example.com/paper-2",
            ),
        ]
        synthesis = ResearchSynthesis(
            clusters=[
                LiteratureCluster(
                    name="core methods",
                    summary="Initial placeholder cluster for foundational methods.",
                    paper_titles=[paper.title for paper in papers],
                )
            ],
            limitations=["Need stronger empirical comparisons."],
            open_questions=["Which settings benefit most from the proposed methods?"],
        )
        state.papers = papers
        state.synthesis = synthesis
        state.history.append(
            HistoryEntry(agent=self.name, summary="Synthesized placeholder literature findings.")
        )
        return state
