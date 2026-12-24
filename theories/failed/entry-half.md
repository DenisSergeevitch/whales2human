# T02 · An entrance late in the gap did little to predict click three

When another marked voice began between the first two clicks of a coda,
did the ongoing voice delay its third click if the entrance came late?
**Retire the 5 ms adjustment.** Simply repeating the first interval missed
by 26.798 ms on average across dates. Adjusting for the entrance missed by
26.721 ms. Moving entrance labels to neighboring cases did better at
26.489 ms. The small improvement depended on two cases on April 29.

[@ignatnikitenko, #1344](https://github.com/DenisSergeevitch/whales2human/pull/1344)
with Codex · [Plan 662cf06f9](../../experiments/entry-half-plan.md) · exploratory.

[#231](within-gap-phase.md) tested the same early/late 5 ms rule on the
same seven S01 development dates. Both voices were already clicking.
On the six dates with follow-up, repeating B's last gap beat the rule.
Here A **starts a new coda inside B's first gap**. A better result here
would suggest testing whether a new entrance carries more timing information
than a click in an ongoing series. The two studies also differ in how much
of B's rhythm is available, so they cannot isolate that distinction.

Unlike [T-11](overlap.md), this asks about direction within an opening.
Unlike [#328](overlap-gap-repair.md), the target is in the same coda.

## From entrance to forecast

At B's second click, repeat B's first interval. Subtract 5 ms if A began
in the first half, add 5 ms if in the second. A late entrance might leave
less preparation time. But B was already clicking before A entered and
could have planned the entire rhythm. First intervals averaged 350.44 ms
in 135 early cases and 358.77 in 147 late ones. The cue itself uses this
interval, so these groups cannot isolate an effect of A.

All rows use one development view per date. REC counts are annotation
excerpts, with unknown continuous coverage. Errors are mean absolute
milliseconds. Shift gives each case the previous sign within REC in B
start order, wrapping around. This retrospective control preserves
B's intervals and local sign frequencies but changes only 128 decisions
(12 excerpts have just one case).

The last two columns are controls added after scoring. They always
subtract or add 5 ms to B's first interval regardless of A's entry time.

| Date | View | REC | Codas | Scored | Repeat | Entry | Shift | Always −5 | Always +5 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|2014-04-16|106a|8|107|8|18.658|18.658|16.644|15.394|22.408|
|2014-04-24|114b|6|50|4|36.794|39.294|39.294|31.973|41.794|
|2014-04-29|119a|8|95|2|17.337|12.337|12.337|12.337|22.337|
|2015-03-02|061b|23|1284|153|29.426|30.503|29.967|27.351|32.091|
|2015-03-19|078a|8|185|20|43.285|43.611|43.483|41.785|45.309|
|2015-03-26|085a|27|436|60|23.109|23.806|23.653|20.288|26.461|
|2015-03-31|090a|23|334|35|18.979|18.837|20.046|16.386|22.029|
|Equal-date mean| | | | |26.798|26.721|26.489|23.645|30.347|

Of 3,840 rows, 1,349 were outside these views. Five lacked a positive
first gap, 2,200 had no marked other-role start strictly inside and four
had two. All 282 remaining B openings had a third mark (zero missing
in either half). The adjustment helped 120 and hurt 162. In sw061b001_124,
CSV lines B13/A14, A began 180.9 ms into 326.062 ms. B shortened the next
gap to 311.7551 ms. Adding 5 ms raised error from 14.3069 to 19.3069 ms.
At B9/A10 the early prediction missed in the opposite direction.

The 282 cases across seven dates cleared the planned minimum of 30 total
across at least four dates. The 0.077 ms gain
missed 1 ms and lost to rotation. Leaving one date out gave −0.743 to
+0.507 ms (minimum without April 29, +0.270 without the largest date,
March 2). Excluding 11 entries within 5 ms of either edge or the midpoint
left 271 cases and +0.186 ms against repeat, still behind rotation.
This checks boundary sensitivity among selected cases only. The seven
dates may share animals and do not support a species estimate.

## Does B tend to shorten the gap anyway?

Pooling cases within each half, B's second gap averaged 20.2 ms shorter
than its first for early entries and 20.1 ms shorter for late entries.
Always subtracting 5 ms beat the entry rule on six dates and tied it on
April 29, when both entries were early. The general shortening in these
openings was much larger than the difference between halves. These
checks use the same 282 cases and were added during review.

## What was actually measured

Gero and the Dominica Sperm Whale Project collected and annotated these
recordings, curated by Sharma, Gero and colleagues ([S01, Sharma et al.
2024](../../SOURCES.md#s01-dominica-dialogues), revision 7228c8e).
Use the linked dialogue CSV only. Separate redistribution terms are unclear.
All tags, S06 sensors and S19A reannotations stay with their dates. No
other views, partial dates or spent test dates enter. No training or holdout.

TsTo and intervals are seconds on one recorder per excerpt. Local roles
draw on published acoustic assignments. We cannot verify two sources,
attachment, direct peaks, echoes, competing clicks, clipping or masking
from rows. Sample rate, filtering delay, clock drift and propagation to
B are unbounded here. No cross-clock alignment is assumed. A delayed
path could reverse the apparent order. We abstain on hearing, individual
identity and reaction in every case. Missing marks cannot establish silence.
New synchronized tags with independently localized calls, pre-entry
movement and measured arrival bounds could test this on actual recipients.

## Replay

From the repository root with the linked file one directory above it, run

```sh
python3 -I experiments/entry_half.py ../s01.csv
```

The [script](../../experiments/entry_half.py) verifies SHA-256 and prints
each excerpt's first and last marked start in ms, every source line pair,
correction and five errors. A prefix-only check reproduces every decision.
A second scan starts from A, compares distances to both endpoints in
seconds and checks every gain via a clipped linear formula. Both agree
on all 282. This checks arithmetic on reused annotations. No manual picks.
