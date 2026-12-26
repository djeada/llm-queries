# Prompts

Reusable prompt templates for concrete tasks. Each prompt states its inputs,
constraints, and expected output clearly enough to evaluate. The full list is in
the [catalog](../CATALOG.md).

New to prompting? [Turn four notes into a packing list](../blog/guides/first-prompt.md).
For editing, try [shortening a draft while preserving a condition](../blog/tips/keep-the-facts.md).

| Category | Purpose |
| --- | --- |
| [Blender](blender/) | Small scene-generation and simulation tests |
| [Game development](game_dev/) | Cross-tool asset and playable-game workflows |
| [Job search](job_search/) | Resume and interview tasks |
| [Math](math/) | Mathematical and LaTeX cleanup |
| [Social media](social_media/) | Social copy and captions |
| [Text](text/) | Writing, formatting, simplification, and notes |

## Design rules

A prompt should make the task testable rather than just sound detailed. Include:

- the task and intended user
- required input
- constraints and exclusions
- expected output format
- examples when they clarify ambiguity
- a review checklist for subjective work

Avoid claims that a prompt is universally "best", vague instructions such as
"make it better" without evaluation criteria, and references to current model
names.

## Model compatibility

Prompts are model-agnostic by default. If a prompt depends on a specific model,
API, or tool, say so in the file and record when that was verified. There is
deliberately no global compatibility list: it would age faster than the prompts.

To add a prompt, follow the template and checklist in
[`CONTRIBUTING.md`](../CONTRIBUTING.md#markdown-structure).
