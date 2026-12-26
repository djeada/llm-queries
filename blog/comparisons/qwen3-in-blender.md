# Qwen3 4B vs 8B in Blender — what a 5/5 score hides

> **Status:** historical · [Blender run data from 2026-12-01](https://github.com/djeada/llm-queries/tree/9358c8c880faf80b260999124486bfd03bd14919/projects/blender-mcp-small-models/results)

Two models. Five tasks each. Both passed every check. Both made exactly
16 tool calls. Their total times were less than two seconds apart.

If you wanted one red cube, though, you’d have a good reason to care which
run you got.

## Put the two runs side by side

On December 1, 2026, the [Blender project](../../projects/blender-mcp-small-models/REPORT.md)
recorded local runs of Qwen3 on a machine with an 8 GB RTX 5060. The comparison
below uses the same [v2 instructions](../../projects/blender-mcp-small-models/scripts/_config.py),
48 available tools, a 16,384-token context and a limit of eight turns per task.
Thinking was off. The column headings link to the original records.

| Task | [4B](../../projects/blender-mcp-small-models/results/qwen3-4b__direct48__v2.json) calls | [8B](../../projects/blender-mcp-small-models/results/qwen3-8b__direct48__v2.json) calls | 4B seconds | 8B seconds |
| --- | ---: | ---: | ---: | ---: |
| Make two shapes and move one | 3 | 3 | 32.0 | 64.4 |
| Make a red cube | 6 | 3 | 65.3 | 20.6 |
| Make a brown bevelled crate | 4 | 5 | 25.1 | 32.4 |
| Place a light | 1 | 2 | 11.2 | 19.1 |
| Export a scene | 2 | 3 | 36.8 | 32.1 |
| **Total** | **16** | **16** | **170.4** | **168.6** |

The 4B run used three extra calls on the cube. It saved exactly one on
each of the next three tasks. What did those extra calls buy?

## The cube the checker never asked about

The request was “Create a cube named Gift and give it a red material.”
The 8B run created the cube, created a red material and assigned it. The
4B run did that too. Then it did all three steps again.

Blender returned the names `Gift.001` and `Gift_red.001` on the second
attempt. The last call still assigned `Gift_red` to the original `Gift`.
The [scoring code](../../projects/blender-mcp-small-models/scripts/run_benchmark.py)
asked whether `Gift` was a mesh with a red material. It was. The second
cube occupied the same coordinates and escaped all three checks.

The other run had a different blemish. On export, 8B first asked for
a transport the setup disallowed, then recovered and wrote the file.
The benchmark checked that the file existed. It never tried to reopen it.
The 4B run logged zero tool errors
across the suite and still left extra work for someone cleaning up the scene.

## Recount the calls

Run this from the repository root with Python 3 to recover the totals and
the names of the cubes created. You only need the saved JSON files.

```bash
python3 - <<'PY'
import json
from pathlib import Path

folder = Path("projects/blender-mcp-small-models/results")
for size in ("4b", "8b"):
    path = folder / f"qwen3-{size}__direct48__v2.json"
    rows = json.loads(path.read_text())["results"]
    cube = next(r for r in rows if r["task"] == "red-cube")
    names = [json.loads(c["reply"])["name"] for c in cube["transcript"]
             if c["tool"] == "blender_object_create" and c["ok"]]
    seconds = sum(r["runtime_seconds"] for r in rows)
    print(size, sum(r["success"] for r in rows), sum(r["calls"] for r in rows),
          round(seconds, 1), names)
PY
```

## Which one would you try next?

For a demo on a machine with little memory, I’d try the smaller model first
and check object counts after each step. For a batch of single-object assets,
I’d first rerun the 8B setup on a range of colours and shapes, with a new
check for exactly one new mesh per asset.

Those are follow-up experiments. Each number here comes from a single run.
The first task includes model loading. In a [separate warm run](../../projects/blender-mcp-small-models/results/qwen3-4b__direct48__v2__warm-6tasks.json)
the 4B model made the cube in three calls, without a duplicate. There’s
no matching warm run for 8B. To compare latency, warm both models the
same way, repeat each task and record how long it takes to get a scene
you would actually keep.

For a closer look at a repeated action, follow
[the ball that moved twice](../field-notes/blender-tool-calls.md).

---

[All posts](../README.md) · [Trace a decision in Snake](../field-notes/snake-fallback.md)
