# llm-queries

[![License](https://img.shields.io/github/license/djeada/llm-queries?color=2a9d8f)](LICENSE)
[![Content quality](https://github.com/djeada/llm-queries/actions/workflows/content-quality.yml/badge.svg)](https://github.com/djeada/llm-queries/actions/workflows/content-quality.yml)

A maintained knowledge base for prompts, LLM workflow skills, evaluations,
local setup guides, dated references, teaching material, and small experiments.

AI tooling ages quickly, so content is classified by how fast it goes stale:
evergreen concepts, version-sensitive guides, experimental evaluations, and
historical snapshots are tracked differently instead of sharing one pile of
Markdown. See the [content lifecycle](docs/content-lifecycle.md).

## Start here

| Goal | Go to |
| --- | --- |
| Reuse a prompt | [Prompts](prompts/README.md) |
| Debug or design an LLM workflow | [Skills](skills/README.md) |
| Run a repeatable capability test | [Evaluations](evaluations/README.md) |
| Run models or coding agents locally | [Local setup guides](local_setup_guides/README.md) |
| Benchmark a coding agent on real repository tasks | [Coding agent benchmark](projects/coding-agent-benchmark/README.md) |
| Drive Blender with a small local model | [Blender MCP with small models](projects/blender-mcp-small-models/README.md) |
| Watch a local model play Snake | [Snake LLM](projects/snake-llm/README.md) |
| Browse everything | [Content catalog](CATALOG.md) |
| See what needs maintenance | [Content health](CONTENT_HEALTH.md) |

## Layout

| Directory | Contents | Lifecycle |
| --- | --- | --- |
| `prompts/` | Reusable task instructions | Mostly evergreen |
| `skills/` | Reusable LLM workflow procedures | Evergreen or version-sensitive |
| `evaluations/` | Capability tests with observable pass criteria | Experimental |
| `local_setup_guides/` | Commands intended to work now | Version-sensitive |
| `projects/` | Self-contained runnable experiments | Per project |
| `resources/` | Summaries of and notes on external sources | Dated |
| `course_reviews/` | Course notes and reviews | Historical |
| `slides/` | Teaching material | Evergreen or historical |
| `snapshots/` | Superseded guidance kept for reference | Historical |
| `docs/` | Architecture, lifecycle policy, glossary | Maintained |

Every content document is registered in
[`content-registry.json`](content-registry.json) with its kind, freshness class,
status, and review interval. [`CATALOG.md`](CATALOG.md) and
[`CONTENT_HEALTH.md`](CONTENT_HEALTH.md) are generated from it; do not edit
them by hand. The design is described in [`docs/architecture.md`](docs/architecture.md).

## Maintenance

```bash
make check      # content, eval-runner, and project checks (what PR CI runs)
make generate   # refresh CATALOG.md and CONTENT_HEALTH.md after adding, moving, or removing content
make help       # all targets
```

Pull requests also check external links in the Markdown they change
(`make check-changed-links`). A weekly scheduled run, which can also be started
by hand from the Actions tab, enforces review deadlines on active
version-sensitive guides (`make freshness`) and checks every external link
(`make check-links`), so a repository can turn unhealthy purely because time
passed. Contribution rules are in [`CONTRIBUTING.md`](CONTRIBUTING.md); the
direction of the repository is in the [roadmap](ROADMAP.md) and the
[glossary](docs/glossary.md) defines the terminology used throughout.

## License

[MIT](LICENSE)
