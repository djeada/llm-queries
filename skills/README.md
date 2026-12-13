# Skills

Reusable prompts for practical LLM work: debugging prompts, designing context,
evaluating outputs, auditing RAG systems, designing agent tools, and choosing
local models. A skill belongs here when it produces a decision, test, rubric, or
implementation-ready change, not generic advice.

| Skill | Reach for it when |
| --- | --- |
| [prompt_debugging](prompt_debugging.md) | Output is weak, vague, or unreliable and the cause is unclear |
| [context_engineering](context_engineering.md) | The model lacks information, or is distracted by too much of it |
| [llm_evaluation](llm_evaluation.md) | You are about to change a prompt, model, or retrieval setup and need rubrics, test cases, and regression checks first |
| [rag_quality_audit](rag_quality_audit.md) | A knowledge-base, citation, or retrieval workflow gives poor or ungrounded answers |
| [agent_tool_design](agent_tool_design.md) | The model needs tools, state, approvals, or multi-step execution |
| [local_model_selection](local_model_selection.md) | Privacy, cost, offline use, or hardware constraints affect model choice |

## Quality checklist

- The prompt asks for the real task, inputs, constraints, and failure examples.
- The output includes a concrete recommendation or edited artifact.
- The model must separate evidence from assumptions.
- The result can be tested with examples, rubrics, logs, or acceptance criteria.
- The prompt avoids claims about current products unless the user provides
  sources or explicitly asks to verify them.
