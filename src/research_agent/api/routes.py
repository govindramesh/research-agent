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


@router.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/research", response_model=ResearchResponse)
async def run_research(request: ResearchRequest) -> ResearchResponse:
    workflow = ResearchWorkflow()
    state = workflow.run(ResearchState(topic=request.topic, constraints=request.constraints))
    return ResearchResponse.from_state(state)


@router.post("/inference/chat", response_model=ChatCompletionResponse)
async def proxy_chat_completion(request: ChatCompletionRequest) -> ChatCompletionResponse:
    client = InferenceClient(InferenceConfig())
    return await client.chat(request)
