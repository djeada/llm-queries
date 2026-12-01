#!/bin/bash
# Run the five basic tasks on several installed Ollama models, one result file each.
# Needs BLENDER_MCP_REPO and a running throwaway Blender (start_blender.sh).
#   ./run_sweep.sh                     qwen3:4b qwen3:8b qwen2.5:7b
#   ./run_sweep.sh llama3.1:8b         your own list
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
models=("$@"); [ ${#models[@]} -gt 0 ] || models=(qwen3:4b qwen3:8b qwen2.5:7b)
mkdir -p "$here/../results"
for m in "${models[@]}"; do
  echo "##### $m"
  python3 "$here/run_benchmark.py" --model "$m" --budgets 16384 --max-turns 8 \
    --tasks two-shapes,red-cube,basic-prop,add-light,export \
    --json "$here/../results/$(echo "$m" | tr ':/' '--')__direct48__v2__$(date +%Y%m%d).json"
done
