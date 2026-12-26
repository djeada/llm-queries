# Repository Architecture

`llm-queries` is a knowledge repository with a small runnable-project area.
Its architecture should optimize for **discoverability, freshness, and
testability**, not for application packaging.

## Content layers

```mermaid
flowchart TD
    B[Markdown files] --> V[scripts/repo_check.py]
    R[content-registry.json] --> V
    V --> I[blog/README.md]
    V --> C[CATALOG.md]
    V --> H[CONTENT_HEALTH.md]
    V --> CI[Pull-request checks]
    V --> W[Scheduled freshness check]
```

## Responsibilities

### `blog/`

Reader-facing articles grouped by format. Tips cover one change, guides
walk through a task, comparisons help readers choose and field notes
examine project evidence. Link to the underlying templates and experiments
so their instructions and data stay in one place. See the
[post guidelines](../CONTRIBUTING.md#blog-posts).

### `prompts/`

Reusable instructions for accomplishing a task. Prompts should be
model-agnostic unless a dependency is essential.

### `skills/`

Reusable procedures for LLM work such as evaluation, context engineering,
retrieval auditing, and tool design.

### `evaluations/`

Task suites with observable outcomes. This is where benchmarks, MCP tests, and
tool-use checks belong.

### `local_setup_guides/`

A deliberately small set of commands intended to work now. These are
version-sensitive and must have verification dates.

### `docs/`

Maintained repository documentation and durable reference material, including
the architecture, lifecycle policy, and glossary. These files are registered
and validated like other managed content.

### `resources/`, `course_reviews/`, `snapshots/`

Source-specific or dated material. These preserve context but are not treated as
current operational guidance.

### `projects/`

Self-contained runnable experiments. Dependencies and status stay local to each
project.

## Registry as source of truth

[`content-registry.json`](../content-registry.json) records lifecycle metadata
for every non-index content document:

- kind
- freshness class
- status
- review interval
- last verification date when applicable
- a one-line summary for blog posts

The registry is intentionally separate from Markdown so old documents do not
need large metadata-only edits.

## Generated surfaces

Three files are generated from the tree and registry.

- `blog/README.md` — posts grouped by directory, with titles and summaries
- `CATALOG.md` — all registered documents, using each file’s first level-1 heading
- `CONTENT_HEALTH.md` — maintenance state

Do not hand-edit either file.

## Validation boundary

`scripts/repo_check.py` uses only the Python standard library. It verifies:

- local Markdown links
- registry coverage and valid metadata
- post location, single title and summary
- visible lifecycle banners for non-active content
- source provenance for historical material
- minimum prompt structure
- generated catalog/health files
- freshness of active version-sensitive content when strict mode is enabled

Normal PR CI checks structure. A scheduled job runs strict freshness checks so
time itself can make CI fail when a supposedly current guide becomes overdue.

## Executable evaluations

Machine-readable cases live under `evaluations/specs/`. The provider-neutral
runner in `scripts/run_evals.py` can score captured outputs or invoke a local
stdin/stdout command. Reports record the spec hash and repository commit, and
`scripts/compare_eval_reports.py` detects case-level regressions.

This deliberately separates the benchmark definition from a particular model
vendor or serving stack.

## Network maintenance

Internal links are checked on every pull request. External links are audited
by `scripts/check_external_links.py`: pull requests check only the Markdown
files they change (`--changed-from`), and the weekly scheduled run (or a manual
run from the Actions tab) checks every link.

A link fails the check only when a `GET` request returns HTTP 404 or 410. `HEAD`
is used as a cheap first attempt but is never trusted on its own, because some
servers reject it for pages they serve normally. Authentication blocks, rate
limits, and transient network or server failures are warnings.
