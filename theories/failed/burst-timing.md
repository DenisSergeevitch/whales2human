# A pause rule missed the May agreement target

[T02 · Shared rhythm](../current/shared-rhythm.md) · @ZabelinK with OpenAI Codex ·
2026-12-21 · [Method and replay](../../experiments/burst-timing.md) ·
[Prediction](../../experiments/burst-timing-plan.md)

We asked whether a pause could stand in for the marked beginning of a call in
[@weals-theater’s #794](https://github.com/DenisSergeevitch/whales2human/pull/794).
We rebuilt the click stream from the same annotated coda rows that define
those beginnings. Pooling clicks removes the row boundaries but preserves
the selection of clicks into codas and their assigned roles. Close agreement
is therefore expected. This check cannot tell us how a whale recognizes a
call or how to find one in raw audio.

## What failed?

We predicted that replacing the three opening inputs would change the
forecast gain by at most 0.2 nats per 1,000 forecasts on each May date.
On **May 20** the substitute scored **better by 0.298**. Four openings
in one clip account for all 12 lost flags. None preceded a marked wearer
start in the target window. On May 23 all inputs agree and both forecasts
lose. Keep #794’s negative verdict. Neither date distinguishes what a
whale might be listening for.

A different cutoff cannot give exact agreement on that May 20 clip.
At 128.0 and 128.2 seconds, each cue window has two nonwearer clicks and
the same longest gap into a click. Only the first window contains an
annotated opening. Every fixed gap cutoff gets at least nine flags wrong
in the clip. Some wearer labels overlap elsewhere in that recording.

## What survives on seven later S19A dates?

At each eligible time, ask whether the wearer starts in the next 200 ms.
The cue is an annotated nonwearer opening 200 to under 800 ms ago.
Call the first pooled nonwearer click an opening, then require a pause
of at least 0.608928 s since the preceding pooled nonwearer click.
Any **minimum threshold** from 0.545263 to 2.145515 s gives the same
recent flag at every eligible grid origin. Longer pauses still qualify.

At the training choice the rule missed 12 of 285 assigned openings and
added two. Those errors never changed the flag at an eligible clock.
The two versions mark the same 169 of 4,235 forecasts, including 22
wearer starts. Two tags supply 18 of those 22. Replacing the other
opening inputs changes 15 older counts. The equal-date gain falls
from 1.131 to 1.126 nats per 1,000 forecasts with weights held fixed.

These recordings cannot distinguish the two versions of the recent cue.
That would require independently assigned boundaries and many cases
where the cues disagree during eligible waits. Overlapping callers,
missed sounds or a different recorder could all change the gaps.
