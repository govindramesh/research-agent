# Research Agent

Scaffold for a multi-agent autonomous research generation system focused on literature synthesis, hypothesis generation, critique, and repository planning.

## Architecture

The repository is organized around the system design in [Research Agent Design.md](./Research%20Agent%20Design.md):

- `src/research_agent/agents/` contains stateless agent transforms.
- `src/research_agent/orchestration/` contains the deterministic workflow and shared state handling.
- `src/research_agent/services/` contains literature retrieval, embeddings, vector store, memory, and publication integrations.
- `src/research_agent/repository/` contains repository scaffolding logic for approved hypotheses.
- `src/research_agent/api/` exposes a FastAPI interface for running workflows.
- `configs/` stores application and prompt configuration.
- `scripts/` contains local developer entrypoints, including the MLX model server launcher.
- `experiments/` stores experiment templates and generated specs.
- `tests/` contains unit and integration coverage.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev,mlx]
uvicorn research_agent.main:app --reload
```

## Local Model Serving

The scaffold assumes Apple Silicon local inference via `mlx-lm` and uses `mlx_lm.server` as the default model-serving path for the agent stack.

Start the local server with:

```bash
./scripts/run_llama31_server.sh
```

This launches an OpenAI-compatible local endpoint at `http://127.0.0.1:8080/v1` using the default model repo configured in [configs/app.example.yaml](/Users/govindramesh/GitHub/research-agent/configs/app.example.yaml).

You can then point the research agent services at that base URL or override the model at launch time:

```bash
MLX_MODEL=mlx-community/Meta-Llama-3.1-8B-Instruct-4bit ./scripts/run_llama31_server.sh
```

## Next Steps

1. Implement retrieval adapters for arXiv and Semantic Scholar.
2. Wire an embedding model and vector database backend.
3. Replace placeholder agent logic with structured model calls over the local MLX server.
4. Add persistence for research memory and workflow history.
5. Expand repository generation templates for experiment scaffolds.
