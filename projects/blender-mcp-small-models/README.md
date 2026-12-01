# Blender MCP with small local models

> **Status:** experimental

Drive Blender through the [blender-mcp-server](https://github.com/djeada/blender-mcp-server) with a small model
running locally in Ollama, and measure what actually works. The target is modest: a model that finishes a handful of
simple, concrete tasks (create objects, move them, assign materials, add lights, render, export) reliably and
fast enough to demonstrate, on a single 8 GB GPU.

Quality is judged by the **Blender scene**, not by what the model says: each task has checks that run inside Blender
afterwards.

## What was found

Short version; the numbers and caveats are in [REPORT.md](REPORT.md).

- **List the tools directly.** The server's default `compact` profile hides most tools behind search and invoke
  calls. Small models fail at that step (invented action names, early stopping). Advertising the everyday tool groups
  instead (48 tools, about 7.7k prompt tokens, no search tools, no Python) made the same models finish tasks.
- **`qwen3:4b` (2.5 GB) passed all six tasks** it was run on, with thinking off. `qwen3:8b` also passed all five it
  was run on, more slowly. `qwen2.5:7b` is the fastest but loops on some tasks. `qwen2.5:3b` is unreliable.
- **A short, explicit system prompt matters.** Without it, models repeated whole sequences or dropped details such as
  a color.
- **Keep each prompt to about six tool calls.** Longer prompts made the models start over and create duplicates.
  Building a scene in several short prompts worked; see [the snowman prompts](../../prompts/blender/snowman_small_model.md).
- Models that fit an 8 GB card but were **not tested** are listed with sources in [MODEL_RESEARCH.md](MODEL_RESEARCH.md).

![Snowman built by qwen3:4b through the MCP server](images/snowman-final-1280.png)

*Built by `qwen3:4b` from six short prompts, in about four minutes of model time. Eyes, nose and scarf are
primitives with colored materials.*

## Small prompts, and where small models start to fail

Each prompt below was run with the 48 directly listed tools and the v2 system prompt (qwen2.5:3b was only run with
the shorter v1 prompt). A tick means every scene check passed. "Calls" is how many tool calls the task needs when the
model does exactly what is asked. Details and failure descriptions are in [REPORT.md](REPORT.md).

| Prompt | Calls | qwen2.5:3b | qwen2.5:7b | **qwen3:4b** | qwen3:8b |
| --- | ---: | :---: | :---: | :---: | :---: |
| `Add a point light named Lamp at location (0, 0, 4).` | 1 | no | yes | yes | yes |
| `Create a cube named Parcel and export the scene as a GLB file to <path>` | 2 | yes | yes | yes | yes |
| `Create a cube named Gift and give it a red material.` | 3 | no | yes | yes | yes |
| `Create a cube named Box and a sphere named Ball, then move Ball up by 2 units on the Z axis.` | 3 | yes | **no** (repeats the work) | yes | yes |
| `Create a cylinder named Pillar, move it to x=3, and scale it to be twice as tall.` | 3 | not run | not run | yes | not run |
| `Create a cube named Crate, give it a bevel modifier, then create a brown material and assign it to Crate.` | 4 to 5 | no | yes (after 1 error) | yes | yes |

Reading the table:

- **Everything with one to three plain steps** worked for the three larger models, except that `qwen2.5:7b` tends to
  run a two-object prompt twice. `qwen2.5:3b` drops details (the color) and failed three of the five prompts it was run on.
- **Four to five steps** still worked for the three larger models; `qwen2.5:7b` made one tool call error on the way.
- All results come from single deterministic runs. A "no" means it failed once under these settings, not always.

Longer prompts, `qwen3:4b` only (the best of the models tested):

| Prompt | Calls | Result |
| --- | ---: | --- |
| Snowman body: one material, three spheres, three assignments (prompt 1 below) | 7 | Worked in 3 runs. 2 were clean; 1 repeated part of the sequence and left duplicate objects |
| Eyes and nose together: two materials, three objects, two assignments, one rotation | more than 10 | **Started over twice**, leaving duplicate eyes and noses |
| Whole snowman in one sentence, no coordinates | 16 | Everything was created, but stacked along the wrong axis (Y) and the light was placed at 100 units |
| Whole snowman in one prompt, with coordinates | more than 20 | **Started over** after the first pass; duplicates and a final reply that was reasoning, not DONE |

**Rule of thumb for these models:** up to about six or seven tool calls per prompt is reliable; past about ten the
model tends to begin again after the last result and build everything twice. Spatial details are not inferred: give
coordinates and sizes in the prompt, because "stack three spheres" produced a row, not a tower. Not tested: `qwen3:8b`
on prompts longer than five calls.

## Example: a snowman with qwen3:4b

`qwen3:4b` was the best model in this run: it passed every task it was given, fits entirely on an 8 GB GPU (2.5 GB)
and took about as long per task as `qwen3:8b`, which passed the same five tasks and needs twice the memory. The snowman
is built in six short prompts, one conversation each, in order. Every prompt is at most seven tool calls and names the
objects and numbers explicitly. Sizes are diameters.

Start from an empty scene (`python3 scene.py reset`), then:

```bash
python3 chat.py "Create a white material named Snow. Create three spheres named Bottom, Middle and Top with sizes 2, 1.4 and 1, located at (0,0,1), (0,0,2.5) and (0,0,3.5). Assign Snow to all three."
python3 chat.py "Create a black material named Coal. Create two spheres named EyeL and EyeR with size 0.14 at (-0.2,-0.45,3.6) and (0.2,-0.45,3.6) and assign Coal to both."
python3 chat.py "Create an orange material named Carrot. Create a cone named Nose with size 0.2 at (0,-0.6,3.5), assign Carrot to it, then rotate Nose 90 degrees around the X axis."
python3 chat.py "Create a red material named Wool. Create a torus named Scarf with size 0.9 at (0,0,3.0) and assign Wool to it."
python3 chat.py "Create a plane named Ground with size 12. Create a sun light named Sun at (4,-4,6) that looks at (0,0,2) with energy 4. Set the world color to light blue [0.5, 0.7, 1.0]."
python3 chat.py "Create a camera named Cam at (6,-9,3) that looks at (0,0,2) and make it the active camera. Then render a still image to /tmp/snowman.png with resolution 1280 by 720."
```

What each step did in the recorded run:

| Step | Adds | Tool calls | Time |
| --- | --- | ---: | ---: |
| 1 | Snow material, three white spheres | 7 expected; it repeated the object creation once | 83 s (includes loading the model) |
| 2 | Coal material, two eyes | 5 | 32 s |
| 3 | Carrot material, cone nose turned to face forward | 4 | 45 s |
| 4 | Wool material, torus scarf | 3 | 19 s |
| 5 | Ground plane, aimed sun, blue world color | 3 | 25 s |
| 6 | Camera, 1280 x 720 render | 2 | 25 s |

Total: 228 s, ending with the picture at the top of this page. In this run step 1 left three unassigned duplicate
spheres exactly under the real ones (the render looked clean); in two earlier runs of the same step it did not
duplicate. If a step duplicates, run `python3 scene.py reset` and start again. The first lighting attempt, a sun
pointing straight down, left the upper spheres in shadow, which is why step 5 aims the sun and sets a world color:

![Sun pointing straight down](images/snowman-sun-straight-down.png)

The full prompt text, the system prompt and notes are in
[`prompts/blender/snowman_small_model.md`](../../prompts/blender/snowman_small_model.md).

## Requirements

| Needed | Tested with |
| --- | --- |
| GPU with 8 GB VRAM (smaller models also run on CPU, slowly) | NVIDIA RTX 5060 8 GB, 31 GB RAM |
| [Ollama](https://ollama.com) with the models pulled | 0.30.8 (`qwen3:4b`, `qwen3:8b`, `qwen2.5:7b`, `qwen2.5:3b`) |
| Blender | 5.1.1 |
| blender-mcp-server and its add-on | 0.3.0, installed with `pip install blender-mcp-server` or from a checkout |
| Python 3.10+ with the `mcp` package (comes with blender-mcp-server) | 3.12 |

Disk: the four models are about 14 GB in total.

## Quick start

Run the commands from `projects/blender-mcp-small-models/scripts`, in the Python environment where
`blender-mcp-server` is installed. `BLENDER_MCP_REPO` must point at a blender-mcp-server checkout, because the
throwaway Blender loads the bridge add-on from it.

```bash
ollama pull qwen3:4b
export BLENDER_MCP_REPO=~/path/to/blender-mcp-server

./start_blender.sh                  # throwaway Blender: own preferences, port 9931, own token
python3 chat.py "Create a cube named Gift and give it a red material."
python3 scene.py show               # what is in the scene now
python3 scene.py reset              # empty it
./stop_blender.sh                   # stops only that Blender
```

`chat.py` starts the real `blender-mcp-server` with the flags below, hands its tools to the model and prints every
call and result. With no argument it is interactive. `-m` picks another model. To compare models on the scored tasks:

```bash
./run_sweep.sh                      # qwen3:4b qwen3:8b qwen2.5:7b, five tasks, one result file each
python3 run_benchmark.py --model qwen3:4b --tasks pillar,add-light --budgets 16384 --max-turns 8
```

The throwaway Blender uses `BLENDER_USER_RESOURCES`, its own port and its own token file, so an existing Blender
setup and add-on are untouched. State lives in `~/.cache/blender-mcp-small-models` (override with
`BLENDER_SMALL_MODEL_STATE`).

### The server flags

```bash
blender-mcp-server --profile compact \
  --enable-groups modeling,materials,lighting,rendering \
  --allow-groups core,modeling,materials,lighting,rendering
```

Every allowed group is advertised, so the server adds no discovery tools, and `scripting` is not allowed, so the model
cannot run Python. To add tools, add groups to both lists and check the prompt size: each group costs context.

## Layout

| Path | What it is |
| --- | --- |
| [REPORT.md](REPORT.md) | Method, results, the prompt-development log, limitations |
| [MODEL_RESEARCH.md](MODEL_RESEARCH.md) | Other models that might fit 8 GB, from web sources, not run |
| [../../prompts/blender/snowman_small_model.md](../../prompts/blender/snowman_small_model.md) | The system prompt and six scene prompts |
| `scripts/chat.py` | Task runner for any Ollama model against the live server |
| `scripts/run_benchmark.py`, `run_sweep.sh` | Scored tasks, built on blender-mcp-server's `context_benchmark.py` |
| `scripts/scene.py` | Show or empty the scene without a model |
| `scripts/start_blender.sh`, `stop_blender.sh` | Throwaway Blender with the bridge |
| `scripts/check_results.py` | `make check` validation of the stored results |
| `results/` | Raw result files, with every tool call the models made |
| `images/` | Renders made through the server |

## Known limitations

- One machine, one run per model and task. Runs use temperature 0 and a fixed seed, so they are repeatable, but
  small changes in wording change the outcome.
- The task set is small and simple on purpose. It says little about open-ended modeling.
- The 48-tool setup has no scripting and no mesh recipes. Organic shapes (a wizard, an animal) are outside what this
  setup can build; the server's recipe layer targets that and was not used here.
- Thinking mode is off for the Qwen3 models. Timings include model loading for the first task of a run.

## Where model assumptions enter

- The tool list and the system prompt decide what the model can do; both are fixed in `scripts/_config.py`.
- Tool-call format and thinking behavior come from Ollama's chat template for each model. A newer Ollama or a
  re-pulled model can change results.
- The checks in `run_benchmark.py` assume the task wording shown there.
- No part of this project depends on a hosted model.

## Validation

```bash
make check
```

Compiles the scripts, syntax-checks the shell scripts and validates the stored result files and the results the
report cites. It does not start Blender or Ollama.
