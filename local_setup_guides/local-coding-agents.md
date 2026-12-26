# Local Models with Coding Agents

> **Freshness:** version-sensitive · **Last verified:** 2026-12-24  
> Commands were checked against the tools' own documentation on that date, not
> run on every platform. The benchmark figures are published ones, with their
> source.

A coding agent has two halves: a model that writes text, and a *harness* that
acts on it. This guide explains the harness, shows how much it matters, and
connects one to a model on your own machine. If words like *runtime*, *quant* or
*context* are new to you, start with
[Running Models Locally](local_models_intro.md).

## 1. What a harness does

A model reads text and writes text. It cannot open a file or run a test. The
program around it does that:

![The agent loop: the harness sends the task and a list of tools to the model, the model asks for one tool, the harness runs it and sends the result back, until the model answers without asking for a tool](images/agent-loop.png)

One small job, step by step:

```text
you      -> harness   Fix the failing test in test_cart.py
harness  -> model     your task + project rules + a list of tools
model    -> harness   run_command("pytest test_cart.py")
harness  -> model     1 failed: the total ignores the discount
model    -> harness   edit_file("cart.py", ...)
harness  -> model     done
model    -> harness   run_command("pytest test_cart.py")
harness  -> model     3 passed
model    -> harness   "Fixed: the discount is now applied before tax."
```

The last message asks for no tool, so the loop ends. **That loop is the agent.**
An agent is not a special kind of model but a model used in a loop with tools.

The harness also decides what goes into the context, which tools exist, what
needs your permission, and when to stop. Anthropic describes its own product in
the same way: Claude Code is
[the layer around the model](https://code.claude.com/docs/en/how-claude-code-works)
that provides the tools and manages the context.

## 2. How much the harness matters

The [Harness Leaderboard](https://huggingface.co/spaces/harness-hub/harness-leaderboard)
runs the same open models in 25 harnesses, on the same 195 coding tasks with three
attempts each (version 0.1.22, read on 2026-12-24):

![Share of tasks solved by Qwen4-35B-A3B in 25 harnesses, from 48 to 62 percent, and by seven models in one harness, from 24 to 73 percent](images/harness-scores.png)

- **Same model, different harness:** Qwen4-35B-A3B solved between 48% (Mistral
  Vibe) and 62% (Claude Code) of the tasks.
- **Same harness, different model:** in Claude Code the results ranged from 24%
  (Flint) to 73% (NemoChonk-Nano).

So the model matters most, and the harness still makes a visible difference.
Two cautions before you pick a winner:

- Most harnesses lie close together. The likely ranges are about seven points
  wide in each direction, so neighbours in the list may simply have swapped
  places by chance.
- The test used 8-bit weights on servers. It does not show how a 4-bit file on
  your own machine does.

An older study agrees on the order. The
[Terminal-Bench 2.0 paper](https://arxiv.org/abs/2601.11868) finds that the choice
of model usually matters more than the choice of agent, yet the same GPT-5
solved 34% of its tasks in one harness and 50% in another.

A small test from this repository points the same way. In the
[Blender project](../projects/blender-mcp-small-models/README.md), small models
failed when most tools were hidden behind a search step, and finished the same
tasks when 48 tools were listed directly.

**In practice:** when somebody says that a model is bad at coding, ask which
harness it ran in.

## 3. Choose a harness

| Harness | From | Good to know |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/overview) | Anthropic | Made for Claude models; also works with any address that speaks Anthropic's API |
| [Codex CLI](https://developers.openai.com/codex/cli/) | OpenAI | `codex --oss` uses a local model |
| [OpenCode](https://opencode.ai/) | Open source | Made to work with many providers |
| [Hermes Agent](https://hermesagent.com/docs/) | Nous Research, open source | A personal assistant with memory, skills and chat apps rather than only a coding tool; can [run local models itself](https://hermesagent.com/docs/user-guide/local-models) |

There are many more, among them Cline, Goose, Pi, Qwen Code and Copilot CLI.

If you are starting out, use the harness you already know from a cloud model and
change only the model. When something breaks, you then know which half to
suspect.

## 4. Connect it to your model

### With one command

[`ollama launch`](https://docs.ollama.com/integrations/index) sets up the
harness, asks for a model and starts it:

```bash
ollama launch                                  # choose from a menu
ollama launch claude --model <model:tag>       # or name both
ollama launch opencode --model <model:tag>
ollama launch codex --config                   # set up, but do not start
ollama launch codex --restore                  # undo the setup
```

Unsloth's app has the same idea:
[`unsloth start claude`](https://unsloth.ai/docs/integrations/unsloth-start).

### By hand

A harness only needs to know an address. Every runtime below answers in the
OpenAI style and in the Anthropic style:

| Runtime | Address |
| --- | --- |
| [Ollama](https://docs.ollama.com/api/anthropic-compatibility) | `http://localhost:11434` |
| [LM Studio](https://lmstudio.ai/docs/developer/anthropic-compat) | `http://localhost:1234` |
| [llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) (`llama serve`) | `http://localhost:9931` |

Harnesses that expect the OpenAI style usually want `/v1` at the end. Claude
Code takes the address without it:

```bash
ANTHROPIC_BASE_URL=http://localhost:11434 \
ANTHROPIC_AUTH_TOKEN=ollama \
ANTHROPIC_API_KEY="" \
claude --model <model:tag>
```

Written in front of the command like this, the settings apply to this one start
and your normal setup stays as it is.

## 5. Give it enough context

Agents need far more context than a chat, because the tool list, your project's
rules, every file and every test result all go into it. Ollama asks for
[at least 64,000 tokens](https://docs.ollama.com/context-length), but starts with
4,000 on graphics cards below 24 GiB:

```bash
OLLAMA_CONTEXT_LENGTH=64000 ollama serve
ollama ps    # check the CONTEXT and PROCESSOR columns
```

If the model no longer fits on the graphics card, take a smaller quant or a
smaller model before you cut the context.

## 6. Choose a model that can do this job

- **It must support tool calls.** Ollama lists such models under
  [tools](https://ollama.com/search?c=tools).
- **Do not compress it too far.** Stay at 4 bits or more. Hermes Agent
  [never offers smaller files](https://hermesagent.com/docs/user-guide/local-models),
  and Unsloth reports that tool calls
  [break down in its smallest ones](https://unsloth.ai/docs/basics/dynamic-3.0-ggufs).
- **Leave thinking on.** Qwen notes for
  [Qwen4](https://huggingface.co/Qwen/Qwen4-35B-A3B) that less thinking does not
  always finish an agent task sooner, because it can cause failures and retries.
- **Use the sampling settings from the model page** if your runtime does not set
  them for you.

## 7. Add tools with care

[MCP](https://modelcontextprotocol.io/docs/getting-started/intro) is an open
standard for connecting tools to AI programs. A tool written once works in every
harness that supports it, which is why its makers compare it to USB-C.

Every connected tool takes up context, whether it is used or not. With a small
local model, connect only what the task needs, and give it short, concrete jobs.
In the Blender project, `qwen3:4b` was reliable up to six or seven tool calls per
request and started over beyond about ten.

## 8. Keep permissions explicit

The model can ask for anything. The harness, and you, decide what happens. Keep
the permission prompts on until you trust the setup, and work in a Git
repository so that every change can be undone.

When you publish a result, state the boundary, because a model that may run
tests is not comparable with one that only writes text:

```text
filesystem: read / write?
shell: enabled?
network: enabled?
git: enabled?
browser: enabled?
approval prompts: enabled?
```

## 9. When it goes wrong

| What you see | Check first |
| --- | --- |
| It forgets the task or ignores files it has just read | Context length (`ollama ps`); 4,000 is far too little |
| It prints JSON instead of using a tool | Whether the model supports tool calls; then update the runtime |
| It repeats the same step for ever | A quant that is too small, or missing sampling settings |
| It is very slow | Whether part of the model runs on the CPU (`ollama ps`) |
| It works in a chat but not as an agent | Try the same model in a second harness, then a cloud model in the same harness |

The last row is the most useful test: change one half at a time.

## 10. Compare setups fairly

Pin the model with `--model <model:tag>` and write down:

- versions of the runtime and the harness
- exact model tag and quant
- context length
- repository commit and task prompt
- allowed tools and permissions
- time taken and outcome

Use work that can be checked rather than "write a good function":

- fix a failing test
- implement an issue with acceptance criteria
- refactor while the tests keep passing
- find and explain a regression
- update documentation and links

[`evaluations/`](../evaluations/) and the
[coding-agent benchmark](../projects/coding-agent-benchmark/README.md) in this
repository have tasks of this kind.

## Maintenance rule

Prefer each tool's official setup path over workarounds. When a product changes,
move the old workflow to [`snapshots/`](../snapshots/) instead of keeping both.
