from __future__ import annotations

import asyncio

from research_agent.models.domain import (
    Paper,
)
from research_agent.services.literature import LiteratureService
from research_agent.tools.base import ToolResponse


class ResearchTool:
    name = "research"

    def __init__(self, literature_service: LiteratureService | None = None) -> None:
        self.literature_service = literature_service or LiteratureService()

    def __call__(self, subquestions: list[str], max_results: int = 5) -> ToolResponse:
        return asyncio.run(self.run_async(subquestions=subquestions, max_results=max_results))

    async def run_async(self, subquestions: list[str], max_results: int = 5) -> ToolResponse:
        query_results: list[dict[str, object]] = []
        papers_by_key: dict[str, Paper] = {}
        search_results = await asyncio.gather(
            *[
                self._search_async(subquestion, max_results=max_results)
                for subquestion in subquestions
            ]
        )

        for subquestion, papers in zip(subquestions, search_results, strict=True):
            for paper in papers:
                papers_by_key[self._paper_key(paper)] = paper
            query_results.append(
                {
                    "subquestion": subquestion,
                    "papers": [paper.model_dump() for paper in papers],
                }
            )

        all_papers = list(papers_by_key.values())

        return ToolResponse(
            tool_name=self.name,
            summary=(
                f"Retrieved {len(all_papers)} unique arXiv papers for "
                f"{len(subquestions)} subquestions."
            ),
            data={
                "query_results": query_results,
                "papers": [paper.model_dump() for paper in all_papers],
            },
            next_steps=[
                "Inspect the returned paper titles, abstracts, authors, and URLs for relevance.",
                "Ask fully specified follow-up subquestions if the returned papers are thin or off-topic.",
                "When enough relevant evidence exists, write a curated background research file.",
            ],
        )

    async def _search_async(self, subquestion: str, max_results: int) -> list[Paper]:
        papers = await self.literature_service.search_async(subquestion, max_results=max_results)
        if not papers:
            raise ValueError(f"No arXiv papers found for subquestion: {subquestion}")
        return papers

    def _paper_key(self, paper: Paper) -> str:
        if "arxiv.org/abs/" in paper.url:
            return paper.url.rstrip("/").lower()
        return f"title:{' '.join(paper.title.strip().lower().split())}"
