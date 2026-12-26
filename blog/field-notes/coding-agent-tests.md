# What if the tests passed before your coding agent started?

> **Freshness:** version-sensitive · **Last verified:** 2026-12-26

Imagine reviewing a one-character fix to a cache. The issue says an entry
should expire at exactly ten seconds. The patch changes `>` to `>=`. The
explanation makes sense. Both public tests pass.

Would you merge it?

In the [coding agent benchmark](../../projects/coding-agent-benchmark/README.md),
both tests also pass **before anyone touches the code**. One reads a value
halfway through its lifetime. The other asks for a missing key. Neither
[public test](../../projects/coding-agent-benchmark/cases/cache-ttl/seed/test_public.py)
ever sees an entry expire.

## Three versions, three identical test summaries

We ran the same [evaluator](../../projects/coding-agent-benchmark/cases/cache-ttl/evaluator.py)
against three fresh copies of the `cache-ttl` case. These are controlled code
edits. No model generated the patches. The evaluator counts the two public
tests together as one check, then runs four additional checks from outside
the working copy.

| Version | Public tests | Evaluator checks passed | What still failed |
| --- | ---: | ---: | --- |
| [Untouched seed](../../projects/coding-agent-benchmark/cases/cache-ttl/seed/cache.py) | 2/2 | 1/5 | Expiry at the deadline, refresh, live count, independent expiry |
| Change only `>` to `>=` in `get` | 2/2 | 3/5 | Refresh and live count |
| [Reference fix](../../projects/coding-agent-benchmark/cases/cache-ttl/golden/cache.py) | 2/2 | 5/5 | None of the checks failed |

Why did one character earn two checks? The independent expiry test writes two
keys two seconds apart. It reads the older key **exactly** when its three
seconds are up. The same comparison decides both that result and the
single-key boundary test. Counting failures would have overestimated the
number of distinct bugs.

## Ask what happens after a second write

The [issue](../../projects/coding-agent-benchmark/cases/cache-ttl/task.txt)
also promises a fresh lifetime whenever a value changes. Walk through this
sequence with a ten-second lifetime.

| Elapsed time | Operation | Expected result |
| ---: | --- | --- |
| 0 s | Store `old` under key `k` | Due to expire at 10 s |
| 8 s | Store `new` under the same key | Now due to expire at 18 s |
| 13 s | Read `k` | `new` |
| 18 s | Read `k` | `None` |

At 13 seconds, the one-character patch returns `None`. The cache kept the
first value and its original timestamp. Even a perfect expiry comparison
can't recover a write that never took effect.

The other failure needs a different question. What does `len(cache)` return
if a key has expired and nobody has read it yet? Reading the key first would
remove it and accidentally hide the bug.

## Reproduce the comparison

From the repository root, use Git and Python 3.11 or newer. The temporary
working copies disappear when the script finishes.

```bash
cd projects/coding-agent-benchmark
python3 -B - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import benchmark

case = "cache-ttl"
with TemporaryDirectory() as tmp:
    for variant in ["seed", "boundary", "golden"]:
        work = benchmark.prepare(case, Path(tmp) / variant)
        if variant == "boundary":
            code = work / "cache.py"
            old = " > self.ttl_seconds"
            source = code.read_text()
            assert source.count(old) == 1
            code.write_text(source.replace(old, " >= self.ttl_seconds"))
        elif variant == "golden":
            benchmark.overlay_golden(case, work)
        report = benchmark.score(case, work)
        failed = [c["name"] for c in report["checks"] if not c["passed"]]
        print(variant, report["score"], failed)
PY
```

## Give the agent the contract

For an actual agent run, start a fresh session in the prepared workspace.
Give it the original issue with every requirement, including refresh and
live counts. Keep this article, the evaluator and the reference solution
outside its context. The harness copies only the seed and task into the
workspace. If the agent can browse the parent repository, that separation
alone won't keep the answers private.

Ask for a regression test that fails on the original code and passes with
the patch. Run it against both versions yourself. Then
[score the edited workspace](../../projects/coding-agent-benchmark/README.md#quick-start)
and read the diff. Even a 5/5 leaves useful review questions. For example,
the length check can tell whether the count is right, but it never inspects
whether the cache actually freed the expired entry.

---

[All posts](../README.md) · [Inspect a tool trace](../field-notes/blender-tool-calls.md)
