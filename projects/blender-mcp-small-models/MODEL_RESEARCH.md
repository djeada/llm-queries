# Other small models for an 8 GB GPU: research notes

> **Status:** experimental

Collected from web searches on 2026-12-01. **None of these models were run for this project.** Most sources are
third-party blogs and vendor claims, and several disagree with each other; treat this as a shortlist to test, not as a
result. Test candidates with [`scripts/chat.py`](scripts/chat.py) and
[`scripts/run_sweep.sh`](scripts/run_sweep.sh), and compare against the numbers in [REPORT.md](REPORT.md).

## Shortlist

| Model | Ollama size (reported) | Why it is on the list | Concern |
| --- | --- | --- | --- |
| `qwen3.5:4b` | about 3.4 GB | Part of the Qwen3.5 small series (0.8B, 2B, 4B, 9B) released in March 2026; tool-calling reportedly improved after chat-template fixes; reasoning is off by default on the small models | Newer than the local Ollama may handle; no tool-calling result of its own was found |
| `qwen3.5:9b` | about 6.6 GB | Described as the best pick for 8 GB cards in several guides; vendor-reported 66.1 on BFCL-V4 and 79.1 on TAU2-Bench | Close to the 8 GB limit once the context cache is added; Ollama moves layers to the CPU when it does not fit, which slows it a lot |
| `gemma4:e4b` | about 9.6 GB download (4.5B effective parameters) | Google lists native structured tool use | Likely larger than 8 GB of VRAM in practice; sources disagree on memory (4.5 GB weights at Q4_0 up to 6 to 8 GB in use) |
| `gemma4:e2b` | about 7.2 GB download | Smaller sibling | One guide says E4B is better for tool-calling accuracy and E2B is for speed |

Not recommended by the sources found: LFM3 (its maker says it is not for multi-step agentic work), 0.8B and 2B
models for the same reason, and Llama 3.1 8B (widely used, but no tool-calling evidence was found).

## What could not be confirmed

- No current ranking of 4B to 9B models on function calling was found. The Berkeley Function-Calling Leaderboard is
  the usual reference; its current version is V4, and Epoch AI's review (September 2026) rated the benchmark
  "Flawed", citing uneven compute budgets and scaffolds tuned for only some models.
- Ollama tag names and sizes were reported inconsistently by different blogs. Check `ollama show <model>` and
  `ollama ps` after pulling; `ollama ps` should show 100% GPU for the context size you use.
- One source claims plain `ollama run qwen3.5` pulls the 9B model.

## How to evaluate a candidate here

1. `ollama pull <model>` and confirm the size with `ollama list`.
2. `python3 scripts/chat.py -m <model> "Create a cube named Gift and give it a red material."`
3. `./scripts/run_sweep.sh <model>` for the five scored tasks, then add the result file to `results/`.
4. Check `ollama ps` while it runs: a CPU/GPU split means the model plus the 16k context is too large for the card.

## Sources

- [Best Local LLM for 8GB RAM (2026): Qwen3.5 4B, Not 9B](https://openclawdc.com/blog/best-local-llms-8gb-ram/)
- [Best Local LLMs for 8GB VRAM: Real Hardware Benchmarks (2026)](https://localllm.in/blog/best-local-llms-8gb-vram-2025)
- [Qwen 3.5 Small Models: The 9B Beats Last-Gen 30B](https://insiderllm.com/guides/qwen-3-5-small-models-9b-beats-30b/)
- [Qwen3.5 9B, 4B, 2B, and 0.8B GPU requirements (The Kaitchup)](https://kaitchup.substack.com/p/qwen35-9b-4b-2b-and-08b-gpu-requirements)
- [Unsloth Qwen3.5 guide](https://unsloth.ai/docs/models/qwen3.5)
- [Running Gemma 4 locally with Ollama: all four model sizes compared](https://botmonster.com/ai/run-gemma-4-locally-ollama-all-model-sizes-compared/)
- [How much VRAM for Gemma 4, every variant explained](https://dev.to/thurmon_demich/how-much-vram-for-gemma-4-every-variant-explained-3p8k)
- [Berkeley Function-Calling Leaderboard](https://gorilla.cs.berkeley.edu/leaderboard.html)
- [Epoch AI: BFCL review](https://epoch.ai/benchmarks/berkeley-function-calling-leaderboard/review)
