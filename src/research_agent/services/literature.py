from __future__ import annotations

import re

from research_agent.models.domain import Paper
from research_agent.services.arxiv import ArxivAdapter


class LiteratureService:
    """Thin retrieval service over arXiv search results."""

    def __init__(self, arxiv_adapter: ArxivAdapter | None = None) -> None:
        self.arxiv_adapter = arxiv_adapter or ArxivAdapter()

    async def search_async(self, query: str, max_results: int = 5) -> list[Paper]:
        papers = await self.arxiv_adapter.search_async(query, max_results=max_results)
        return self._dedupe_papers(papers)

    def _dedupe_papers(self, papers: list[Paper]) -> list[Paper]:
        deduped: dict[str, Paper] = {}
        for paper in papers:
            key = self._paper_key(paper)
            if key not in deduped:
                deduped[key] = paper
        return list(deduped.values())

    def _paper_key(self, paper: Paper) -> str:
        if "arxiv.org/abs/" in paper.url:
            return paper.url.rstrip("/").lower()
        normalized_title = re.sub(r"\s+", " ", paper.title.strip().lower())
        return f"title:{normalized_title}"
