# T02 · Late clicks and the wearer's next turn

**REFUTED for the frozen forecast.** At 800 ms from a nonfocal start,
adding a burst of at least two clicks in the last 300 ms raised equal-date
Brier loss from 0.189690136 to 0.190295340. None of ten date deletions
recovered a gain. This retires one forecast on reused annotations. Whether
a whale heard or responded to the caller remains unresolved.

2026-12-22 · @apodgaiko with Codex · [#1306](https://github.com/DenisSergeevitch/whales2human/pull/1306) · [parent](../current/shared-rhythm.md)
· [frozen plan](../../experiments/late-click-load-plan.md)
`8ddcff3935b268fa6798004f0caa2a0dc369c567` · [replay](../../experiments/README.md#late-click-load).

## What was predicted

Given a unique next mark in the following six seconds, will it be the
named tag wearer's call? The next pause and role are unknown at forecast
time. [#1246](https://github.com/DenisSergeevitch/whales2human/pull/1246)
conditions on an observed arrival. [#1294](https://github.com/DenisSergeevitch/whales2human/pull/1294)
checks timing interactions. [Next role](next-role.md) uses an opening
pattern and [T-866](omnibus-voices.md) forecasts the hazard of a start.
This test instead adds late click density after already using prefix count
and recency. A dense burst might keep the floor with the other voices.

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) supplied
the retagged DSWP annotations. Of 3,933 marks, 1,580 fell outside the
ten selected deployments. The remaining 2,353 marks in 92 REC excerpts
included 864 focal starts. Of 1,489 nonfocal starts, seven had invalid
prefixes, 354 had competing starts at onset or through 800 ms and 550
lacked a ready wearer history. Of 578 forecasts, 12/138 dense and 42/440
sparse had no subsequent mark in time. One further sparse target tied.
Missing marks cannot establish silence. All 523 scored targets were
distinct source rows across 48 excerpts. Wearer starts followed 66/126
dense and 196/397 sparse cues. These pooled proportions ignore context.

## A negative fitted slope did not buy accuracy

Each fold trained on the other nine dates. Own recency and previous cycle
scored 0.190386798. Including overlap and recent traffic scored
0.193098834. Prefix count and click recency then gave the strongest
baseline. The dense slope was negative in all ten training folds, but
held-date gain was positive on three dates, zero on one and negative on six.
Gain below means timing loss minus augmented loss. Drop refits the entire
comparison after excluding that date. Misses use ≥0.5 for wearer, for
description only. All individual estimates and outcomes are in replay JSON.

| Date | Wearer | Wearer next / scored | Dense | Timing | Augmented | Gain | Drop gain | Misses |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | SOURSOP | 8/15 | 3 | 0.164729846 | 0.166143058 | -0.001413212 | -0.000567466 | 3 |
| 2014-04-24 | JOCASTA | 9/12 | 0 | 0.115760345 | 0.115760345 | +0.000000000 | -0.000674231 | 1 |
| 2015-03-02 | ATWOOD | 141/303 | 82 | 0.223427018 | 0.223368555 | +0.000058463 | -0.000648567 | 99 |
| 2015-03-19 | FORK | 21/48 | 4 | 0.267413632 | 0.267665858 | -0.000252226 | -0.000672747 | 20 |
| 2015-03-26 | FORK | 51/79 | 14 | 0.220155740 | 0.220955117 | -0.000799377 | -0.000546265 | 24 |
| 2015-04-07 | TBB | 4/15 | 0 | 0.129906722 | 0.130440966 | -0.000534244 | -0.000649024 | 3 |
| 2015-04-10 | SOPH | 18/27 | 14 | 0.173567022 | 0.174541285 | -0.000974263 | -0.000545007 | 6 |
| 2016-04-24 | LADYO | 5/9 | 0 | 0.114481780 | 0.117375602 | -0.002893822 | -0.000360503 | 1 |
| 2016-05-12 | JOCASTA | 2/8 | 8 | 0.283144188 | 0.282567936 | +0.000576252 | -0.000111939 | 4 |
| 2016-05-13 | LAIUS | 3/7 | 1 | 0.204315062 | 0.204134678 | +0.000180385 | -0.000669369 | 2 |

On sw085a line 1688 the burst pulled the forecast from 0.550574 to
0.507299, yet line 1689 was focal. The sparse cue on line 1765 raised
0.638730 to 0.662334, yet 1766 was nonfocal. The two models each missed
163/523 at the descriptive cutoff.

Mean gain −0.000605204, date SD 0.001000772. The approximate one-sided
95% lower and upper limits were −0.001185333 and −0.000025076. The upper
limit and all refits fell below the planned +0.010. Training folds overlap,
two names recur and dates differ in size. The limits are descriptive,
especially near zero. Dropping the 303 trials on 2015-03-02 still gave
−0.000648567. With prior wearer calls finished by caller onset and a
further 300 ms before the target, 316 trials across ten dates scored
0.141144890 versus 0.141205802 (gain −0.000060912).

Within-REC rotations equalled or exceeded the observed gain 74/199 times
(plus-one tail 0.375, mean −0.000976808). Only 14/48 excerpts had both cue
values. Rotation retains local sequences but can break the link between
density and count. It is a diagnostic, not a randomized experiment.

**The number of turns overstates the evidence for a cue effect.** A
post-score support audit found both cue values in only 14/177 pooled
final cells (72 trials). For 227/523 trials no other date supplied that
cell and the frozen rule made no update. Shrinkage and sparse histories
can suppress a useful effect. This result rules out the specified gain
for this procedure, not small effects or a different model.

## Where attribution stops

The [split and exclusions](../../experiments/late-click-load-plan.md)
use source Focal and Name. Role 1 agrees on all selected rows but is
not independent validation. Name identifies the assigned wearer, never
the nonfocal caller. One REC clock removes inter-tag alignment from the
calculation. It does not bound drift, propagation, echo, direct-path
arrival, clipping, missed starts or annotation latency. Prior completion
and the click prefix rely on retrospective segmentation. A common
schedule or an already planned response remains possible.

The [S06-derived release screen](../../experiments/galapagos-ocean/extensions/DOMINICA.md)
is a flag check only. Attachment and disputed credits cannot be settled
from an unflagged row. No movement variables entered the model. These
dates overlap [S01](../../SOURCES.md#s01-dominica-dialogues) and spent
forecasts. Independent arithmetic replay on the same file matched all
IDs and outputs to nine decimals. No threshold was revised. Before
another biological test, seek new continuous paired recordings with
independent onset attribution and both cue values within matched histories.
