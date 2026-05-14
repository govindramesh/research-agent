from __future__ import annotations

from abc import ABC, abstractmethod

from research_agent.models.state import ResearchState


class Agent(ABC):
    """Base class for deterministic state transformations."""

    name: str

    @abstractmethod
    def run(self, state: ResearchState) -> ResearchState:
        """Transform and return the updated workflow state."""
