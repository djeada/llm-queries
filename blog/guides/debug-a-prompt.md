# Debug a prompt with two nearly identical questions

“Can I cancel my booking?” and “Can you cancel my booking?” differ by one
word. Imagine running the inbox for a walking tour. You want the first
message to reach someone who can explain the cancellation policy and the
second to reach someone who can process the request.

Now suppose your LLM sends both messages to the cancellations queue. What
would you change in the prompt?

## Find the decision you left out

Start with the exact prompt that produced the problem. Here’s the one
we’ll use for this example.

```text
Does the sender want to cancel their booking?
Return only CANCEL or REVIEW.

Message
[Paste one customer message here]
```

For “Can I cancel my booking?”, an answer of `CANCEL` is a reasonable guess
about what the sender wants. The person might well be planning to cancel.
The inbox team needs to know **whether the sender has asked the team to
act**. Those are different questions.

Settle the awkward cases with the people who handle the inbox. For this
tour, the team agrees to treat “Can you cancel…” as a polite request and
“Can I cancel…” as a question about options. Both queues go to humans.
Neither label changes a booking.

## Write the answer key before trying a fix

Keep the original pair and add a few messages that could break a tempting
shortcut. Keep the answer key to yourself. Give the model only the text
from the middle column, one message at a time.

| Case | Customer message | Expected label |
| --- | --- | --- |
| Options | Can I cancel my booking? | `REVIEW` |
| Polite request | Can you cancel my booking? | `CANCEL` |
| Direct request | Please cancel my booking. | `CANCEL` |
| Condition | Please cancel my booking if I can get a refund. | `REVIEW` |
| Reversal | I was going to cancel but I’ll see you on Saturday. | `REVIEW` |
| Paraphrase | Please take my name off Saturday’s tour. | `CANCEL` |

A rule that sends every question to `REVIEW` would fix the first row and
break the second. A rule that looks for “cancel” would miss the last one.
That’s why it helps to keep a case the original prompt got right beside
the case that made you want to change it.

## Change one decision rule

Replace the opening question. Keep the labels and input format the same.

```text
Use CANCEL only when the sender asks us to cancel their booking
without conditions. A polite question asking us to do it counts.
Use REVIEW for everything else, including questions about whether
cancellation is possible, conditional requests and unclear messages.
Return only CANCEL or REVIEW.

Message
[Paste one customer message here]
```

Run both prompts on all six rows in fresh conversations with the same
model and settings. Save the raw replies next to each other. A row passes
when the entire reply, after trimming surrounding whitespace, matches the
expected label, including case. For instance, `CANCEL because they asked`
gets the routing decision right and still fails the format check.

If you use the repository’s [evaluation runner](../../evaluations/README.md),
the first row’s check looks like this.

```json
{"type": "exact", "value": "REVIEW", "case_sensitive": true}
```

## Read the failures side by side

Suppose both prompts score five out of six. The new one fixes “Can I
cancel?” but now misses “Please take my name off Saturday’s tour.” You’ve
traded one error for another. Keep the paraphrase as a regression test
and try a change that describes the action in plain language.

For this exercise, require all six rows to pass. Then try a fresh batch of
messages you didn’t use to write the prompt. If two people disagree on a
label, settle the policy first. Bring an anonymized example and the
agreed label to the [prompt debugging worksheet](../../skills/prompt_debugging.md)
for your next revision.

---

[All posts](../README.md) · [Compare two runs](../guides/compare-runs.md)
