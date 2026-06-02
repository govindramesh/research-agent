# Research Agent

Scaffold for a planner-led research agent focused on arXiv retrieval, background-file writing, hypothesis generation, critique, and human approval.

## Architecture

The repository is organized around the current planner-led runtime:

- `src/research_agent/agents/` contains the planner plus model-backed subagents.
- `src/research_agent/tools/` exposes subagents as planner-callable tools, including file read/write and the human approval gate.
- `src/research_agent/orchestration/` contains the thin workflow wrapper around the planner-led loop.
- `src/research_agent/services/` contains inference and arXiv literature retrieval integrations.
- `src/research_agent/api/` exposes a FastAPI interface for running workflows.
- `scripts/` contains local developer entrypoints, including the MLX model server launcher.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev,mlx]
uvicorn research_agent.main:app --reload
```

## Agent Server LLM Provider

Start the API server with the default local MLX-backed inference provider:

```bash
./scripts/run_agent_server.sh
```

The agent server can also use the OpenAI API instead of the local model server:

```bash
OPENAI_API_KEY=sk-... LLM_PROVIDER=openai ./scripts/run_agent_server.sh
```

The provider can be selected with `LLM_PROVIDER` or `RESEARCH_AGENT_INFERENCE_PROVIDER`.
Use `local` for the current MLX setup and `openai` for OpenAI-hosted inference. Override the model with `RESEARCH_AGENT_INFERENCE_MODEL`; local defaults to `mlx-community/Qwen3.5-9B-MLX-4bit`, and OpenAI defaults to `gpt-5.4-mini`.

## Local Model Serving

The scaffold assumes Apple Silicon local inference via `mlx-lm` and uses `mlx_lm.server` as the default model-serving path for the agent stack.

Start the local server with:

```bash
./scripts/run_model_server.sh
```

This launches an OpenAI-compatible local endpoint at `http://127.0.0.1:8080/v1`.

You can then point the research agent services at that base URL or override the model at launch time:

```bash
MLX_MODEL=mlx-community/Qwen3.5-9B-MLX-4bit ./scripts/run_model_server.sh
```

## Running With Logs

Set a log level before starting the API to see the workflow execute step by step:

```bash
export RESEARCH_AGENT_LOG_LEVEL=INFO
uv run uvicorn research_agent.main:app --reload
```

The logs include:

- incoming research requests
- planner tool calls
- file-backed research context handoff
- event emission and planner decisions
- planner inference requests and tool calls
- arXiv retrieval success or errors

## Next Steps

1. Persist workflow state and research context files across API requests.
2. Add an approval endpoint that records human decisions.
3. Persist workflow state and planner transcripts.
4. Improve planner prompt coverage for revision and rejection handling.
