# LLM Queries

[![License](https://img.shields.io/github/license/djeada/llm-queries?color=2a9d8f)](LICENSE)
[![Content quality](https://github.com/djeada/llm-queries/actions/workflows/content-quality.yml/badge.svg)](https://github.com/djeada/llm-queries/actions/workflows/content-quality.yml)

Practical writing about large language models, from your first prompt to a
side-by-side model comparison. Try the examples in a chat, copy a prompt
for your own work, or follow a tool call all the way to the change it made.

**[Browse the blog](blog/README.md)** · [Tips](blog/README.md#tips) ·
[Guides](blog/README.md#guides) · [Comparisons](blog/README.md#comparisons) ·
[Field notes](blog/README.md#field-notes) · [Full catalog](CATALOG.md)

## Start here

**New to LLMs?** Try [a first prompt you can check in a minute](blog/guides/first-prompt.md).
Four lines of meeting notes are enough to see whether a model can tell a
question from a commitment.

| I want to… | Read | Try it |
| --- | --- | --- |
| Edit a draft in my own voice | [Keep the “if”](blog/tips/keep-the-facts.md) | [Article revision prompt](prompts/text/improve_article.md) |
| Fix an unreliable prompt | [Two nearly identical questions](blog/guides/debug-a-prompt.md) | [Prompt debugging worksheet](skills/prompt_debugging.md) |
| Get reliable answers from documents | [Paste the text or retrieve passages?](blog/comparisons/context-or-retrieval.md) | [RAG quality audit](skills/rag_quality_audit.md) |
| Choose where to run a model | [Local vs hosted costs](blog/comparisons/local-or-hosted.md) | [Running models locally](local_setup_guides/local_models_intro.md) |
| Compare models on the same tasks | [Two scores of 6/7](blog/guides/compare-runs.md) | [Evaluation runner](evaluations/README.md) |
| Review what a coding agent changed | [The tests already passed](blog/field-notes/coding-agent-tests.md) | [Coding agent benchmark](projects/coding-agent-benchmark/README.md) |

## Inside the experiments

- **[Qwen3 4B vs 8B in Blender](blog/comparisons/qwen3-in-blender.md)** — Both runs passed every check. Only one made an extra cube. Inspect the [recorded runs](projects/blender-mcp-small-models/REPORT.md) or [run the experiment](projects/blender-mcp-small-models/README.md).
- **[Who told the snake to turn up?](blog/field-notes/snake-fallback.md)** — Two scripted moves produce the same reply. Trace the decision, then [play Snake with a local model](projects/snake-llm/README.md).

## Layout

| Collection | What you’ll find |
| --- | --- |
| [Blog](blog/README.md) | Short tips, worked guides, comparisons and field notes |
| [Prompts](prompts/README.md) | Templates for writing, study, job applications, 3D scenes and more |
| [Skills](skills/README.md) | Reusable procedures for debugging prompts, planning context and designing tools |
| [Evaluations](evaluations/README.md) | Runnable cases and manual tests with pass criteria |
| [Local setup guides](local_setup_guides/README.md) | Installation and configuration steps with verification dates |
| [Projects](projects/) | Self-contained experiments with their own setup instructions |
| [Teaching slides](slides/) | [LLM fundamentals](slides/what_are_llms.md), [prompting](slides/intro_to_prompts.md), [embeddings](slides/what_are_token_embeddings.md) and more |
| [Resources](resources/README.md), [course reviews](course_reviews/README.md) and [snapshots](snapshots/README.md) | Dated reading notes and superseded guidance |
| [Documentation](docs/) | [Glossary](docs/glossary.md), [architecture](docs/architecture.md) and [content lifecycle](docs/content-lifecycle.md) |

## Maintenance

To [write a post](CONTRIBUTING.md#blog-posts) or add a resource, register it in
[content-registry.json](content-registry.json). The [blog index](blog/README.md),
[catalog](CATALOG.md) and [content health report](CONTENT_HEALTH.md) are generated.

```bash
make generate   # refresh the indexes and health report
make check      # validate content, evaluations and projects
make help       # show all maintenance commands
```

Pull requests also check external links in changed Markdown. Weekly checks
cover all links and review deadlines for active version-sensitive material.
See [Contributing](CONTRIBUTING.md) and the [roadmap](ROADMAP.md).

## License

[MIT](LICENSE)
