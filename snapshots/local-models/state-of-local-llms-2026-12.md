# State of local LLMs — December 2026 snapshot

> **Status:** historical snapshot  
> **Original topic:** open-weight models, quantization, runtimes, hardware, agents, and generative media for local use  
> **Researched:** 2026-12-13, with [additions from 2026-12-24](#additions-2026-12-24)

This file is a dated record of the local-LLM landscape in December 2026. Model
names, prices, and runtime flags change within weeks, so use it for orientation
and vocabulary, not as a deployment decision. For current procedures see
[Running Models Locally](../../local_setup_guides/local_models_intro.md) and
[Local Models with Coding Agents](../../local_setup_guides/local-coding-agents.md).

## Method and limits

Reddit (r/LocalLLaMA) could not be read: direct requests returned HTTP 403 and
the search tool refuses the domain. **This is not a summary of Reddit
threads.** Community popularity is approximated with Hugging Face download,
like, and trending data, which include mirrors and bots and are only a rough
signal.

Every claim carries an evidence tag:

| Tag | Meaning |
| --- | --- |
| **[P]** | Primary source checked directly: Hugging Face API and model cards, llama.cpp source and PRs, the Ollama blog, Unsloth docs |
| **[S]** | Secondary blog or article. Many look SEO-driven or machine-written and several contradict each other, so they are used only where flagged |
| **[V]** | Vendor or author benchmark, not independently verified |
| **[J]** | Editorial judgment |

Unverified claims are collected in [Open questions](#open-questions).

## The big shifts

1. **Qwen4-35B-A3B (2026-12-03) dominates.** The base repo had about 290k
   downloads and 9k likes within days, Unsloth's GGUF about 28M, and the
   trending GGUF list was mostly Qwen4 derivatives [P].
2. **MoE with small active parameters is the default local shape.** "35B-A3B"
   means 35B total, 3B active: much faster than a dense model of similar
   quality, but all parameters must still be stored.
3. **New architecture tricks.** Qwen4 mixes linear attention (Gated DeltaNet)
   with sparse attention and adds a 20B n-gram embedding table that llama.cpp
   keeps on SSD instead of VRAM [P].
4. **Speculative decoding is mainstream.** MTP (multi-token prediction) ships
   inside models, and llama.cpp supports several draft methods [P].
5. **Quantization diversified:** Unsloth Dynamic quants, research methods such
   as GSQ-RCO, official QAT from Google, ternary builds, and NVFP4.
6. **Frontier open models are out of reach for most people.** DeepSeek V4.1
   (763B total), Kimi K3.1, Mistral Large 4 (1T), and Qwen3.8-2.4T are
   API-only in practice [P for sizes].
7. **Hardware got more expensive** through 2026 because of a DRAM/GDDR
   shortage [S].
8. **Uncensored fine-tunes are a large share of activity.** About ten
   abliterated or "uncensored" Qwen4 variants trended within days of release
   [P].

## Models by lab

Dates are Hugging Face upload dates [P] unless noted.

| Lab | Recent releases | Notes |
| --- | --- | --- |
| **Qwen** | 3.5 (Feb) → 3.6 (Apr) → **3.8** (Aug 5; 27B dense, Apache 2.0) → **3.8-Flash-Next** (Aug 24; ~180B total, Qwen Community License, not Apache) → **Qwen4-35B-A3B** (Dec 3; Apache 2.0) | A new generation every 2–4 months. Qwen3.8-27B remains the 24 GB dense workhorse (about 9M combined downloads) |
| **Google** | **Gemma 4** (~Apr; E2B, E4B, 12B, 26B-A4B, 31B) and official **QAT** builds (late May–June) | The 12B QAT q4_0 GGUF has 1.2M downloads. Apache 2.0 reported [S] |
| **DeepSeek** | V4-Flash-0731, V4-Pro-0813, V4.1-Flash (Sep 10), V4.1-Flash-1017 | MIT, 763B total. Also published EAGLE3/DFlash drafters for Qwen3 and Gemma 4 |
| **Z.ai** | GLM-5 (Feb), 5.1 (Apr), 5.2 (Jun), **5.3 + 5.3-Flash** (Aug 25) | Flash is MIT, 321B total; needs 128–256 GB at 4-bit |
| **Moonshot** | K2.5 (Jan), K3 (Jun), K3.1-Pro (Nov) | Server-class |
| **MiniMax** | M3 (Jun), H3 (Jul; video + audio), M3.1-Flash (Oct; 220B total) | Custom license |
| **Thinking Machines** | Inkling (Jul), Inkling-2-Small (Nov 4; ~594B total), **Inkling-2-Mini** (Nov 20; Apache 2.0) | Mini ships as a ~20 GB NVFP4/MXFP8 checkpoint aimed at DGX Spark or Macs with 32 GB+ |
| **Meta** | **Muse-Glimmer-30B** (Aug 9; Apache 2.0, multimodal) | No new Llama-line LLM seen since June [J] |
| **NVIDIA** | Nemotron 3.5 Lightning (30B-A3B), Bolt-E2B (Nov), draft models for Qwen3.8-27B | |
| **Mistral** | Medium 3.5 128B (Mar 31), Large 4 1T-A52B (Sep 30) | Large 4 is not locally practical |
| **OpenAI** | gpt-oss-20b / 120b (Aug 2025) | No newer open LLM, only safety and privacy models |
| **Others** | Xiaomi MiMo-V2.6 (Sep), inclusionAI Ling-3.2 (Nov–Dec), Baidu ERNIE-5.5-Flash-Preview (Nov), Nanbeige4.3-3B (Dec 8), LFM3-1.7B (Oct), Granite 4.1 (Oct) | Nanbeige reports strong agentic scores for a 3B model [V] |

### Qwen4-35B-A3B in detail [P: model card]

- Apache 2.0, 35B total / 3B active, plus a 20B n-gram embedding and 2B MTP.
- 40 layers in a repeating pattern of three Gated DeltaNet layers to one sparse
  attention layer, with 256 experts (8 routed plus 1 shared).
- Native context of 1,048,576 tokens. The linear-attention design is described
  as sharply reducing cache footprint.
- Vision encoder included. `reasoning_effort` levels: `xhigh`, `high`
  (default), `low`, `off`. The card warns that lower effort does not always
  shorten agentic tasks because it can cause retries.
- Recommended sampling, thinking mode: `temperature=1.0`, `top_p=0.95`,
  `top_k=20`, `min_p=0`. Non-thinking: `temperature=0.7`, `top_p=0.8`,
  `top_k=20`, `presence_penalty=1.5`.
- Benchmark claims are Qwen's own [V]. The model was about ten days old when
  researched, so early runtime and chat-template bugs are likely.

### What to run by memory tier

| Memory | Candidates | Evidence |
| --- | --- | --- |
| ≤ 8 GB | Gemma 4 E4B, Nanbeige4.3-3B | [S] |
| 12–16 GB | Gemma 4 12B, or Qwen4 at 2–3 bits with expert offload | Unsloth suggests UD-IQ2_XXS at 12 GB and UD-Q3_K_XL at 16 GB [V] |
| 24 GB | Qwen4 UD-IQ4_XS, Qwen3.8-27B (Q4–Q6), Gemma 4 31B | [V] / [S] |
| 32–64 GB | Qwen4 UD-Q4_K_XL up to Q8, Inkling-2-Mini | [V] / [P] |
| 128 GB unified | Qwen3.8-Flash-Next (4-bit about 94–120 GB), gpt-oss-120b | [S] |
| 256–512 GB | GLM-5.3-Flash, DeepSeek V4.1-Flash (3–4 bit), MiMo-V2.6-Flash | [S] |

The repository's [Qwen3.8-Flash-Next guide](../../local_setup_guides/qwen-flash-next.md)
covers the large sibling; Qwen4-35B-A3B is a much lighter option in the same
family.

## Why there are so many versions and variants

- **Name decoder.** `-it` / Instruct is chat-tuned; `-Base` is the raw
  pretrain; `A3B` is active parameters; `Flash`, `Pro`, and `Max` are tiers
  from one lab; `-0813` / `-1017` are date-stamped checkpoints (for example
  `DeepSeek-V4-Flash-0731` → `V4.1-Flash-1017`); `-Preview` means not final;
  `mmproj` is the vision projector file; `-Draft`, `eagle3`, and `dflash` are
  speculative-decoding helpers.
- **Format suffixes.** `-GGUF` targets llama.cpp, Ollama, and LM Studio.
  `-FP8`, `-NVFP4`, and `-MLX-4bit` are runtime-specific.
- **Uploaders.** `unsloth`, `lmstudio-community`, `ggml-org`, and others
  publish quants of the same model that differ in method and quality.
- **Uncensored variants** (abliterated, "heretic") remove refusal behavior from
  the weights. They are popular and vary widely in quality.
- **Cadence.** A new architecture needs engine support first. Qwen4 required
  llama.cpp PR #33626, merged 2026-12-03 [P]. One guide says older builds fail
  with "unknown pre-tokenizer type" [S].

## Quantization

- **Memory ≈ parameters × bits ÷ 8**, plus KV cache and overhead. For MoE
  models all parameters are stored, but speed follows the active ones.
- **GGUF is a container, not a method.** It can hold F16 or Q4.
- **K-quants** (Q4_K_M is about 4.9 bits per weight [S]) are the long-standing
  default.
- **I-quants** (IQ2, IQ3, IQ4_XS) save more space but need an importance
  matrix and run slower on CPU [S].
- **Unsloth Dynamic (`UD-`)** chooses precision per layer. For Qwen4 Unsloth
  reports UD-Q4_K_XL at 95.0% against BF16's 95.3%, and UD-IQ1_S at 89.6% on
  its benchmark mix [V]. Its docs advise `min_p=0.01` and
  `presence_penalty=1.5` for the smallest quants, which tend to loop [V].
- **GSQ-RCO** (IST Austria, with arXiv papers) assigns non-uniform bit widths
  under a size budget. Its Qwen4 GGUFs span 2.75–3.5 bits per weight [P: model
  card].
- **QAT (quantization-aware training).** Google trained Gemma 4's `q4_0`
  builds with quantization in the loop, which should beat post-hoc
  quantization [J].
- **Ternary / 1-bit.** Prism ML's Bonsai 2.5 compresses Qwen3.8-27B to 1.76
  bits per weight (5.93 GB against 53.8 GB at FP16) and claims near-FP16 tool
  calling and 90% of FP16 agentic coding [V].
- **FP4 floating point.** MXFP4 and NVFP4 target Blackwell-class GPUs.
  Inkling-2-Mini ships in NVFP4 plus MXFP8 [P].
- **GPU-serving formats.** AWQ and GPTQ suit vLLM-style serving; EXL3
  (ExLlamaV3) targets NVIDIA personal inference [S].
- **MLX 4-bit** is the Apple route. Unsloth reports mean KLD 0.0432 for its
  dynamic MLX build against 0.3356 for a standard conversion [V]. **KLD**
  (KL divergence from the original model) is a better quality metric than
  perplexity alone [J].
- **Rule of thumb.** Q4-class is the sweet spot [J]. The advice that a larger
  model at Q4 beats a smaller one at Q8 is common [S] and plausible.

**MoE expert offload flags**, verified in llama.cpp's server README [P]:
`--cpu-moe`, `--n-cpu-moe N`, and the newer `--moe-cache-mib N` (a GPU cache
for experts kept in system RAM). Unsloth reports roughly 2× decode speed with
the cache, for example 131–138 tok/s against 69–72 on a 24 GB card [V].

## Faster decoding

`--spec-type` in llama.cpp accepts `draft-mtp`, `draft-eagle3`,
`draft-dflash`, `draft-dspark`, several `ngram-*` modes, and others [P].
Unsloth recommends `--spec-type draft-mtp --spec-draft-n-max 2` and reports
that depths 3–4 were slower. Its table shows about 1.3× code decode: RTX 5090
175 → 224 tok/s and M5 Max 91 → 118 tok/s with MTP [V].

## Runtimes and tools

| Tool | Role | Notes |
| --- | --- | --- |
| **llama.cpp** | Engine under most tools | Build b13171 (Dec 11) was current; about 40 prebuilt asset types; built-in web UI [P] |
| **Ollama** | Easiest CLI/API | MLX engine for Apple Silicon; `ollama launch` integrations from Jan 23; Anthropic-API compatibility for Claude Code from Jan 16; per-token cloud pricing Aug 31; raised $88M on Jul 9 [P: blog] |
| **LM Studio** | GUI | One guide reported no Qwen4 build as of Dec 5 [S] |
| **vLLM / SGLang** | Multi-user serving | Not the best fit for one user [S] |
| **MLX / oMLX** | Apple Silicon | One Mac index ranks Qwen4 first partly on oMLX speeds [S] |
| **audio.cpp** | GGUF runtime for TTS, ASR, and voice | 11M downloads [P] |

Defaults matter. One guide reports Ollama's defaults running Qwen4 at about
21 tok/s against 138–177 tok/s tuned [S]; this is a single reported
measurement.

### Starter command for Qwen4 (llama.cpp)

Flags other than `-ot` were verified in llama.cpp's server README [P]. The
`-ot per_layer_token_embd=CPU` part comes from Unsloth's page and was not
verified. Run `llama-server --help` on your build.

```bash
llama-server -hf unsloth/Qwen4-35B-A3B-GGUF:UD-IQ4_XS \
  --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU \
  --n-cpu-moe 20 \
  --spec-type draft-mtp --spec-draft-n-max 2 \
  -c 65536 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0
```

Tune `--n-cpu-moe` to the available VRAM.

## Hardware

Prices are volatile and the sources disagree, so check current retailers.
Capacity decides what fits; bandwidth decides speed.

| Option | Memory / bandwidth | Reported price (date) [S] |
| --- | --- | --- |
| RTX 5090 | 32 GB / 1,792 GB/s | $1,999 MSRP; about $4,300–6,995 street (Sep–Nov) |
| Used RTX 3090 | 24 GB / 936 GB/s | about $1,050–1,264 (Sep); the cheap route for dense models up to ~32B |
| Strix Halo mini PC | 128 GB / 256 GB/s | about $3,450–4,200 |
| DGX Spark | 128 GB / 273 GB/s | $4,699 list; $6,950–7,901 retail (Nov) |
| Mac Studio M5 Max | 128 GB / 614 GB/s | $5,399 (Nov) |

A 128 GB unified-memory box suits large MoE models with small active
parameters. A 24–32 GB GPU suits dense models up to about 30B [J].

## Agents and chat

- **Harnesses used with local models:** OpenCode, Claude Code (through Ollama's
  Anthropic-compatible endpoint), Codex CLI, Cline, Aider, Continue, Qwen
  Code, OpenClaw, and Hermes. Claude Desktop can use Ollama as a gateway
  (Aug 25) [P: Ollama blog].
- **Setup instructions conflict between guides** (install commands, flags,
  package names) [S]; follow each tool's own documentation.
- **Pitfalls:**
  - Agents need roughly 64k context or more.
  - Keep thinking on for agentic work, per Qwen's own card [P].
  - Use the recommended sampling settings.
  - Garbled tool calls usually mean an old runtime or chat template [S].
- **Local versus cloud.** Guides say local agent loops fail more often than
  frontier cloud models, especially on multi-file refactors [S]. No solid
  head-to-head measurement was found.

## Image, video, voice, and music

| Area | Open models | Notes |
| --- | --- | --- |
| **Image** | Qwen-Image-2.1 (Sep; Qwen research license), FLUX.3 klein (Oct; custom FLUX community license), Z-Image (Apache 2.0), Krea-2 (Jun), Ideogram-4.6-dev (Dec 1; non-commercial) | Check each license before commercial use [P] |
| **Video** | LTX-2.5 (Jul 23; video + audio; 3.2M downloads), MiniMax-H3 (Jul 28), Wan2.2 (Apache 2.0; still the ComfyUI baseline) | Wan 3 appears API-only [S] |
| **TTS** | Kokoro-82M (14M downloads), Qwen3-TTS (Jan), fishaudio drama-3 (Oct) | [P] |
| **ASR** | Cohere transcribe 2.0 (Dec 4; nano and GGUF builds), Whisper-large-v3 (3M downloads), Parakeet GGUF | [P] |
| **Music** | ACE-Music V1 Flash (Dec), MiniMax-Music3, Google magenta-realtime-3 | [P] |

## New, still useful, or superseded

The first two groups follow the release timeline [P]. The third is editorial
judgment [J]: "obsolete" has no official definition.

- **New and current:** Qwen4-35B-A3B, Qwen3.8-27B, Gemma 4 with QAT,
  Inkling-2-Mini, Muse-Glimmer-30B, Nemotron 3.5, GLM-5.3-Flash, DeepSeek
  V4.1-Flash. Tooling: llama.cpp MTP and `--moe-cache-mib`, Unsloth UD quants,
  GSQ-RCO, `ollama launch`.
- **Aging but still widely used:** gpt-oss-20b and 120b (16 months old, no
  successor, still 5.5M and 1.8M downloads), Qwen3.5 / 3.6 and
  Qwen3-Coder-Next, Wan2.2, Kokoro, Whisper-v3.
- **Superseded [J]:** Llama 3.x/4, Mixtral and Mistral 7B, Qwen2.5 and
  Qwen3 (2025) and Qwen2.5-Coder, DeepSeek R1 and its distills, Gemma 3,
  SD 1.5 / SDXL, FLUX.1, EXL2 (replaced by EXL3 [S]), and consumer-GPU GPTQ.

## Terminology

Documented terms [P]: total vs. active parameters, A3B, hybrid attention
(Gated DeltaNet plus sparse), n-gram / engram embedding, MTP, draft model,
`UD-`, `mmproj`, reasoning effort, `preserve_thinking`.

Common community vocabulary [J]:

| Term | Meaning |
| --- | --- |
| **t/s** | Tokens per second |
| **pp / tg** | Prompt processing (prefill) speed / token generation (decode) speed |
| **TTFT** | Time to first token |
| **KV cache** | Per-token attention memory that grows with context |
| **Dense vs. MoE** | All parameters used per token vs. a routed subset |
| **Harness** | The agent wrapper around a model (Claude Code, OpenCode, …) |
| **Abliterated / heretic** | Models with refusal behavior removed |
| **imatrix** | Calibration data used for I-quants |
| **Offload** | Splitting layers or experts between GPU and CPU |
| **Unified memory** | CPU and GPU share one pool (Mac, Strix Halo, DGX Spark) |
| **Benchmaxxing** | Tuning a model to look good on benchmarks |

See also the repository [glossary](../../docs/glossary.md).

## Additions, 2026-12-24

The text above is unchanged. These points were added eleven days later, all from
primary sources [P] unless marked.

**New or missing models** (dates are Hugging Face upload dates):

| Model | Date | Licence | Notes |
| --- | --- | --- | --- |
| GLM-5.4 | Dec 1 | custom | 754B; out of reach at home |
| Muse-Glimmer-1.5-30B | Dec 10 | Apache 2.0 | Successor of the 30B in the table above |
| DeepSeek-V4.1-Flash-1214 | Dec 12 | MIT | 763B; newer checkpoint of V4.1-Flash |
| SmolSwarm-9B | Dec 15 | not checked | |
| NemoChonk Nano and Flash (previews) | Dec 16 | custom | Nano is 95B in total, 7B active |
| loyal-6gb | Dec 16 | Apache 2.0 | |
| Nemotron-Labs-Cascade-3-30B-A3B | Dec 18 | not checked | |
| Nemotron-Labs-Dory2.0-4B, Hy4.1-flash | Dec 22 | not checked | |

**Tools:**

- **llama.cpp now has versioned releases** next to its `b…` builds, which settles
  the open question below: [v1.2.0](https://github.com/ggml-org/llama.cpp/releases/tag/v1.2.0)
  is from 2026-12-16. The commands are `llama serve` and `llama cli`, the default
  port is 9931 instead of 8080, and there is a small official app for Mac and
  Windows at [llama.app](https://llama.app/).
- **The llama.cpp team belongs to Hugging Face** since
  [2026-02-20](https://huggingface.co/blog/ggml-joins-hf). The project stays open
  source.
- **Products spread across layers.** LM Studio now leads with
  [Bionic](https://lmstudio.ai/), its own agent. Unsloth has a
  [desktop app](https://github.com/unslothai/unsloth) that runs models as well as
  training them. Hermes Agent
  [downloads and manages llama.cpp itself](https://hermesagent.com/docs/user-guide/local-models)
  and refuses files below 4 bits.
- **Ollama refuses GGUF models that are split into several files**, such as
  Unsloth's Qwen4-35B-A3B, when they are named by their Hugging Face address
  (HTTP 400 when asked on 2026-12-24).

**Harnesses can now be compared.** The
[Harness Leaderboard](https://huggingface.co/spaces/harness-hub/harness-leaderboard)
runs the same open weights in 25 harnesses. Qwen4-35B-A3B solved 48% to 62% of the
tasks depending on the harness; in one harness, different models ranged from 24% to
73%. Its models run with 8-bit weights on servers, so this does not replace the
missing measurement of quantized models at home. Details are in
[Local Models with Coding Agents](../../local_setup_guides/local-coding-agents.md#2-how-much-the-harness-matters).

## Open questions

- Reddit threads were not read, so there are no direct quotes or vote counts.
- No speed or quality numbers were independently benchmarked; all are vendor or
  blog figures.
- Unconfirmed: Wan 3 being API-only, one guide's claim that llama.cpp tags
  releases as `v1.x` (the releases page showed `bNNNNN` builds), and Ollama's
  default-settings slowdown.
- The `-ot per_layer_token_embd=CPU` tensor name was taken from Unsloth's docs
  and not checked against llama.cpp.

## Sources

Primary:

- Hugging Face model cards and API: [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B),
  [GSQ-RCO GGUFs](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF),
  [Inkling-2-Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini),
  [Ternary Bonsai 2.5](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF)
- [Unsloth Qwen4 guide](https://unsloth.ai/docs/models/qwen4)
- [llama.cpp PR #33626](https://github.com/ggml-org/llama.cpp/pull/33626),
  [server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md),
  [releases](https://github.com/ggml-org/llama.cpp/releases)
- [Ollama blog](https://ollama.com/blog)

Secondary (see the evidence key above):

- [Reddit megathread synthesis](https://bigguyonstuff.com/best-local-llm-2026-megathread-synthesis/)
- [LLMCheck, December 2026](https://llmcheck.net/blog/state-of-open-source-local-llms-december-2026/)
- [VDF AI local LLM guide](https://vdf.ai/resources/local-llm/)
- Hardware: [Lucebox](https://www.lucebox.com/best-local-ai-server),
  [Context Studios](https://www.contextstudios.ai/blog/local-ai-hardware-guide-2026),
  [Presenc](https://presenc.ai/research/local-llm-hardware-landscape-2026)
- Agents: [Qwen4 with Claude Code](https://freakyjolly.com/qwen4-35b-a3b-claude-code-local/),
  [InsiderLLM](https://insiderllm.com/guides/local-alternatives-claude-code-2026/)
- Formats and media: [GGUF quant names](https://openclawdc.com/blog/gguf-quant-names-explained/),
  [model formats](https://insiderllm.com/guides/model-formats-explained-gguf-gptq-awq-exl2/),
  [local video generation](https://insiderllm.com/guides/local-ai-video-generation/)
