# Two models score 6/7. Which answer got worse?

> **Freshness:** version-sensitive · **Last verified:** 2026-12-26

Imagine replacing an assistant that sometimes writes two bullets when you
ask for three. Its replacement fixes the formatting. It also starts putting
the wrong person’s name on a meeting action.

A dashboard showing only “six out of seven” would look the same before and
after the switch. If you send those notes to your team, the change matters.

## Try the comparison offline

This exercise starts with the repository’s [seven tasks](../../evaluations/specs/core.jsonl)
and [passing example answers](../../evaluations/fixtures/core-passing-responses.jsonl).
We’ll deliberately damage one answer in each copy. These are simulated
outputs so you can test the comparison without a model, API key or download.

| Case | Baseline | Candidate |
| --- | --- | --- |
| Explain caching in three bullets | Two bullets | Three bullets |
| Extract actions from a meeting | James owns the backup plan | Jade owns the backup plan |
| Other five tasks | Unchanged | Unchanged |

Run the following block from the repository root with Bash and Python 3.11 or newer.
It writes the answers and reports to a new temporary directory and prints
its path so you can inspect them.

```bash
work=$(mktemp -d)
echo "$work"
python3 - "$work" <<'PY'
import json
import sys
from pathlib import Path

source = Path("evaluations/fixtures/core-passing-responses.jsonl")
for name in ("baseline", "candidate"):
    with (Path(sys.argv[1]) / (name + ".jsonl")).open("w") as out:
        for line in source.read_text().splitlines():
            row = json.loads(line)
            if name == "baseline" and row["id"] == "constraint-three-bullets":
                row["response"] = "- Less latency.\n- Less server work."
            if name == "candidate" and row["id"] == "meeting-actions":
                row["response"] = row["response"].replace("James", "Jade")
            print(json.dumps(row), file=out)
PY

for name in baseline candidate
do
  python3 scripts/run_evals.py evaluations/specs/core.jsonl \
    --responses "$work/$name.jsonl" --label "$name" --output "$work/$name.json"
done

python3 scripts/compare_eval_reports.py \
  "$work/baseline.json" "$work/candidate.json" --require-same-spec
```

## Read past the totals

Both pass rates should be `0.8571`. Even the average fraction of checks
passed is identical. In each run the single failing case misses one of
two checks.

Look under **Regressions** for `meeting-actions` and **Improvements** for
`constraint-three-bullets`. The comparison exits with status **1** because
a case went from passing to failing. That’s the expected outcome here.
Status **2** would mean a problem with the reports or their comparability.

Open the two JSON reports and find the meeting answers. The checker caught
the name change because it looks for “James.” Try swapping the tasks assigned
to Mike and James while keeping all the required words. The check can pass
with the wrong assignments. If those assignments drive your workflow, add
a review of each owner and action as a pair.

## Use your own answers

Keep one set of prompts and checks fixed. Save each system’s reply as one
JSON object per line, using the same IDs as the task file. For example,
the first line of a response file might look like this.

```json
{"id":"constraint-three-bullets","response":"- Less latency.\n- Less server work.\n- Fewer repeated reads."}
```

Run the scoring and comparison commands on those files. Record model
versions, settings, tools and retries alongside each run. Matching task
files tell you the questions were the same. You still need those records
to know what else changed.

For a real switch, agree which failures block the release *before* looking
at the totals. Start with the [evaluation worksheet](../../skills/llm_evaluation.md)
and the [runner’s scoring rules](../../evaluations/README.md#compare-two-runs).

---

[All posts](../README.md) · [Compare two Qwen3 runs](../comparisons/qwen3-in-blender.md)
