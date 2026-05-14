from research_agent.models.state import ResearchState


class ResearchMemory:
    """Placeholder persistent memory interface."""

    async def save_state(self, state: ResearchState) -> None:
        _ = state

    async def load_history(self, topic: str) -> list[ResearchState]:
        _ = topic
        return []
