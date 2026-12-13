# Local Setup Guides

Current, reproducible setup instructions for local model runtimes and
coding-agent workflows. Benchmarks and MCP tests live in
[`evaluations/`](../evaluations/); superseded setup notes live in
[`snapshots/`](../snapshots/).

## Current guides

| Guide | Purpose | Last verified |
| --- | --- | --- |
| [Running Models Locally](local_models_intro.md) | Runtime/model selection, sizing, API use, reproducible benchmarking | 2026-09-27 |
| [Local Models with Coding Agents](local-coding-agents.md) | Ollama `launch` integrations for coding agents | 2026-09-27 |
| [Qwen3.8-Flash-Next](qwen-flash-next.md) | Tested RTX 5060 setup: llama.cpp CUDA, verified downloads, CPU offloading, and systemd services | 2026-10-03 |

## Experimental guides

| Guide | Purpose | Source verification |
| --- | --- | --- |
| [Image-to-3D assets](image-to-3d-assets.md) | TripoSR baseline, optional FLUX/Qwen/Hunyuan/MIA setup, and controlled asset experiments; full GPU pipeline not yet tested | 2026-10-06 |

## What belongs here

A guide should contain commands a reader can run today and identify:

- supported operating systems
- runtime/tool versions when material
- exact commands and verification steps
- reproducibility information
- links to primary documentation
- a real `Last verified` date

When a guide describes a setup that is no longer the recommended path, move it
to [`snapshots/`](../snapshots/) instead of rewriting it. Active guides are
version-sensitive: see the [content lifecycle](../docs/content-lifecycle.md)
for review intervals.
