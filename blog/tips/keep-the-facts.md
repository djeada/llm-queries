# Keep the “if” when you edit with an LLM

You ask an LLM to shorten a note to your cycling club. The new version keeps
the number, both days of the week and even the colour of the bike. Somehow
you’ve just promised six people a ride.

## What changed in the edit?

Imagine you wrote this.

> Just a quick note to let everyone know that if the bearings turn up by
> Thursday, I reckon I can get six bikes ready for Saturday’s ride. That
> includes the yellow one. Yes, *that* yellow one.

Here’s a plausible rewrite.

> The bearings arrive Thursday. I’ll have six bikes ready for Saturday’s
> ride, including the yellow one.

“By Thursday” was a deadline for the parts. Now it’s a delivery
confirmation. “I reckon I can” was an estimate. Now it’s a promise. And the
only line that might get a laugh has gone.

## Give the editor a smaller job

Pick the part that drags and name what has to survive the cut. For this
note, you can drop everything before “if”.

```text
Cut the introductory phrase at the start of the first sentence.
Keep the Thursday condition attached to the estimate of six bikes.
Keep “I reckon” and leave the last two sentences exactly as written.
Return only the edited note.

[Paste the draft here]
```

An edit worth keeping would read like this.

> If the bearings turn up by Thursday, I reckon I can get six bikes ready
> for Saturday’s ride. That includes the yellow one. Yes, *that* yellow one.

Before sending, ask one question of both versions. **What can a reader
count on if the bearings arrive on Friday?** The original makes no promise
in that case. Neither should the edit.

For a longer draft, add a similar question to the
[article revision prompt](../../prompts/text/improve_article.md). Try it on
the sentence a reader is most likely to act on.

---

[All posts](../README.md) · [Start a fresh chat](../tips/fresh-chat.md)
