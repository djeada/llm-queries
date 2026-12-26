# A first prompt you can check in a minute

You missed the garden club meeting. Someone sent a photo of the whiteboard,
and you’ve typed out the four lines you can read. You need to know what to
bring on Saturday.

> 1. Saturday planting starts at 10 by the shed.
> 2. Jo will bring two spades. Can Sam bring gloves?
> 3. Seeds are already in the shed.
> 4. Update from Jo — one spade broke. Bring one spare if you have one.

You could paste the notes into a chat and ask for a summary. Try it. Then
look for a surprisingly easy mistake to miss. **Has Sam agreed to bring
gloves?**

## Give the answer a job

A summary that says “Jo and Sam are bringing tools” reads well enough to
forward to the group. It leaves you with the same problem you had before.
Do you need gloves? Does the club still need a spade?

A prompt is the message you give a language model. For a first attempt,
tell it who will use the answer, what to do with the notes and how to
handle a missing detail. Paste this whole example into a fresh chat.

```text
I’m coming to the planting session. Turn the notes below into a
packing list for me. Use only these notes.

Start with when and where to meet. Then give me three short lists:
- Already covered
- Bring if possible
- Ask the group

Use later corrections when plans change. Keep open questions open.
Put the relevant note numbers beside each item.

Notes
1. Saturday planting starts at 10 by the shed.
2. Jo will bring two spades. Can Sam bring gloves?
3. Seeds are already in the shed.
4. Update from Jo — one spade broke. Bring one spare if you have one.
```

Here’s an example of a useful answer. Your wording may vary.

> **Meet** on Saturday at 10 by the shed (1).
>
> **Already covered**
>
> - Seeds are in the shed (3).
> - Jo plans to bring the remaining spade (2, 4).
>
> **Bring if possible**
>
> - One spare spade (4).
>
> **Ask the group**
>
> - Can Sam bring gloves? (2)

## Check the two places where a mistake would matter

Read note 2 again. It contains a commitment and a question in the same line.
If the answer puts gloves under “Already covered,” you may arrive empty-handed.
Now check note 4. The invitation to bring a spare is conditional. Turning it
into an assignment changes what the group asked you to do.

The line numbers make these checks quick. They can still be wrong, so follow
each one back to the original words.

## Change one line and try again

Add a fifth note that says “Sam confirmed gloves for everyone.” What should move?
Gloves belong under “Already covered,” with a reference to note 5. The spare
spade should stay exactly where it was.

You’ve just made a tiny test for your prompt. Keep both versions of the
notes. When you try a different model or a shorter instruction, see whether
each answer changes in the right place.

For a longer meeting, adapt the [notes template](../../prompts/text/generate_notes.md).
To practise with a trickier pair of inputs, try
[debugging a booking request](debug-a-prompt.md).

---

[All posts](../README.md) · [Check a citation](../tips/check-a-citation.md)
