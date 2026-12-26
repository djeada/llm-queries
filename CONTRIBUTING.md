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

`make generate` refreshes `blog/README.md`, `CATALOG.md` and `CONTENT_HEALTH.md`
from document titles and `content-registry.json`. Every content file needs a registry entry. See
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

### Blog posts

Choose the section that fits the reader’s question. Use the existing
[blog](blog/README.md) for examples.

| Directory | What a reader should get |
| --- | --- |
| `blog/tips/` | One small change to try, with a before-and-after example or a quick check |
| `blog/guides/` | A worked task with inputs, steps and a way to check the result |
| `blog/comparisons/` | A decision between alternatives on the same task, including when the decision changes |
| `blog/field-notes/` | A concrete observation from a project, along with evidence and limitations |

1. Write one Markdown file, for example `blog/tips/shorter-replies.md`.
   Use a plain-language title. Link to the relevant prompt, worksheet, data
   or code with a relative path. Give readers a route back to [all posts](blog/README.md).
2. Label invented examples. For measured comparisons, include the date,
   setup, inputs, scoring rule and source data. Say what was held constant
   and what the sample cannot establish.
3. Add a `post` entry in `content-registry.json`. Write a one-line `summary`
   that offers something beyond the title. Choose the [freshness class](docs/content-lifecycle.md)
   for the actual content. Here is an evergreen example.

```json
{
  "blog/tips/shorter-replies.md": {
    "kind": "post",
    "summary": "Cut a meeting recap to three lines while keeping every deadline.",
    "freshness": "evergreen",
    "status": "active",
    "review_days": 365,
    "last_verified": null
  }
}
```

Run `make generate` and `make check`. Commit the generated files with the post.
The front page features selected reading paths. The blog lists every post automatically.

### Prompts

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
