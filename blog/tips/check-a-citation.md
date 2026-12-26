# A real quote can still support the wrong answer

“Can I take my bike on the 08:15 train?”

Suppose an assistant answers yes and quotes the first sentence of this
fictional timetable.

> **Bicycles.** Bicycles travel free on all services. On weekday
> departures before 09:00, only folded bicycles are accepted.

Every word of the quote checks out. It answers a question about the fare.
You asked whether you can board.

## Ask for the rule that could change the answer

For questions about a specific document, add this to your prompt.

```text
Give the shortest passage that supports your answer, with its section
heading. Include any exception that could change the answer in my case.
If you still need a fact from me, ask for it.
```

A useful reply would ask what day you’re travelling and whether the bike
will be folded. For a full-size, unfolded bike on Tuesday at 08:15, the
second sentence rules it out. At 09:00 the stated time restriction no
longer applies. The excerpt says nothing about space availability.

## Check the claim in both directions

First find the quoted words in the original document. Read the next
sentence and any exception it points to. Then change one detail in your
question. If the answer stays the same for an unfolded bike at 08:15 and
09:00 on Tuesday, which part of the rule did it use?

If the assistant only received the first sentence, even a perfect quote
couldn’t settle this. The [library handbook example](../comparisons/context-or-retrieval.md)
shows how to spot that gap in a document search.

---

[All posts](../README.md) · [Keep facts intact when editing](../tips/keep-the-facts.md)
