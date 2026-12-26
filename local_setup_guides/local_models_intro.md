# Running Models Locally

> **Freshness:** version-sensitive · **Last verified:** 2026-12-24  
> Commands, default values and file sizes were checked against the tools' own
> documentation and model pages on that date. Nothing was benchmarked for this
> guide.

This guide is for people who know computers but are new to language models. The
first half explains the pieces and their names. The second half puts them
together: a model that runs on your machine, with enough context, connected to
something useful.

In a hurry? Look at [the whole picture](#the-whole-picture), then go to
[step 5](#5-run-a-first-model).

## The whole picture

![Map of a local setup: you talk to a harness, the harness talks to an API address, behind it is either a cloud or a runtime on your machine, and the runtime loads a model file that comes from Hugging Face](images/llm-map.png)

Five pieces are involved. Each has one job, and each can be replaced without
touching the others.

| Piece | Its job | Examples |
| --- | --- | --- |
| **Harness** | Gives the model tools, carries out what it asks for, keeps the conversation | Claude Code, Codex, OpenCode, Hermes Agent |
| **API address** | Takes text in, gives text back | `http://localhost:11434` |
| **Runtime** | Loads the model file and does the calculations | Ollama, LM Studio, llama.cpp, vLLM |
| **Model file** | One model in one format and one compression | `Qwen3.8-27B-UD-Q4_K_M.gguf` |
| **Model** | The trained numbers themselves | Qwen, Gemma, gpt-oss, Hermes 4.3 |

[Hugging Face](https://huggingface.co/) is the site where the files are
published. [Unsloth](https://unsloth.ai/docs) is one of the groups that
compress them.

Most confusion comes from comparing names that sit on different floors. "Is
Ollama better than Qwen?" has no answer, because one runs the other. So ask of
every new name: **is it a model, a file, a runtime or a harness?**

## 1. What a model is

**It predicts the next piece of text.** You give it text, and it returns the
next *token*: a word or part of a word. That token is added to the text and the
model is asked again, until the answer is complete.

**It consists of numbers.** They are called *weights* or *parameters*; `27B` in
a name means 27 billion of them. Training sets them, and using the model does
not change them. A downloaded model is therefore not a program but a very large
read-only file.

**It does not remember you.** What it seems to remember is sent to it again with
every message: the instructions, the files, the whole conversation so far. All
of that is the *context*. Its maximum length, counted in tokens, is the *context
window*. Whatever is not in the context, the model can only guess from its
training.

If you program: the weights are ROM, the context is RAM.

**It is open or closed.** *Closed* models run only on their maker's servers.
*Open-weight* models can be downloaded, and this guide is about those. Running
one yourself keeps your data at home, works offline, has no price per request,
and nobody can switch it off. In return the hardware is your problem, and the
strongest open models are too large for a normal PC.

## 2. How to read a model name

![The name unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL taken apart into uploader, family, total size, active size, file format and compression](images/model-name.png)

| Part | Meaning |
| --- | --- |
| `unsloth/` | Who uploaded it, which is not always who trained it |
| `Qwen4` | Family and version |
| `35B` | 35 billion parameters in total |
| `A3B` | About 3 billion of them are used for each token |
| `GGUF` | The file format of llama.cpp, Ollama and LM Studio |
| `UD-Q4_K_XL` | How strongly it was compressed (next section) |

`A3B` marks a *mixture of experts*: a model made of many parts, of which only a
few work on any one token. **Memory follows the first number, speed the second.**

Other parts you will meet:

- `-it` or `-Instruct`: trained to follow instructions. This is the version you
  want; some families leave the ending out.
- `-Base`: the model before that training. It continues text instead of
  answering.
- `mmproj`: an extra file that lets the model see pictures.
- `MTP`, `draft`: helpers that make generation faster.
- `MLX`, `FP8`, `NVFP4`: formats for Apple chips and for graphics-card servers,
  not for GGUF programs.

Read the model page before you download, above all the licence. Being able to
download a model does not mean you may use it for everything, and licences differ
even within one family: [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)
is under Apache 2.0, while the larger Qwen3.8-Flash-Next has Qwen's own licence.

## 3. Which quant to choose

Models are normally published with 16 bits, or two bytes, per number. 27 billion
numbers then take 54 GB, more than any consumer graphics card holds.

*Quantization* rounds those numbers to fewer bits, and the result is called a
*quant*. It works like saving a photo as JPEG: the file shrinks a lot, and a
little detail is lost.

```text
size in GB ≈ billions of parameters × bits per number ÷ 8
```

The real files of one model,
[Qwen3.8-27B](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF):

![Bars to scale for Qwen3.8-27B: 55 GB at 16 bits, 29 at 8, 17 at 4 and 10 at 2](images/quant-sizes.png)

| File | Bits, nominally | Size | Share of the original |
| --- | ---: | ---: | ---: |
| `BF16` | 16 | 54.7 GB | 100% |
| `Q8_0` | 8 | 29.1 GB | 53% |
| `UD-Q6_K` | 6 | 22.0 GB | 40% |
| `UD-Q5_K_M` | 5 | 19.9 GB | 36% |
| **`UD-Q4_K_M`** | 4 | 16.6 GB | 30% |
| `UD-Q3_K_XL` | 3 | 13.2 GB | 24% |
| `UD-Q2_K_XL` | 2 | 10.0 GB | 18% |
| `UD-IQ1_S` | 1 | 6.2 GB | 11% |

The files are larger than the formula says because the sensitive parts of a
model keep more bits. `Q4_K_M` averages almost 5. The letters at the end (`S`,
`M`, `L`, `XL`) say how generous that mix is, and `UD-` marks Unsloth's own way of
choosing it.

How to choose:

1. **Start with `Q4_K_M`.** It is the usual compromise and what
   [Ollama picks by default](https://huggingface.co/docs/hub/ollama) from a
   Hugging Face repository.
2. **If memory is left, go up** to Q5, Q6 or Q8.
3. **Go below 3 bits only if nothing else fits.** Damage grows quickly at the
   end. For Qwen3.8-27B, Unsloth writes that
   [1-bit files should not be used for agents](https://unsloth.ai/docs/basics/dynamic-3.0-ggufs):
   they loop and fail to call tools, even though they still answer simple
   questions.
4. **If the maker offers a QAT version, try it first.** It was trained with the
   rounding in mind, as Google did for Gemma 4.

## 4. Will it fit?

Three things share the memory of your graphics card: the model file, the
context, and some working space. As a rule of thumb, pick a file that is a few
gigabytes smaller than that memory. Trust the file size on the model page more
than the parameter count.

- **If it does not fit completely**, the runtime keeps part of the model in
  normal RAM and lets the processor help. That works, but it is slower.
- **A mixture-of-experts model suffers less from this**, because most of its
  numbers are idle at any moment. llama.cpp can keep them in RAM on purpose
  (`--n-cpu-moe`).
- **Macs with Apple chips** and some mini PCs have one memory for everything, so
  larger models fit, though a graphics card is usually faster.

Which models currently suit which memory size changes monthly. The
[December 2026 snapshot](../snapshots/local-models/state-of-local-llms-2026-12.md#what-to-run-by-memory-tier)
has a dated table.

## 5. Run a first model

### Choose a runtime

| Runtime | Choose it if | Default address |
| --- | --- | --- |
| [Ollama](https://docs.ollama.com/) | You want one command, and easy connections to agents | `localhost:11434` |
| [LM Studio](https://lmstudio.ai/docs/app) | You prefer an app where you browse and click | `localhost:1234` |
| [Llama](https://llama.app/) | You want the small Mac and Windows app of the llama.cpp team, with nothing to set up | `localhost:9931` |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | You want every setting, and new models early | `localhost:9931` |
| [vLLM](https://docs.vllm.ai/) | You serve many users from a server | see its docs |

They are more alike than they look. llama.cpp is the engine inside several of
them, and Ollama, LM Studio and llama.cpp all answer requests in both the OpenAI
and the Anthropic style. That is why the program on top does not need to know
which one is running.

The steps below use Ollama because it needs the fewest.

### Start a model with Ollama

```bash
curl -fsSL https://ollama.com/install.sh | sh   # Linux; Mac and Windows: ollama.com/download
ollama run <model:tag>
```

Pick the model from the [library](https://ollama.com/search). Its page shows the
size of every tag, so compare that with your memory first. Tags ending in
`:cloud` run on Ollama's servers, not on your machine.

You can also start a file straight from Hugging Face:

```bash
ollama run hf.co/unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_M
```

Ollama refuses models that are split into several files, as the Qwen4 GGUF is.
llama.cpp takes those too:

```bash
curl -LsSf https://llama.app/install.sh | sh
llama serve -hf <user>/<repository>:<quant>
```

Older instructions say `llama-server` and port 8080. The program is the same.

### Talk to it from your own code

```bash
curl http://localhost:11434/api/chat \
  -d '{
    "model": "<model:tag>",
    "messages": [
      {"role": "user", "content": "Explain the difference between RAM and VRAM."}
    ]
  }'
```

Always name the model explicitly instead of relying on a default.

## 6. Check the context length

This is the most common reason why a good model seems stupid.

A model may support a million tokens, but the runtime decides how many it
really gets, because context costs memory. Ollama goes
[by your graphics memory](https://docs.ollama.com/context-length):

| Graphics memory | Context by default |
| --- | ---: |
| below 24 GiB | 4,000 tokens |
| 24 to 48 GiB | 32,000 tokens |
| 48 GiB or more | 256,000 tokens |

![Bars to scale: 4,000 tokens by default, 7,700 tokens for a first prompt with 48 tools, 64,000 tokens recommended for agents](images/context-sizes.png)

4,000 tokens are enough for a short chat. They are not enough for an agent: in
this repository's [Blender project](../projects/blender-mcp-small-models/README.md)
the very first prompt, with 48 tools listed, was already about 7,700 tokens long.
Ollama recommends at least 64,000 for agents:

```bash
OLLAMA_CONTEXT_LENGTH=64000 ollama serve
ollama ps    # shows the context in use, and how much runs on the GPU
```

If `ollama ps` now reports part of the model on the CPU, the longer context has
pushed it out of graphics memory. Take a smaller quant or a smaller model rather
than a shorter context.

llama.cpp starts from the model's full length and shrinks it until everything
fits, if necessary down to 4,096. Pass `-c 65536` to insist on a length.

## 7. Connect it to a harness

So far you have a chat. To let the model read files, run commands or use other
programs, it needs a harness:

```bash
ollama launch claude --model <model:tag>
```

[Local Models with Coding Agents](local-coding-agents.md) explains what a harness
does, how much it matters, and how to connect one to any runtime.

## 8. Change the model itself

*Fine-tuning* trains a finished model a little further on your own examples.
Usually the original numbers stay frozen and only a small extra file is trained,
which is applied on top like a patch. That file is a *LoRA*.

This is the other half of what Unsloth does. Its
[library and app](https://github.com/unslothai/unsloth) make the training fit on
one graphics card or a free online notebook.

It is rarely the first step. Go in this order:

1. **Say it better.** Give clearer instructions and one good example.
2. **Give it the material.** Put the documents into the context, or let the
   harness search them.
3. **Fine-tune** when you need the same tone, format or narrow task every time
   and have good examples of it.

Training can also add knowledge, and
[Unsloth argues for combining both](https://unsloth.ai/docs/get-started/fine-tuning-for-beginners/faq-+-is-fine-tuning-right-for-me).
But facts in the context are easier to update and to check.

## Names that mean more than one thing

| Name | Can mean |
| --- | --- |
| **Hermes** | [Hermes 4.3](https://huggingface.co/NousResearch/Hermes-4.3-36B), a model that Nous Research trained from an open ByteDance model, or [Hermes Agent](https://hermesagent.com/docs/), a harness that works with any model |
| **Unsloth** | Compressed model files, a training library, or a desktop app that runs models |
| **Ollama** | The runtime on your machine, or the company's cloud models |
| **LM Studio** | The runtime, or Bionic, the agent built into it |
| **Llama** | Meta's model family, or the app of the llama.cpp team |
| **Claude** | The model; *Claude Code* is the harness |

Products grow across several floors. The floors stay the same.

## Before you compare two setups

A result without its setup cannot be repeated. Write down:

```text
runtime and version:
model tag and quantization:
context length:
CPU, GPU, graphics memory, RAM:
prompt:
time to first token:
tokens per second:
peak memory:
quality check used:
```

Judge quality with tasks from your own work, not with one chat. The suites in
[`evaluations/`](../evaluations/) are a starting point.

## Keeping up

This guide explains what stays the same. What is new this month belongs in dated
notes, for now the
[December 2026 snapshot](../snapshots/local-models/state-of-local-llms-2026-12.md).
Short definitions are in the [glossary](../docs/glossary.md).
