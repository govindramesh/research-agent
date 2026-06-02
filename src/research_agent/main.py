from __future__ import annotations

from fastapi import FastAPI

from research_agent.api.routes import router
from research_agent.utils.logging import configure_logging

configure_logging()

app = FastAPI(title="Research Agent", version="0.1.0")
app.include_router(router)
