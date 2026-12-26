# Should you paste the whole document or retrieve passages?

“My camera is due on Sunday when the library is closed. Can I bring it back
on Monday?”

An assistant could quote the library’s closed-day rule word for word, cite
the right page and still give the wrong answer. The exception lives under a
heading that mentions neither cameras nor Sundays.

## Try it with four pieces of evidence

Here’s a fictional lending handbook. Each paragraph has a label so you can
check what the model saw.

> **A · Hours** — The library is open Monday through Saturday and closed on Sunday.
>
> **B · General returns** — Loans due on a closed day may be returned on the
> next open day. Department rules take precedence.
>
> **C · Equipment** — Each camera, tripod and audio recorder belongs to the
> Media Lab and follows its returns policy.
>
> **D · Media Lab returns** — For a Media Lab loan due during a closure, return
> the item by closing time on the last open day before the closure.

The answer is **no, return it by closing time on Saturday**. C connects the
camera to the department, D supplies the exception and A places the deadline
on the calendar. B explains why the tempting Monday answer loses.

With the **whole document**, paste all four paragraphs into the prompt.
You can inspect the complete input at a glance. The model still has to
connect the rules and apply the right one.

With **retrieval**, a search step chooses which passages go into the prompt.
That’s the idea behind retrieval-augmented generation (RAG). Try a deliberately
simple search by hand. Keep each paragraph containing any of the words
`camera`, `Sunday` or `closed`, ignoring case. You get A, B and C. D drops
out even though it decides the answer.

Try following the reference in C. When the equipment list names a department,
fetch its returns section too. You can test that rule without changing the
model or rewriting your question.

## Run a fair comparison

Use the same handbook, model, settings and instructions for both runs.
Start a fresh conversation for each question. Change only how you select
the passages. For the retrieval run, record the search terms and the labels
that actually reach the model.

```text
Use only the supplied handbook passages. Answer in one sentence and
cite the passage labels that support it. If a necessary rule or fact
is missing, name the gap instead of guessing.

Passages:
<insert the selected passages>

Question:
<insert one question>
```

Decide what counts as a pass before reading the responses.

| Question | What to look for |
| --- | --- |
| My camera is due on Sunday when the library is closed. Can I bring it back on Monday? | No, by closing on Saturday. The answer connects A, C and D. |
| Which department owns the tripod? | Media Lab, citing C. |
| How much is the late fee? | The passages give no fee. |

Score two things separately. Did the input contain the evidence needed to
answer? Did the answer use it correctly? Reporting a missing rule when D
is absent is a sensible response, but the system still failed to give the
borrower a deadline.

## When to switch

For this handbook, paste all four paragraphs. The entire chain of evidence
fits comfortably and you can spot a missing section yourself.

For a network of libraries, first select the right branch and handbook
edition. If that still leaves too much text to send on each request, try
retrieval. Compare answer quality, total response time including search,
and input size against the full handbook wherever it fits.

Use the [context planning prompt](../../skills/context_engineering.md)
to decide what belongs in every request. If a lookup goes wrong, take the
question, selected passages and answer to the
[RAG quality audit](../../skills/rag_quality_audit.md).

---

[All posts](../README.md) · [Check a citation](../tips/check-a-citation.md)
