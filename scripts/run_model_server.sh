#!/usr/bin/env bash

set -euo pipefail

MLX_MODEL="${MLX_MODEL:-mlx-community/Qwen3.5-9B-MLX-4bit}"
MLX_HOST="${MLX_HOST:-127.0.0.1}"
MLX_PORT="${MLX_PORT:-8080}"

exec mlx_lm.server \
  --model "$MLX_MODEL" \
  --host "$MLX_HOST" \
  --port "$MLX_PORT"
