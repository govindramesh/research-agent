from __future__ import annotations

import asyncio
import logging
import time
from urllib.parse import quote_plus
from xml.etree import ElementTree

import httpx

from research_agent.models.domain import Paper

ATOM_NAMESPACE = {"atom": "http://www.w3.org/2005/Atom"}
logger = logging.getLogger(__name__)


class ArxivAdapter:
    """Fetches and normalizes papers from the arXiv Atom API."""

    def __init__(
        self,
        base_url: str = "https://export.arxiv.org/api/query",
        timeout_seconds: float = 30.0,
        min_interval_seconds: float = 3.0,
        max_retries: int = 3,
    ) -> None:
        self.base_url = base_url
        self.timeout_seconds = timeout_seconds
        self.min_interval_seconds = min_interval_seconds
        self.max_retries = max_retries
        self._last_request_at = 0.0
        self._locks_by_loop: dict[int, asyncio.Lock] = {}

    async def search_async(self, query: str, max_results: int = 5) -> list[Paper]:
        url = (
            f"{self.base_url}?search_query=all:{quote_plus(query)}"
            f"&start=0&max_results={max_results}"
            "&sortBy=relevance&sortOrder=descending"
        )
        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            response = await self._get_with_retries(client, url, query)
        return self._parse_feed(response.text)

    async def _get_with_retries(
        self,
        client: httpx.AsyncClient,
        url: str,
        query: str,
    ) -> httpx.Response:
        for attempt in range(self.max_retries + 1):
            await self._wait_for_rate_limit()
            response = await client.get(url)
            if response.status_code == 429 and attempt < self.max_retries:
                delay = self._retry_delay(response, attempt)
                logger.warning(
                    "arxiv rate limited query=%r attempt=%d retry_after_seconds=%.1f body=%r",
                    query,
                    attempt + 1,
                    delay,
                    response.text[:240],
                )
                await asyncio.sleep(delay)
                continue
            try:
                response.raise_for_status()
            except httpx.HTTPStatusError:
                logger.error(
                    "arxiv request failed status=%s query=%r body=%r",
                    response.status_code,
                    query,
                    response.text[:500],
                )
                raise
            return response
        raise RuntimeError("unreachable arXiv retry loop state")

    async def _wait_for_rate_limit(self) -> None:
        lock = self._rate_limit_lock()
        async with lock:
            elapsed = time.monotonic() - self._last_request_at
            wait_seconds = self.min_interval_seconds - elapsed
            if wait_seconds > 0:
                await asyncio.sleep(wait_seconds)
            self._last_request_at = time.monotonic()

    def _rate_limit_lock(self) -> asyncio.Lock:
        loop = asyncio.get_running_loop()
        loop_key = id(loop)
        if loop_key not in self._locks_by_loop:
            self._locks_by_loop[loop_key] = asyncio.Lock()
        return self._locks_by_loop[loop_key]

    def _retry_delay(self, response: httpx.Response, attempt: int) -> float:
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                return max(float(retry_after), self.min_interval_seconds)
            except ValueError:
                pass
        return self.min_interval_seconds * (attempt + 2)

    def _parse_feed(self, xml_text: str) -> list[Paper]:
        root = ElementTree.fromstring(xml_text)
        papers: list[Paper] = []
        for entry in root.findall("atom:entry", ATOM_NAMESPACE):
            title = self._read_text(entry, "atom:title")
            abstract = self._read_text(entry, "atom:summary")
            url = self._read_text(entry, "atom:id")
            authors = [
                author_name.text.strip()
                for author in entry.findall("atom:author", ATOM_NAMESPACE)
                if (author_name := author.find("atom:name", ATOM_NAMESPACE)) is not None
                and author_name.text
            ]
            if not title or not abstract or not url:
                continue
            papers.append(
                Paper(
                    title=" ".join(title.split()),
                    authors=authors,
                    abstract=" ".join(abstract.split()),
                    source="arxiv",
                    url=url.strip(),
                )
            )
        return papers

    def _read_text(self, entry: ElementTree.Element, path: str) -> str:
        node = entry.find(path, ATOM_NAMESPACE)
        if node is None or node.text is None:
            return ""
        return node.text.strip()
