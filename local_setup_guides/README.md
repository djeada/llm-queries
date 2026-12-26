# Local Setup Guides

Current, reproducible setup instructions for local model runtimes and
coding-agent workflows. Benchmarks and MCP tests live in
[`evaluations/`](../evaluations/); superseded setup notes live in
[`snapshots/`](../snapshots/).

Before installing anything, [compare local and hosted inference](../blog/comparisons/local-or-hosted.md)
on one task, including the cost of reviewing the output.

## Current guides

| Guide | Purpose | Last verified |
| --- | --- | --- |
| [Running Models Locally](local_models_intro.md) | Start here: what models, quants, runtimes and harnesses are, how to choose a file that fits, and how to run it with enough context | 2026-12-24 |
| [Local Models with Coding Agents](local-coding-agents.md) | What a harness does, how much it matters, and how to connect one to a local model | 2026-12-24 |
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
