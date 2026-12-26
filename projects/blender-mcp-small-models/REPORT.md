# Small local models driving Blender: results

> **Status:** experimental

Measured 2026-12-01. Raw data is in [`results/`](results/); the commands that produced it are in the
[README](README.md).

## Setup

| Item | Value |
| --- | --- |
| Machine | NVIDIA RTX 5060 8 GB, 31 GB RAM |
| Model server | Ollama 0.30.8, `temperature 0`, `seed 0`, context window 16,384 tokens |
| Blender | 5.1.1, a throwaway GUI instance with the bridge add-on |
| MCP server | blender-mcp-server 0.3.0, driven in-process by `context_benchmark.py` (and over stdio by `chat.py`) |
| Thinking | Off for Qwen3 models (`think: false`) |
| Limits | At most 8 turns per task (24 in the first runs, noted below) |

**How a task is scored.** The model gets a task sentence and the tools. When it stops, checks run inside Blender, for
example "an object named Gift exists, has a material, and the material is red". Quality is the fraction of checks
that pass. A task passes when all do. What the model says is ignored.

**Tasks.**

| Task | Prompt | Checks |
| --- | --- | --- |
| two-shapes | Create a cube named Box and a sphere named Ball, then move Ball up by 2 units on the Z axis. | both are meshes; Ball at Z = 2 |
| red-cube | Create a cube named Gift and give it a red material. | mesh; has a material; material is red |
| basic-prop | Create a cube named Crate, give it a bevel modifier, then create a brown material and assign it to Crate. | mesh; bevel; material; brownish |
| add-light | Add a point light named Lamp at location (0, 0, 4). | is a light; is a point light; at (0, 0, 4) |
| export | Create a cube named Parcel and export the scene as a GLB file to a temp path. | Parcel exists; file written |
| pillar | Create a cylinder named Pillar, move it to x=3, and scale it to be twice as tall. | mesh; X = 3; Z scale 2, X scale 1 |

`pillar` was added last, after the prompts had been tuned, to check the setup was not fitted to the other five.

## Result 1: list the tools instead of making the model search

`qwen2.5:7b`, three tasks. The default `compact` profile (15 tools, about 1.5k to 2.4k prompt tokens) against 48
directly listed tools (about 7.7k to 9.5k tokens), same model and window.
Files: [`compact`](results/qwen2.5-7b__compact15__v0.json), [`direct`](results/qwen2.5-7b__direct48__v1__with-probe.json).

| Task | Compact, searches first | 48 tools listed |
| --- | ---: | ---: |
| basic-prop | 0.25 | 1.00 |
| export | 0.50 | 1.00 |
| three-point lighting (Key, Fill, Rim area lights) | 0.00 | 0.00 |

With the compact profile the model invented action names (`bevel_modifier_add`, `material_create`) and stopped early.
With the tools listed it used the right ones. The lighting-rig task still failed: the model called the rig tool
without a subject. The direct-tools run used the 24-turn default and the benchmark's 64k prompt probe, which forces
Ollama to reload the model every turn, so its runtimes (79 to 632 s) are not comparable with later ones.

## Result 2: model comparison

48 tools listed, five tasks, at most 8 turns, no probe. Two system prompts:
**v1** asks the model to complete the task with tools and reply DONE. **v2** specifies how to include
task details, move on after a successful call, stop when finished and use the bridge transport
(full text in [`scripts/_config.py`](scripts/_config.py)).

Tasks passed out of five, and mean quality:

| Model | Size | v1 passed | v1 mean | v2 passed | v2 mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| qwen3:4b | 2.5 GB | 4/5 | 0.93 | **5/5** | 1.00 |
| qwen3:8b | 5.2 GB | 4/5 | 0.93 | **5/5** | 1.00 |
| qwen2.5:7b | 4.7 GB | 4/5 | 0.93 | 4/5 | 0.93 |
| qwen2.5:3b | 1.9 GB | 2/5 | 0.57 | not run | not run |

Files: `qwen3-4b__direct48__v1/v2.json`, `qwen3-8b__direct48__v1/v2.json`, `qwen2.5-7b__direct48__v1/v2.json`,
`qwen2.5-3b__direct48__v1.json` in [`results/`](results/), for example
[`qwen3-4b__direct48__v2.json`](results/qwen3-4b__direct48__v2.json).

What failed:

| Model, prompt | Task | What happened |
| --- | --- | --- |
| qwen2.5:7b, v1 | two-shapes | Repeated the entire sequence, moving Ball to Z = 4. |
| qwen2.5:7b, v2 | two-shapes | After reaching Z = 2, made 28 camera, view and render calls, then moved Ball to Z = 4. Hit the turn limit with 32 calls and 14 errors. |
| qwen2.5:7b, v1 | basic-prop | Hit the turn limit with 25 calls and 7 errors but passed every scene check. |
| qwen3:4b, v1 | two-shapes | [15 calls](results/qwen3-4b__direct48__v1.json), including five moves of Ball, ending at Z = 10. |
| qwen3:8b, v1 | red-cube | Created a material named "Red Material" and never passed a color. |
| qwen3:8b, v1 | export | Tried `transport: "headless"` first, which the policy blocks, then switched to the bridge. Passed after 3 errors. |
| qwen2.5:3b, v1 | red-cube, basic-prop, add-light | Wrong or missing arguments: 6 tool errors on red-cube, and add-light failed all three checks after a single call. |

These are single runs. With v2, both Qwen3 runs passed all five tasks. The checks missed an extra cube
in the 4B run. See the [4B and 8B transcripts side by side](../../blog/comparisons/qwen3-in-blender.md)
and the [step-by-step account of the repeated move](../../blog/field-notes/blender-tool-calls.md).

### Speed

Run time per task, v2 prompt, seconds. Includes model load for the first task, so the first column is the pessimistic
case. [`qwen3-4b__direct48__v2__warm-6tasks.json`](results/qwen3-4b__direct48__v2__warm-6tasks.json) was run with the
model already loaded and six tasks (including `pillar`).

| Task | qwen3:4b | qwen3:4b, warm | qwen3:8b | qwen2.5:7b |
| --- | ---: | ---: | ---: | ---: |
| two-shapes | 32 | 19 | 64 | 71 (looped) |
| red-cube | 65 | 32 | 21 | 4 |
| basic-prop | 25 | 26 | 32 | 11 |
| add-light | 11 | 10 | 19 | 7 |
| export | 37 | 25 | 32 | 3 |
| pillar | n/a | 30 | n/a | n/a |

Across the five shared v2 tasks, `qwen3:4b` took two turns each and `qwen3:8b` took two to six.
Peak prompt sizes ranged from 7,721 to 12,884 tokens across the three models.
`qwen2.5:7b` took less time on four tasks but spent 70.8 seconds on the failed two-shapes attempt.

## Result 3: how long a prompt can be

A single prompt that builds a whole scene was the main failure mode. With the same model (`qwen3:4b`, v2 prompt):

| Prompt | Calls needed | Outcome |
| --- | ---: | --- |
| One sentence: snowman from spheres, eyes, nose, sun (no coordinates) | 16 | All parts and materials made, but stacked along **Y**, sun at (100, 100, 100); 2 min 23 s |
| Same with explicit coordinates, one prompt | more than 20 | Started over after the first pass and created duplicates (4 extra objects, 3 extra materials); final reply was reasoning text, not DONE; 2 min 10 s |
| Body, then eyes plus nose plus two materials | 7, then more than 10 | Body clean (7 calls, 34 s). The second prompt made the model repeat twice (82 s, duplicate eyes and nose) |
| Five prompts of at most 7 calls each | 2 to 7 each | All five clean: 35, 25, 23, 25 and 25 s |
| Six prompts, final version (adds a scarf, renders 1280 x 720) | 2 to 7 planned per prompt | All six completed in 228 s in total, but the first step left duplicate, unassigned Bottom, Middle and Top objects at identical positions. The render looked clean |

Short stages helped in these runs, though even a seven-call stage left duplicates.
Inspect the object list after each stage. If you need to repeat one, restore a saved copy from before it.
`scripts/scene.py reset` clears the entire scene, so use it only to start over in a disposable instance.

## Result 4: facts about the tools that changed the prompts

- `blender_object_create` takes `size`, which is the **overall diameter**, not a radius or a scale factor
  (`size: 2` gives a sphere 2 units across). Prompts must say "size", not "scale", and spheres stack with centers at
  the sum of radii.
- A sun light created without a target points straight down, which leaves the upper parts of stacked shapes in
  shadow against a dark background. A `look_at` target, `energy` 4 and a light blue world color fixed it. Compare
  [`images/snowman-sun-straight-down.png`](images/snowman-sun-straight-down.png) with
  [`images/snowman-lit-640.png`](images/snowman-lit-640.png).
- A cone's point faces up; rotating it 90 degrees around X turns it forward (-Y), which is how the nose works.
- Qwen3 models sometimes put their reasoning in the reply even with `think: false`; `chat.py` shows only the text
  after `</think>`.
- A material created by name twice gets a `.001` suffix, so repeated calls leave stray materials behind.

![Straight-down sun](images/snowman-sun-straight-down.png)
![Sun with a target and a blue world](images/snowman-lit-640.png)

## Limitations

- Single runs, one machine, one Blender version, deterministic decoding. Variation across seeds, temperature and
  hardware is not measured.
- The tasks are simple and the checks are loose by design (a red cube is "red" if the color is clearly red).
- `qwen3.5` and Gemma 4, which web sources suggest as better candidates, were **not run**. See
  [MODEL_RESEARCH.md](MODEL_RESEARCH.md).
- The snowman is made of primitives. The 48-tool setup has no scripting and no mesh recipes, so it cannot model
  organic shapes.
- The first runs used a 24-turn limit and a prompt probe that inflates time; this is flagged where it applies.
