import asyncio
import logging

from fastapi import APIRouter

from research_agent.models.api import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ResearchRequest,
    ResearchResponse,
)
from research_agent.models.state import ResearchState
from research_agent.orchestration.workflow import ResearchWorkflow
from research_agent.services.inference import InferenceClient, InferenceConfig

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/research", response_model=ResearchResponse)
async def run_research(request: ResearchRequest) -> ResearchResponse:
    logger.info(
        "received research request topic=%r constraints=%d", request.topic, len(request.constraints)
    )
    workflow = ResearchWorkflow()
    state = await asyncio.to_thread(
        workflow.run,
        ResearchState(topic=request.topic, constraints=request.constraints),
    )
    logger.info(
        "completed research request topic=%r status=%s events=%d papers=%d hypotheses=%d",
        state.topic,
        state.status,
        len(state.events),
        len(state.papers),
        len(state.hypotheses),
    )
    return ResearchResponse.from_state(state)


@router.post("/inference/chat", response_model=ChatCompletionResponse)
async def proxy_chat_completion(request: ChatCompletionRequest) -> ChatCompletionResponse:
    logger.info(
        "proxying inference request messages=%d model=%r", len(request.messages), request.model
    )
    client = InferenceClient(InferenceConfig.from_settings())
    return await client.chat(request)
