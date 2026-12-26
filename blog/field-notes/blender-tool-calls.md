# Six successful tool calls and a ball in the wrong place

> **Status:** historical · [Blender run data from 2026-12-01](https://github.com/djeada/llm-queries/tree/9358c8c880faf80b260999124486bfd03bd14919/projects/blender-mcp-small-models/results)

By the third call, the agent had built exactly what the user wanted. By the
sixth, it had built the scene twice and moved the original ball twice as far.
Blender reported success every time.

The [Blender experiment](../../projects/blender-mcp-small-models/REPORT.md)
recorded this run on December 1, 2026. A local language model, `qwen2.5:7b`,
could pick from 48 tools. Its entire assignment fit in one sentence.

> Create a cube named Box and a sphere named Ball, then move Ball up by 2 units on the Z axis.

## Find the first unnecessary action

Read the [recorded replies](../../projects/blender-mcp-small-models/results/qwen2.5-7b__direct48__v1.json)
in order. Pay attention to the names Blender returned, especially on call five.

| Call | What the agent requested | What Blender returned |
| ---: | --- | --- |
| 1 | Create a cube named `Box` | `Box` at the origin |
| 2 | Create a sphere named `Ball` | `Ball` at the origin |
| 3 | Move `Ball` up two units | `Ball` at Z = 2 |
| 4 | Create a cube named `Box` | `Box.001` at the origin |
| 5 | Create a sphere named `Ball` | `Ball.001` at the origin |
| 6 | Move `Ball` up two units | `Ball` at Z = 4 |

The last call targeted the original sphere. The new sphere stayed at the
origin. The offset was correct both times. Changing the number in the prompt
would miss the earliest mistake, which was starting over at call four.

The [benchmark](../../projects/blender-mcp-small-models/scripts/run_benchmark.py)
checked that both named objects were meshes and that `Ball` was within 0.05
units of Z = 2. That last check caught the second move. Had the agent stopped
after call five, all three checks would have passed **with two extra objects**.

## Try scoring the same run two ways

Run this from the repository root with Python 3. It reads saved results, so
you can inspect the experiment without installing Blender or running a model.

```bash
python3 - <<'PY'
import json
from pathlib import Path

results = Path("projects/blender-mcp-small-models/results")
run = json.loads((results / "qwen2.5-7b__direct48__v1.json").read_text())
for task in run["results"]:
    if task["task"] in {"two-shapes", "basic-prop"}:
        calls = task["transcript"]
        ok = sum(call["ok"] for call in calls)
        print(task["task"], f"{ok}/{len(calls)} calls OK",
              task["outcome"], task["checks"])
PY
```

Look at the second row. On `basic-prop`, the model had to give a crate a
bevel and a brown material. Only 18 of 25 calls succeeded. The agent hit its
turn limit. Yet the crate passed all four checks.

The first four calls already created the crate, added the bevel, made the
material and assigned it. Then the agent tried to add the same bevel again.
By the end, Blender had created materials through `BrownMaterial.007`.
The checks looked at the crate. They had no reason to notice unused materials.

## Make the extra work visible

The [second system prompt](../../projects/blender-mcp-small-models/scripts/_config.py)
explicitly told the model to move on after a successful call. In the
[second run](../../projects/blender-mcp-small-models/results/qwen2.5-7b__direct48__v2.json),
the same model still moved `Ball` to Z = 4. These were single runs on one
machine, and several instructions changed together. They show a failure worth
testing, but they can't tell us how often the wording helps.

For the next run, start with an empty scene and score three things separately.

- **Result.** Keep the position check. A correct object count alone would miss a misplaced ball.
- **Side effects.** Compare the set of new mesh names with `{Box, Ball}`. Flag any extra mesh, even if it overlaps another one perfectly.
- **Stopping.** Record whether the agent finished or exhausted its turns. Inspect the first write after the requested scene was complete.

Try the same exercise with the [agent tool design checklist](../../skills/agent_tool_design.md)
on a task of your own. If an agent adds a row to a spreadsheet, check the
values, count the new rows, then replay the last write against a disposable
copy. Would your test catch a second identical row?

---

[All posts](../README.md) · [Compare Qwen3 4B and 8B](../comparisons/qwen3-in-blender.md)
