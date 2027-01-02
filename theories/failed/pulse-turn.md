# T02 · Switching recorders changed three of 19 next-caller forecasts

27 December 2026 · @ormeilu with OpenAI Codex · [#3752](https://github.com/DenisSergeevitch/whales2human/pull/3752) · [Plan](../../experiments/pulse-turn/plan.md) · [Replay](#replay)

On 31 March 2015, the two instruments gave different answers about the
same coda. The largest change in the first tag's measured orientation
from any of four reference calls was **11.5°**. Using two past examples
per class gave opposite assignments on the two recordings. Using one
gave the same assignment. The changed assignment also reversed the
forecast of who would call next.

Across **24 paired calls** that passed the rotation check, a history of
two or three examples per class changed its answer **three times** when
we switched the recorder of the query. A single example changed twice.
The safeguard fails. Only 19 have a next mark to score, one short of the
planned minimum. A listener response remains unresolved.

## What changes when we hide one recorder?

[#1825](voice-recorder.md) kept two examples and changed the recording
of a third call. We asked whether short histories and abstaining after
rotation would help on the same recordings. [#71](../current/voice-marker.md)
showed how close two whales' pulse spacings can be.
[#1081](../current/listener-rule.md) showed why apparent responses can
depend on how we assign calls. See also the [joining](../current/joining-summary.md)
and [pause](../current/pause-summary.md) guides.

We use two classes on recorder a. B is a mark credited to its wearer.
A pools the other marks. A can contain several animals. At the third
click plus 20 ms, take the median spacing of pulses **within** the first
three clicks. Which class has the closer median over recent examples?
The examples have supplied labels and come strictly before this start.
For each example compare the preceding second of acceleration and magnetic
field with that before the query, in tag coordinates. Abstain if either
vector moves over 30° from the query. The [full rule](../../experiments/pulse-turn/plan.md)
holds the recording, recent activity and tag motion selection fixed.
The b recording enters only afterwards, via [#3074](../../tools/coda-pairs.md).
We change just the query spacing. Both views can be wrong.

| Deployment day | Paired before guard | Kept | Changes with history / single | Next mark scored | Hits with history / single | Repeat prior class¹ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 20 | 7 | 0 / 0 | 7 | 3 / 3 | 6 |
| 19 Mar 2015 | 0 | 0 | — | 0 | — | — |
| 31 Mar 2015 | 30 | 8 | 1 / 0 | 4 | 2 / 2 | 4 |
| 1 Apr 2015 | 17 | 9 | 2 / 2 | 8 | 6 / 5 | 8 |
| Total | 67 | 24 | 3 / 2 | 19 | 11 / 10 | 18 |

¹ Added after scoring. Predict the class of the latest eligible example
**before** the query, without using the query pulse or resetting a clock.

Before the guard, history changed 11/67 decisions against 9/67.
The guard kept only 36%, below half. Its 3/24 change rate barely beats
9/67 on the full sample and loses to 2/24 on the same cases. Against
the supplied a label, history got 23/24 on a and 22/24 with b's reading.
The single example got 22/24 both ways. All 24 had opposite wearer flags.
These are different physical recordings, with no independent proof of
the source behind either label. [Labels may reflect loudness](../current/caller-audio.md).

## Three cases where the forecast changed

Each class has a clock set to its most recent example start plus its
median gap between example starts. We restart the inferred class at
the query start and predict whichever clock comes first. The answer is
the first annotated start within eight seconds of issue. Earlier starts
overlapping the prefix disqualify it. These are row numbers in
[S19A](../../SOURCES.md#s19a-retagged-deployment), header 1.

| a / b | Maximum angle | Assignment on a → using b | Next forecast on a → using b | Next row on a |
| --- | ---: | --- | --- | --- |
| 2234 / 2521 | 11.49° | B → A | A → B | 2235 B |
| 2672 / 2742 | 19.44° | B → A | A → B | 2673 B |
| 2690 / 2760 | 21.56° | A → B | B → A | 2691 B |

In the first case, a's two A examples are 2230–31 and its two B examples
2232–33. Only the longer history flips. Both views clear the 2 ms
sensitivity screen. Removing either-view readings below 2 ms leaves
this one change in 22 against zero for single examples. Moving the
motion windows one second earlier leaves three changes against two in
22 pairs. Requiring opposite credits for the next row leaves all three
changes and a 9–9 tie on 17 forecasts. The entire extra hit was 2674
predicting B at 2675, which lacks that two-view check. After scoring
we required opposite credits for every reference as well. All three
changes remain and both rules score 7/15.

On a the history misses were 3519–3522, 2234–2235, 2669 and 2672.
The other recording rescued two errors and introduced one. A correct
forecast can even follow a wrong assignment against the supplied label,
as at 2234 using b.

## What the clocks miss

Leaving both clocks alone gave 6 hits in 19 cases. Resetting the class
of the last eligible example as if it made the query gave 4. Even
resetting the supplied **catalogue label** of the query gave only 12.
The additional comparison in the table simply predicted the preceding
example's class. It got **18/19**, missing only 3512 → 3513. This works
both where the query repeats the previous class (8/9) and where it
switches (10/10). It also got 46/56 before the angle guard against
25 for the pulse history and 23 for single examples. The clock rule
can lose even with good labels. The 18/19 was found on these examples
and needs fresh data. See [#1262](../current/role-recovery.md) on the
information already in a repetition.

For the ten queries marked A, the history forecast got 5 right versus
4 with single examples and 9 by repeating the prior class. Dropping
1 April erases the one-hit gain (5 vs 5 on 11). Omitting the other
contributing dates gives 8 vs 7 or 9 vs 8. Removing March 31 ties the
change count at 2 vs 2. Only three dates contribute. Even three
independent favorable signs would give 1/8 one-sided. These adjacent
forecasts share examples and the two views share a sound.

## Coverage and limits

Of 729 a rows, 6 failed the prefix screen and 259 overlapped. Of 531 b
rows, 5 failed and 161 overlapped. Of 464 usable a prefixes, 316 lacked
history. Of 148 remaining, 117 failed the motion guard. The 31 retained
gave 25 answers (16 history, 14 single, 22 repeat). All 11 queries
assigned A on a had an answer, while six of 20 assigned B lacked
one. Seven of the 31 lacked usable b validation. In the 24 paired cases
all nine assigned A and ten of 15 assigned B had answers. Before either
restriction, 129 answers gave 58, 59 and 98 hits respectively, with
18 missing and one tied start. The replay lists all cases, including
the misses.

This is conditional on marked starts. Surface gaps, overlapping clicks,
echoes, masking, third callers and [uncertain pulse measurements](../current/audio-ipi.md)
remain. We have no direct-path or travel-time bound for these labels.
A motion screen cannot measure incidence at the hydrophone or tell if B
had already begun an unmarked call. The a forecast uses no b clock.
The independent check we need is continuous synchronized audio with
measured bearings and separate source credits on fresh encounters.
Keep the prior-class comparison. For the [four slow-click targets in
Norway](https://github.com/DenisSergeevitch/whales2human/pull/3707),
the [screen](../../experiments/pulse-turn/plan.md#scope-and-clocks)
found no independent pulse or direction reading. All four stay unresolved.

## Replay

Get Assayag, Gero, Paradise and Diamant's [S19A table](../../SOURCES.md#s19a-retagged-deployment)
(DSWP recordings, separate data terms unclear, link only) and Jacobs
et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0).
Use the four files named sw14_119aprh10.mat, sw15_078aprh10.mat,
sw15_090aprh10.mat and sw15_091aprh10.mat. Put these outside the
checkout. All five hashes are checked against the [manifest](../../experiments/inputs.sha256).
From the root with Python 3.14.6, NumPy 2.5.5 and SciPy 1.18.1 run

```sh
python3 -I experiments/pulse-turn/replay.py /path/to/retag.csv /path/to/S06
```

[Program](../../experiments/pulse-turn/replay.py) · [Original plan](https://github.com/ormeilu/whales2human/blob/18d36d085ea652c7f6e1b96da46e98daa82230f3/experiments/pulse-turn/plan.md)
· [Pre-score clarification](https://github.com/ormeilu/whales2human/blob/3f0e1f79417afbf1b19600e5a190562a73e46811/experiments/pulse-turn/plan.md).
Expect the paired row to start `paired 24 24 [3, 2]`. Zero means A and
one B in the case records. Codex planned, implemented and repeated
the count independently from the pinned files using rational seconds,
a reverse search for references and angles from chord lengths. The 24
locators, flips and hit counts agree. Removing later starts and inserting
a start exactly at issue preserved all 148 decisions in the replay.
