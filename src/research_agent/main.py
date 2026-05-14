from fastapi import FastAPI

from research_agent.api.routes import router

app = FastAPI(title="Research Agent", version="0.1.0")
app.include_router(router)
