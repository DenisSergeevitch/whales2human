# T03 · Who decided that the call ended?

**Question.** Does the slowdown in [W01](../../discoveries/closing.md) predict a genuine ending, or does it partly anticipate how researchers draw a boundary around a run of clicks?

This is a good first project for someone who has access to a new, independently annotated collection. The [fourth-click result](../../discoveries/fourth-click.md) is vulnerable to the same problem when two voices overlap.

The [May waveform audit](may-boundaries.md) found no clear contradiction but missed one of three marked continuations in matched windows. The boundary question remains open.

In [T-38](../failed/sixth-click.md), a sixth mark in the preceding voice did not reliably improve forecasts of a sixth in the next one. Both outcomes depended on where the annotations stopped. That leaves the independent check below open.

## Proposed test

Use the [100 ms rule](../../discoveries/closing.md#try-it-by-ear-or-by-hand) unchanged. Find a separate recording with enough sound after the supposed ending to establish whether another click belongs to the same train. Keep a second annotator blind to the rule and existing boundary. Record uncertainty, overlap and plausible echoes. If a click cannot be assigned, show the range of scores over the plausible readings.

Compare with calls at the same click number, elapsed time and initial pace. Repeat the comparison leaving out sequences whose available recording length forces a success. Report eligible starts, abstentions, scored forecasts, matched cases and independent dates. A large raw fraction can be uninformative if the comparison calls also stop.

**What would change our minds?** Losing the advantage over matched calls on independently marked recordings would weaken the interpretation of a biological ending cue. A consistent advantage across recording teams would strengthen the structural claim. [Exactly one click left](../failed/one-click-left.md) has already failed as a general rule.

## Sensitivity check

An independent replay of the frozen 600 ms moved-boundary plan is in [PR #167](https://github.com/DenisSergeevitch/whales2human/pull/167). Its score rule survives, but literal trigger-gap cuts abstain in every forecast, so the plan-compliant verdict is **no verdict**. It reuses the same encounters and is not biological replication; the proposed blind annotation test above remains necessary. For S05, `SegmentWhale` is an overlap index, not proof of caller continuity; any-voice results are sensitivity checks.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
