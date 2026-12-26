# Skills

Reusable prompts for practical LLM work: debugging prompts, designing context,
evaluating outputs, auditing RAG systems, designing agent tools, and choosing
local models. A skill belongs here when it produces a decision, test, rubric, or
implementation-ready change, not generic advice.

| Worksheet | Reach for it when | Worked example |
| --- | --- | --- |
| [Prompt debugging](prompt_debugging.md) | The output is unreliable and the cause is unclear | [Classify booking requests](../blog/guides/debug-a-prompt.md) |
| [Context engineering](context_engineering.md) | The model misses a fact or gets distracted by old information | [Carry decisions into a new chat](../blog/tips/fresh-chat.md) |
| [LLM evaluation](llm_evaluation.md) | You need test cases and a way to catch regressions | [Compare two runs](../blog/guides/compare-runs.md) |
| [Retrieval audit](rag_quality_audit.md) | An answer cites the wrong passage or misses an exception | [Find a missing return rule](../blog/comparisons/context-or-retrieval.md) |
| [Agent tool design](agent_tool_design.md) | A task needs tools, approvals or multiple steps | [Catch a repeated move](../blog/field-notes/blender-tool-calls.md) |
| [Local model selection](local_model_selection.md) | Cost, offline use or hardware constraints affect your choice | [Price a batch of schedule cards](../blog/comparisons/local-or-hosted.md) |

## Quality checklist

- The prompt asks for the real task, inputs, constraints, and failure examples.
- The output includes a concrete recommendation or edited artifact.
- The model must separate evidence from assumptions.
- The result can be tested with examples, rubrics, logs, or acceptance criteria.
- The prompt avoids claims about current products unless the user provides
  sources or explicitly asks to verify them.
