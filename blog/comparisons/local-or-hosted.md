# Local or hosted LLM? Count the corrections

A conference starts tomorrow. You have 100 session listings to turn into
schedule cards. A model on your laptop can do the job, and so can a hosted
API. Which one would you use if every card had to be ready by breakfast?

Start with the work left over after the model finishes. A cheap batch can
get expensive when the editor has to reopen the source for every tenth card.

## Decide what you would publish

Suppose the organizer sends this update.

> The field recording workshop has moved from Studio 1 to Studio 4.
> Doors open at 13:30. The session still starts at 14:00.

Ask each model for the session title, room and start time. The expected card is
`Field recording workshop | Studio 4 | 14:00`. A card showing 13:30 looks
perfectly reasonable on its own. You catch the mistake only by comparing it
with the update.

Build a small set of listings with room changes, multiple times and a few
missing details. Agree in advance that a missing room should read `TBD`.
Count a card as accepted only if all three fields can go straight into the
schedule without an edit.

## Check what each option requires

Here, **local** means running the model on the laptop. **Hosted** means
sending the listing to an external service for inference.

| Constraint | Local | Hosted |
| --- | --- | --- |
| Venue has unreliable internet | Try a full run offline with the model already installed. | Test from the venue or finish the batch before travelling. |
| Listings include private speaker notes | Check what the app stores and sends, including logs. | Send only approved fields. Rule out the service if the required material cannot leave the device. |
| Schedule has a firm deadline | Time a cold start and a full batch on the actual laptop. | Time the same batch including network delays and retries. |

Eliminate any option that fails a requirement. For the rest, use the same
listings, instructions and review criteria. Record which model and settings
each setup used. If the models differ, the comparison tells you which setup
works for the conference. It cannot isolate the effect of hosting.

## Put a price on a correction

Here’s a hypothetical budget for 100 cards. The costs and acceptance rates
are illustrative. Replace them with your own figures.
Assume the editor costs $30 an hour, checks the batch in ten minutes and
needs two extra minutes per rejected card. Every correction succeeds.

| Cost or outcome | Local | Hosted |
| --- | ---: | ---: |
| Batch charges plus a share of setup and upkeep | $3 | $8 |
| Initial review of all cards | $5 | $5 |
| Accepted without editing | 90 | 97 |
| Corrections at $1 each | $10 | $3 |
| **Total for 100 publishable cards** | **$18** | **$16** |
| **Cost per finished card** | **18¢** | **16¢** |

The hosted run costs $5 more up front and saves seven corrections. At two
minutes each, that frees up fourteen minutes and saves $2 overall.

Now give the editor a quicker way to fix a room number. At **one minute per
correction**, the same batch costs $13 locally. Hosting now costs $14.50.
The choice flips without either model improving.

## What to measure first

Time a handful of real fixes. If most take seconds and a few require a call
to the organizer, record those separately. Include the wait for replies when
you check the deadline. For the budget, count staff time, local hardware
and power, service charges, and each setup’s share of maintenance.

Use the [local model selection worksheet](../../skills/local_model_selection.md)
to record both runs. If the laptop is a contender, the
[local setup guide](../../local_setup_guides/local_models_intro.md) walks
through fitting a model and its context into memory.

---

[All posts](../README.md) · [Score two runs](../guides/compare-runs.md)
