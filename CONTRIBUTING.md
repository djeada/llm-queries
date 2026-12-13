# Contributing to llm-queries

The repository is a knowledge library, not a single application. Contributions
should keep content easy to discover, easy to validate, and explicit about how
quickly it can become stale.

## Before you start

Pick the directory from the [layout table in the README](README.md#layout) and
read the [content lifecycle](docs/content-lifecycle.md) before adding current
model, product, API, or tooling claims.

## Validation

The maintenance scripts use only the Python standard library.

```bash
make check      # run before opening a PR; CI runs the same checks
make generate   # after adding, moving, deleting, or reclassifying content
```

`make generate` refreshes `CATALOG.md` and `CONTENT_HEALTH.md` from
`content-registry.json`. Every content file needs a registry entry; see
[`docs/architecture.md`](docs/architecture.md#validation-boundary) for what the
checker enforces.

## File names

Use lowercase kebab-case for new files when practical:

```text
good: prompt-debugging.md
avoid: My New Prompt.md
```

Legacy underscore-style names do not need renaming. Renames break links and
history, so stability beats cosmetic consistency for files that are already
linked.

## Markdown structure

Use one `#` title per document and a shallow heading hierarchy.

For reusable prompts, prefer:

```markdown
# Prompt name

Brief purpose and when to use it.

## Best for

- Use case

## Required input

- Required context

## Expected output

- What a good response should contain

## Prompt

\`\`\`text
Prompt text...
\`\`\`

## Example

Optional: a sample input and the output it should produce.

## Notes

Limitations, variations, and any real test information.
```

Do not claim a prompt is "tested" unless the model/tool and test date are
recorded.

## Freshness rules

- **Evergreen:** avoid unnecessary product/model names. Prefer concepts,
  constraints, and evaluation criteria that survive model churn.
- **Version-sensitive:** include a verification note near the top, and update
  the date only after actually checking the instructions:

  > **Freshness:** version-sensitive · **Last verified:** YYYY-MM-DD

- **Dated snapshots:** keep dates, versions, and original context visible. Add
  a newer companion note instead of rewriting history.

## Sources

- Prefer primary documentation for current product/API claims.
- Link factual claims to the source when the claim is not common knowledge.
- Keep summaries original; do not paste long passages from sources.
- Separate your interpretation from what the source explicitly says.

## Projects

A runnable project is self-contained under `projects/<name>/` with its own
README covering status and purpose, setup and run instructions, dependencies,
known limitations, and where LLM/model assumptions enter the design. Do not add
repository-root dependencies for a single project.

## Pull requests

The [pull request template](.github/PULL_REQUEST_TEMPLATE.md) is the checklist.
