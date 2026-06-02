#!/usr/bin/env bash

set -euo pipefail

AGENT_HOST="${AGENT_HOST:-127.0.0.1}"
AGENT_PORT="${AGENT_PORT:-8000}"
LLM_PROVIDER="${LLM_PROVIDER:-${RESEARCH_AGENT_INFERENCE_PROVIDER:-local}}"

export RESEARCH_AGENT_INFERENCE_PROVIDER="$LLM_PROVIDER"

case "$LLM_PROVIDER" in
  local|mlx|mlx_lm|mlx_lm_server)
    export RESEARCH_AGENT_INFERENCE_PROVIDER="local"
    export RESEARCH_AGENT_INFERENCE_BASE_URL="${RESEARCH_AGENT_INFERENCE_BASE_URL:-http://127.0.0.1:8080/v1}"
    export RESEARCH_AGENT_INFERENCE_MODEL="${RESEARCH_AGENT_INFERENCE_MODEL:-mlx-community/Qwen3.5-9B-MLX-4bit}"
    ;;
  openai)
    if [[ -z "${OPENAI_API_KEY:-}" ]]; then
      echo "OPENAI_API_KEY is required when LLM_PROVIDER=openai." >&2
      exit 1
    fi
    export RESEARCH_AGENT_INFERENCE_MODEL="${RESEARCH_AGENT_INFERENCE_MODEL:-gpt-5.4-mini}"
    export RESEARCH_AGENT_OPENAI_BASE_URL="${RESEARCH_AGENT_OPENAI_BASE_URL:-https://api.openai.com/v1}"
    ;;
  *)
    echo "Unsupported LLM_PROVIDER '$LLM_PROVIDER'. Use 'local' or 'openai'." >&2
    exit 1
    ;;
esac

exec uvicorn research_agent.main:app --host "$AGENT_HOST" --port "$AGENT_PORT"
