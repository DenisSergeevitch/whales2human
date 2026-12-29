# Can a common clock produce too few quick starts?

**Yes.** Two whales that never hear each other can meet rule A.
The ten original examples allowed each start to move by up to 0.25 s.
Each missed at least one of the five recorded numbers. With **±0.8 s
and 40% participation**, chosen after seeing the results, all five
fell within their separate ranges in panels of about 500 pairs.
With [about 1,380 pairs](#more-pairs), close to the recorded 1,398,
one number was on the edge when self-overlap was forbidden. The
combination was unusual at both sizes. This [counterexample](#a-wider-spread) shows why
the shortage alone cannot establish that one whale waits for another.

28 December 2026 · @rocketmandrey with OpenAI Codex.
[Plan](plan.md) at d9ed679a6, [implementation note](plan.md#implementation-note-28-december-after-the-original-replay-only)
at 5d4f34db0 before simulations. Exploratory. The published scores
and a suggestion that a shared clock could give about 0.5 before
the cut were known. This challenges an interpretation of
[@siriusfreak’s T-124](../../theories/current/reply-gap.md). Its
planned verdict A and the separate 2018 verdict stand.

## Recorded starts

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica
Sperm Whale Project audio as tabulated by Assayag, Gero, Paradise
and Diamant. No new sound or animals. The [original program](../reply_direction.py)
excludes sw133b, 102 double credits and 84 focal codas off voice.
It keeps 1,220 checked and 17 unchecked wearer codas plus 2,353 other
codas on 22 tags. Four of 14 dates initially lack ten pairs each way.
A date can have several tags of the same encounter.

**W** means the wearer starts next, **N** the other role starts next.
Count consecutive opposite-role starts 0–2 s after the preceding
coda ends. Compare with permuting each role’s own start intervals
and durations within calling bouts. Numbers in brackets resample
dates. [Counts, exclusions and each date omitted](replay.txt).

| Which codas enter | Dates | W observed / expected | W ratio | N observed / expected | N ratio |
|---|---:|---:|---:|---:|---:|
| Original | 10 | 144 / 291.800 | 0.493 [0.356, 0.612] | 144 / 287.261 | 0.501 [0.315, 0.617] |
| Drop close other calls and reapply the date rule | 8 | 130 / 192.237 | 0.676 [0.452, 0.817] | 133 / 189.345 | 0.702 [0.404, 0.842] |
| Same cut on all original dates | 10 | 139 / 201.870 | 0.689 [0.499, 0.836] | 139 / 199.463 | 0.697 [0.423, 0.829] |

The cut removes 446 other codas within 0.5 s of a wearer onset on
either side, including those without a pulse interval. On the ten
dates 421 of 2,193 are removed. April 24, 2014 and April 7, 2015
then fall below the threshold. The addendum reports 0.67 and 0.70
from a different implementation. Using the main scorer with its own
random stream for this cut gives 0.676 and 0.702. With separate
[shuffle code](score.py) the corresponding numbers are 0.677 and
0.704, against 0.496 and 0.504 before deletion. These small numerical
differences do not affect the comparison. The unfiltered N lower
endpoint is 0.31461 here (printed as 0.315 by the scorer and 0.32
on the original page). March 2, 2015 supplies
69 of 144 W turns. Omitting it gives 0.455 and 0.418 before deletion,
0.606 and 0.539 after it.

## Why the clocks can pass

A common opportunity starts both whales with independent jitter.
Their next opportunities are usually several seconds later. The
shuffle breaks the alignment but keeps the long intervals. It moves
some starts out of overlap into the two-second window, raising the
expected count. Neither animal sees the other's schedule. With every
opportunity taken, deleting close starts removes the entire other
role in shared blocks. Even independent schedules show why a new
comparison is needed after this selection. Their ratio rises from
about 1 to 1.16 when the shuffle can put close starts back.

Each row uses 200 artificial panels of ten dates with four blocks
of 32 opportunities per date. The spacing library draws from 1,043
screened wearer intervals (median 4.447 s). A deliberate stress
test leaves 927 (median 4.583 s) by requiring room for two more
seconds of recovery. **q** is each animal’s probability of taking an
opportunity. **Shared** is the fraction of blocks with one underlying
clock. Fitted fractions use the frequency of close onsets alone. The
ratios pool counts. A counts panels with both ratios below 0.8, both
date intervals below 1 and a log difference interval including zero.
These are simulation frequencies under chosen assumptions. The
synthetic panels have different numbers of calls from the recordings.

| Library | Shared | q | W, N | A / 200 | W, N after cut | A / 200 after cut |
|---|---:|---:|---:|---:|---:|---:|
| Wearer | 0 | 1 | 1.002, 1.005 | 0 | 1.162, 1.167 | 0 |
| Wearer | 1/2 | 1 | 0.546, 0.543 | 176 | 1.166, 1.161 | 0 |
| Wearer | 1 | 1 | 0.086, 0.083 | 180 | no pairs | 0 |
| Wearer | 0.032 fitted | 1 | 0.967, 0.976 | 0 | 1.160, 1.170 | 0 |
| Wearer | 0.261 fitted | 1/2 | 0.776, 0.773 | 74 | 0.924, 0.921 | 5 |
| Longer recovery | 0 | 1 | 0.993, 0.993 | 0 | 1.150, 1.155 | 0 |
| Longer recovery | 1/2 | 1 | 0.531, 0.526 | 183 | 1.161, 1.154 | 0 |
| Longer recovery | 1 | 1 | 0.044, 0.044 | 179 | no pairs | 0 |
| Longer recovery | 0.041 fitted | 1 | 0.956, 0.961 | 0 | 1.152, 1.162 | 0 |
| Longer recovery | 0.271 fitted | 1/2 | 0.748, 0.749 | 100 | 0.887, 0.889 | 12 |

[All five comparisons and central 95% simulation ranges](clocks.txt).
With ±0.25 s and half the blocks shared in the wearer library,
57–60% of other starts were close, against 19.2% on the tags.
Both half-shared illustrations cover both unfiltered ratios. Neither
covers the close fraction or either filtered ratio. With occasional
skips, some other calls survive on the common clock. Even the fitted
long-recovery case, right on the 100/200 threshold for A, misses both
unfiltered ratios and the filtered W ratio (range 0.715–1.053). A
failure here does not rule out every common schedule. No model of
echoes, missing starts, several other callers, tag motion or distance
was fitted. The data identify neither a hidden clock nor avoidance.

## A wider spread

**Chosen after the original result.** An auditor suggested a shared
clock for every block, with each whale independently taking 40% of
opportunities and starting up to 0.8 s early or late. We knew the
approximate ranges before writing the [follow-up plan](wide-plan.md)
at d7394c671. We drew 200 new panels per version. The original 0.5 s
margin between duration and spacing lets a whale start before its
own coda ends 115 times in 204,888 starts. Requiring 1.6 s of room
prevents that (0 in 204,880, with 1,026 eligible spacings).

| Summary | Recorded | 95% of panels, original margin | 95% of panels, no self overlap |
|---|---:|---:|---:|
| Close fraction | 0.192 | 0.172–0.244 | 0.178–0.245 |
| W | 0.493 | 0.425–0.702 | 0.368–0.689 |
| N | 0.501 | 0.390–0.697 | 0.398–0.689 |
| W after cut | 0.676 | 0.462–0.812 | 0.411–0.778 |
| N after cut | 0.702 | 0.452–0.805 | 0.431–0.815 |

[Rule A passed](wide.txt) in 186 and 174 panels respectively before
the cut, 177 and 171 after. Both examples cover all five numbers
**separately**. Taken together the recorded values lay farther from
the simulated mean than any of the 200 panels in either run. Squared
Mahalanobis distances were 20.27 and 18.87 against 95th percentiles
of 11.36 and 10.77. This check accounts for how the five measures
move together. It describes these simulations only.

One reason is visible in a contrast picked **after** seeing those
distances. Average W and N, then subtract the original average from
the one after deletion. On the tags the rise was 0.192. The central
ranges were 0.005–0.143 and 0.009–0.143, with no rise that large.
The panels also [retained more dates](check_wide.txt) than the tags.
All started with ten eligible dates and kept nine or ten, against
eight on the tags. The artificial whales have equal opportunities
and the other role on a tag can contain several animals. There is
no estimate here of the actual timing spread or participation.

## More pairs

The first wide panels averaged 502 and 500 adjacent pairs, against
1,398 on the tags (701 W and 697 N). In a [size check](size-plan.md)
planned after those results, eleven blocks per date replaced four.
The [larger panels](size.txt) still had ten dates and 32 opportunities
per block. Column A counts passes before removing close starts.
The range is the middle 95% of simulated N ratios after removal.
The observed N was 0.7024.

| Spacing margin | Panels | Mean pairs before / after | A | N after removal | N at least 0.7024¹ |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.5 s | 200 | 1,387 / 1,072 | 182 | 0.512–0.729 | 17 |
| 1.6 s | 200 | 1,381 / 1,069 | 184 | 0.490–0.702 | 5 |
| 0.5 s | 1,000 more | 1,383 / 1,071 | 905 | 0.506–0.735 | 85 |
| 1.6 s | 1,000 more | 1,379 / 1,066 | 908 | 0.482–0.701 | 25 |

¹ Counts use 133/189.345 before rounding. With the 1.6 s margin a whale
cannot overlap itself. Only N after removal lay outside its range,
by very little (upper ends 0.7016 and 0.7010). Exactly 2.5% reached
the recorded ratio in both runs. The last included order statistic
matters here. With 0.5 s some starts overlap the same whale's previous
coda and all five numbers still fit separately.

The tags retained only 825 pairs (415 W and 410 N) on eight dates,
against ten dates throughout the larger simulations. Matching the
initial pair count leaves that difference. At either margin every
larger panel was closer to the simulated centre than the tags were
on the five measures together. None matched the rise of 0.192 after
deletion. A can pass without a response, but these clocks do not
reproduce the full pattern.

## What the other comparisons measure

- [T-465](../../theories/current/own-cycle.md) by @Takexito asks
  about the wearer's own elapsed time. It counts 135 starts against
  292.84 under rotation and 157.54 at matched elapsed time. This
  accounts for 135.30 of 157.84 missing starts (86%). The remaining
  hazard ratio of 0.78 has a [sensitivity range](../../theories/current/one-whale-ranges.md)
  of 0.60–1.02. Later [alternatives](../../theories/current/own-cycle.md#post-hoc-diagnostics-after-the-second-review)
  give 0.89–0.95 with intervals including 1. This is a different set of
  opportunities. It cannot partition T-124’s 144 starts.
- [#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
  by @vdor reports about 0.55 in a window the length of the preceding
  coda and examines overlapping calls within bouts. [#208](https://github.com/DenisSergeevitch/whales2human/pull/208)
  by @ifgolubev asks for each whale on its own tag. [@lemonleks’s run](../../theories/current/own-tag-reply.md)
  did not get the required two-way timing anchors in development.
  Both proposals overlap the question. Neither gives a second sample
  for the comparison above.
- The [pause guide](../../theories/current/pause-summary.md)
  covers the wider evidence. On independent dates the useful test
  would compare identified incoming calls at the same time since
  the wearer's preceding coda and the same ongoing call activity,
  with both tag clocks checked.

## Repeat

From the repository root at this revision, Python 3.12 and NumPy 2.2.6.
Set D to the data root with the verified table. These commands print
[the original replay](replay.txt), [the simulations](clocks.txt)
and [a post-result check](check.txt), followed by the [wider
clock](wide.txt), [its checks](check_wide.txt) and the [size check](size.txt).

```sh
file="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -IB experiments/reply-wait/replay.py "$file"
python3 -IB experiments/reply-wait/clocks.py "$file"
python3 -IB experiments/reply-wait/check.py "$file"
python3 -IB experiments/reply-wait/wide.py "$file"
python3 -IB experiments/reply-wait/check_wide.py "$file"
python3 -IB experiments/reply-wait/size.py "$file"
```

The third command also runs the published program on the first
half-shared panel with 1,000 shuffles per comparison in place of 32.
Both scorers agree exactly on turns and eligible pairs on each date.
Their ratios differ by less than 0.004 before and after the cut.
The fifth repeats that comparison on the first panel at each wider
clock margin. Pair and turn counts still agree exactly and the
largest difference between the ratios is below 0.006. The sixth
command checks both larger first panels against the same program,
again with identical pair and turn counts on each date.
