# T02 · Which exchanges passed the tempo test?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory audit of
[@yesetsissenov's #269](https://github.com/DenisSergeevitch/whales2human/pull/269)
for [shared rhythm](../theories/current/shared-rhythm.md).
[Plan and amendments](tempo-controls-plan.md) · [Replay](tempo_controls.py).

**The development test passes with the code's selection and becomes
inconclusive with the written exclusion.** The
[code at 36a496e](https://github.com/yesetsissenov/whales2human/blob/36a496e56ee5e73e800b39383dcf37a2aa4f200a/experiments/tempo_following.py)
gives the reported improvement on all seven dates. But in **459 of
1,018 pairs**, a coda assigned to another role started before the
cue and ended during it. Applying the
[written exclusion](https://github.com/yesetsissenov/whales2human/blob/36a496e56ee5e73e800b39383dcf37a2aa4f200a/experiments/tempo-following-plan.md#definitions)
leaves 559 pairs. The improvement grows, yet shuffled cues also do
better. The date shuffle gives **0.00699** against a maximum of
**0.00238**. Under [#269's decision rule](https://github.com/yesetsissenov/whales2human/blob/36a496e56ee5e73e800b39383dcf37a2aa4f200a/experiments/tempo-following-plan.md#score-split-and-decision)
this is **inconclusive**. Both versions meet the other criteria:
positive mean gain, gains on at least five dates and a positive
pooled slope. The threshold is .05 divided by the 21 planned tests.

## What overlapped?

A coda is a series of clicks. On CSV line 10 in `sw061b001_124`,
role 2 starts at 149.4538 s and ends at 150.3249697 s. Role 1's
line 9 runs from 149.3956 to 150.2403333 s. They overlap for
**786.53 ms**. The selector accepts 10 → 12 because line 9 started
before 10 and finished before its end. Line 9 also supplies the
previous tempo of the role that returns on line 12.

The [automated review identified this gap](https://github.com/DenisSergeevitch/whales2human/pull/269#discussion_r4994618659).
The [maintainer requested an effect check](https://github.com/DenisSergeevitch/whales2human/pull/269#pullrequestreview-6432721605).
We checked its size after freezing the amendment in `28c0ecb`.
The [later selector](https://github.com/yesetsissenov/whales2human/blob/ee56933e337da36504ae5596c27fb314441f2949/experiments/tempo_following.py#L72-L74)
has the same `busy` condition. It rejects a start during the cue or a
call continuing past its end. It misses the case on line 9.
Use onset plus the sum of annotated gaps for the end. Reject any
other local role intersecting the cue, including a common endpoint.
All 459 newly excluded pairs have positive overlap. For the earliest
intersecting voice the median is 636.79 ms, from 0.0205 to 1,268.575 ms;
435 last at least 100 ms. Treat tiny differences as uncertain. The
reply role's own history crosses cue onset in **406** cases. In four
of these it is the second overlapping mark. Every history had ended
by the actual prediction time, the reply onset.

## Same forecast, two samples

The [S01 dialogue table](../SOURCES.md#s01-dominica-dialogues) by
Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project
supplies 2,491 codas (13,973 marked clicks, 103 recording IDs) on the
seven development tags. Shane Gero and the DSWP team collected and
annotated the recordings. We use `Whale` as a local label. At the
marked reply onset, given its label, predict the
natural log of the mean gap in seconds for the first other-role start
within 10 s after the cue ends. The baseline uses that role's previous
tempo, recent activity and the delay to this start. Add the cue's log
mean gap. Fit ridge regression on six dates and predict the seventh.
Average squared error within each date, then weight dates equally.
Positive gain means lower error with the cue.

In date order below, score `106a`, `114b`, `119a`, `061b`, `078a`,
`085a` and `090a`. Keep all recording IDs from a date together.
Exclude the other views `106b`, `114a`, `119b`, `078b`, `078c` and
`090b` from both fitting and scoring. No later dates. These are the
same development encounters examined in [#277](../theories/failed/background-tempo.md).

| Date | Original pairs | Removed | Left | Original gain | Left, original fits | Left, refitted |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 38 | 12 | 26 | .012303 | .017678 | .025943 |
| 2014-04-24 | 18 | 9 | 9 | .004788 | .005739 | .012754 |
| 2014-04-29 | 11 | 3 | 8 | .026607 | .036017 | .040753 |
| 2015-03-02 | 581 | 245 | 336 | .002750 | .006791 | .005425 |
| 2015-03-19 | 78 | 32 | 46 | .001197 | .000216 | .001012 |
| 2015-03-26 | 190 | 102 | 88 | .000401 | −.000515 | .000949 |
| 2015-03-31 | 102 | 56 | 46 | .004368 | .001940 | .002914 |
| Equal dates | 1,018 | 459 | 559 | **.007488** | **.009695** | **.012822** |

Baseline → augmented error: .134739 → .127252 originally and
.190005 → .177184 after refitting. Pooled slopes: +.11714 and
+.13857. The three 2014 dates contribute 88.5% of the sum of refitted
date gains on just 43 pairs. Dropping each date's score at fixed
fits leaves .004301–.008669 originally and .008166–.014800 refitted.
Dropping the largest recording, `sw061b003` (321 or 180 pairs), leaves
.007373 or .012161. Pair wins/losses: 555/463 and 321/238.

In order, exclusions before → after: invalid cue 7 → 7, competing
role 701 → 1,222, no marked start in time 615 → 569, missing or
invalid history or invalid reply 150 → 134. Of the 521 newly flagged
cues, 62 were already excluded later. There were no tied first starts.
The 60 and 51 recording IDs contributing pairs need not represent
separate encounters. No inference of silence follows from missing marks.

## Which cues can trade places?

Keep the reply, baseline and cue click-count class fixed. Refit each
time. First shuffle across the date as in #269, then within a recording
ID (REC), then within REC and cue role. Also shift the cue values
cyclically within the last groups in start order. Medians use the first
1,000 draws. Each tail counts gains at least as large as observed.
Fractions add one to both numerator and denominator.

| Pairs | Grouping | Movable | Median gain | Tail / 1,000 | Fraction | Fresh tail / 50,000 | Fraction | 95% Wilson interval |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1,018 | Date | 1,017 | .001016 | 0 | .00100 | 7 | .00016 | .00007–.00029 |
| | REC | 1,003 | .005271 | 4 | .00500 | 177 | .00356 | .00306–.00410 |
| | REC, role | 967 | .005276 | 2 | .00300 | 48 | .00098 | .00072–.00127 |
| | REC, role, cyclic | 967 | .005217 | 1 | .00200 | 103 | .00208 | .00170–.00250 |
| 559 | Date | 556 | .004115 | 6 | .00699 | 345 | .00692 | .00621–.00766 |
| | REC | 536 | .008783 | 6 | .00699 | 588 | .01178 | .01085–.01274 |
| | REC, role | 502 | .008823 | 3 | .00400 | 113 | .00228 | .00188–.00272 |
| | REC, role, cyclic | 502 | .008661 | 9 | .00999 | 331 | .00664 | .00595–.00737 |

All dates have movable cues. Preserving REC and role leaves about
70% of the original gain even at the shuffled median. The actual
pairing beats that median after every single date omission (minimum
excess .000746 originally, .001759 refitted; cyclic .000787 and
.001899). The stronger requirement in `92d9431` that **both** role
controls clear .05/21 was unmet in both 1,000-draw runs.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](conversation-borders/README.md) it leaves 92%, and all of it once overlapping calls are left out. Shuffles within a conversation and a role reach the recorded gain in 211 of 999 draws in place of 2, and with the written exclusion in 506 in place of 3. The answer stays inconclusive.

With one versus two exceedances changing the decision, we specified
a separate precision check in `dd20e64`. Its intervals describe
simulation error alone. For the original sample, the role permutation
now clears the threshold and the cyclic interval straddles it. For
the restricted sample, the role permutation straddles it and the
cyclic interval lies above it. Keep the two runs separate. Serial
dependence, selection and local labels limit exchangeability.

## Can repeating replies explain the positive gain?

The original **897** reply rows agree with the count in
[@vezmenov's #277](https://github.com/DenisSergeevitch/whales2human/pull/277).
Of those, 789 occur once, 97 twice, nine three times and two four
times. After exclusion, the counts are 385, 73, eight and one (467 rows).
At fixed predictions, take exactly one cue per reply. Summing each
reply's smallest or largest gain gives attainable extremes because
the choices are independent of one another in this calculation.

| Pairs | Minimum | Average cues per reply | Latest cue | Maximum | Dates positive even at minimum |
|---:|---:|---:|---:|---:|---:|
| 1,018 | .004714 | .005701 | .005889 | .006697 | 6/7 |
| 559 | .009796 | .011144 | .011698 | .012518 | 7/7 |

Thus reweighting alone cannot reverse the mean. Training still
uses every eligible pair. Lines 3210 and 3211 both predict 3213:
their gains are −.11081 and −.00329 originally, −.11946 and +.01485
after refitting. Line 51 → 52 helps (+.53101 originally, +.67110
refitted); 3146 → 3147 hurts (−.21940 and −.25152).

## Limits and replay

The [original shared-tempo check](https://github.com/yesetsissenov/whales2human/blob/36a496e56ee5e73e800b39383dcf37a2aa4f200a/theories/current/tempo-following.md#trying-to-break-the-result)
reported only +.00007 on 1,017 pairs with recent tempo in the baseline.
The author's [later transfer](https://github.com/yesetsissenov/whales2human/blob/ee56933e337da36504ae5596c27fb314441f2949/theories/current/tempo-following.md#transfer-to-three-new-dates)
also reports no reliable improvement with that baseline. That revision
retains the original S01 selector. We did not score the transfer here.
Our shuffles address pairing under the original baseline. They cannot
identify a shared cause. As the [other review thread](https://github.com/DenisSergeevitch/whales2human/pull/269#discussion_r4994618657)
notes, a previous mark does not establish what a recipient heard.
We did not retest that decoy. Local role marks alone cannot separate
animals from echoes or establish sound arrival at the recipient.
We use `TsTo` and gap sums on the same recorder, with no waveform,
movement data, clock calibration or measured paths. Even the gap
from 504 to 505 is only 35.3 microseconds as annotated. The test
conditions on a marked return and its usable gaps. A stronger test
needs new independently localized calls and a forecast frozen before
the other voice starts, with travel time and recent tempo accounted for.

Use Python 3.14.11 and NumPy 2.4.4 for the checked seeds. `S01` below
is the path to `sperm-whale-dialogues.csv` at revision `7228c8e` in
the linked source ledger. The script verifies the full SHA-256. The
paper has CC BY 4.0 terms; the data repository has no separate license
listed at that revision. Supply the CSV separately.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/tempo_controls.py "$S01" --precision --details
OPENBLAS_NUM_THREADS=1 python3 -I experiments/tempo_controls.py "$S01" --closed --precision --details
```

`case` gives cue, reply and history CSV lines (header = 1), tie and
unfinished flags, the five baseline features in plan order, cue, target,
both predictions and gain. `removed` gives cue, reply, earliest competing
mark and original gain. `draw` gives seven date gains; `batch` gives
exceedances and the minimum, mean and maximum difference from observed
over 250 draws. Omit `--precision` for the first run alone.

OpenAI GPT-6.3 Astra implemented the audit and a separate local check
using integer timestamps, SQL selection and standardized least squares.
It matched every inclusion and exclusion, both sets of predictions,
56,000 draw-by-date scores and all 1,600 batch counts and summaries.
Decimal subtraction changed the logged delay by up to 1.19 × 10⁻⁸
at 504 → 505; the counts stayed fixed. This checks arithmetic on the
same annotations. T02 remains open.
