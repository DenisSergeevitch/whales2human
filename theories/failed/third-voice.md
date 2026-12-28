# Does a third voice enter on the pair's beat?

[T02 · Shared rhythm](../current/shared-rhythm.md) · [#3862](https://github.com/DenisSergeevitch/whales2human/pull/3862)
· @dKosarevsky with Codex · 2026-12-27 · exploratory

**The model caught 24 of 27 returns after a gap. It missed all 19
first entries into a conversation with only two labels so far.**
These were rare marks. Of 493 alarms for the next second only
32 had a third label. Adding a peak where the pair's projected
beats coincide made probability error slightly worse than using
the two rhythms separately.

Even the answer key is uncertain. Of 54 entry seconds just five
had a linked recording of the incoming series. In the four with
enough history on the other recorder, **the incoming label there
was already active**. Two are previously reported first entries.
Two more were apparent returns after a gap. All four were recorded
on the same date.

## What counts as an entry?

At every whole second after seven seconds of block history, look
back seven seconds. Two distinct local labels must have started
series, with no clicks marked for any other label. Predict whether
a series from outside that pair starts in the next second. A or B
can start again before it. No third voice needs to have appeared
before now. A missing mark does not establish silence.

This changes the question from a [third role next](thirdvoice.md),
a [previously seen listener](third-listener.md) or
[a change of opening shape](third-role-shift.md). The earlier
[third number test](../current/before-third.md) asked about first
appearances immediately after a pair. Here first appearances and
returns can both count and all eligible seconds without an entry
are scored. See also [joining](../current/joining-summary.md),
[#3756](https://github.com/DenisSergeevitch/whales2human/pull/3756)
and [our two-role benchmark](https://github.com/DenisSergeevitch/whales2human/pull/3853).

We used all 3,933 series in 269 tag, recording and bout blocks
from [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment).
Thirty blocks had no tick after the required lookback. Among
10,079 ticks, 5,227 had the wrong number of roles, 43 had
onset ties and 65 still had another role's clicks. We issued
4,744 forecasts and censored 74 without a further full second
by the last marked click. None of those partial seconds had
a marked entry. Of 159 scored blocks, 26 had entries.

Nine of the 54 entry seconds had an intervening incumbent start,
including five correct alarms. None of the selected outside starts
tied with an incumbent. One second had multiple outside starts.
Only the earliest outside start counts. Of 27 returns, 24
involved the most recent outside role. This count and the 24
correctly forecast returns measure different things.

## What the alarms picked up

An alarm means the model exceeded its training 90th percentile.
Only the risk of **any** outside start is predicted. The split
below is descriptive, made after scoring.

| Earlier in the block | Seconds | First appearances caught / present | Returns caught / present | False alarms |
| --- | ---: | ---: | ---: | ---: |
| No label beyond the current pair | 3,688 | 0 / 19 | — | 4 |
| At least one outside label | 982 | 8 / 8 | 24 / 27 | 457 |

The eight first appearances caught were new labels in blocks
where **another** outside number had already appeared. The model
issued 489 of its 493 alarms in the second row. Even excluding
2 March from these scored predictions, the first row had zero
alarms for nine entries, the second 14 hits in 15 entries and
216 false alarms. The rule has a strong reason to sound in a
block with a larger roster. That can look like anticipation.

## Does jointly tracking the pair help?

Hold out one group of dates at a time. Fit the models on all other
groups. History knows recent activity, block age and earlier outsiders
including the latest one's projected beat. Activity adds pooled
spacing and recency. Separate adds each pair member's counts, age,
period and a peak around its projected next start. Joint rewards
coincidence of the two peaks within the coming second. Opposed
permits only a penalty. Reverse mirrors the second peak within
the second before taking the product. That preserves both individual
peak averages. Each model gets its own training alarm threshold.

| Forecast | Squared loss | Log loss | Alarms | Hits | False | Missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Training rate | .00819655 | .049311 | 0 | 0 | 0 | 54 |
| History | .00788133 | .040432 | 495 | 31 | 464 | 23 |
| Activity | .00791670 | .040097 | 496 | 32 | 464 | 22 |
| Separate | .00786093 | .039775 | 491 | 31 | 460 | 23 |
| Joint | .00786688 | .039835 | 493 | 32 | 461 | 22 |
| Opposed | .00786142 | .039789 | 491 | 31 | 460 | 23 |
| Reverse | .00786437 | .039821 | 494 | 32 | 462 | 22 |

Average losses over seconds within group, then equally over groups.
Lower is better. The planned 1% improvement failed. Joint cost
0.00000595, with costs from 0.00000113 to 0.00000650 after
dropping any one test group. The observations overlap in history
and include shared recorder views. This is a sensitivity range,
not a confidence interval from independent seconds.

Only four alarms changed. At 3523 s in sw103a001_3479, Joint
caught line 3101 with 0.8355 s to spare. The forecast probability
rose from .02405 to .02427. Joint also added false alarms at
5184 and 12438 s on 090a and removed one at 27437 s on 091b.
Correct alarms led the marks by 0.0101 to 0.9355 s. A high rank
could miss the threshold. On 100b at 10049 s line 2976 outranked
all its controls, yet neither model sounded.

| Held group | Seconds | Entries | First | Joint hits / alarms | Separate loss | Joint loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 061 | 1353 | 30 | 15 | 18 / 263 | 0.02116471 | 0.02116477 |
| 078 | 242 | 8 | 4 | 7 / 46 | 0.02949640 | 0.02955537 |
| 085 | 654 | 3 | 1 | 1 / 28 | 0.00454541 | 0.00454543 |
| 090 + 091 | 1115 | 6 | 4 | 2 / 83 | 0.00540052 | 0.00540315 |
| 097 | 41 | 0 | 0 | 0 / 0 | 0.00002575 | 0.00002604 |
| 100 | 326 | 2 | 2 | 0 / 24 | 0.00631521 | 0.00631521 |
| 103 | 171 | 4 | 1 | 3 / 11 | 0.02249082 | 0.02249908 |
| 106 | 247 | 1 | 0 | 1 / 22 | 0.00408994 | 0.00408994 |
| 114 | 51 | 0 | 0 | 0 / 0 | 0.00002801 | 0.00002804 |
| 115 | 69 | 0 | 0 | 0 / 9 | 0.00053367 | 0.00053478 |
| 119 | 72 | 0 | 0 | 0 / 7 | 0.00020167 | 0.00020160 |
| 133 + 134 | 329 | 0 | 0 | 0 / 0 | 0.00003906 | 0.00003916 |

## Timing within a conversation

Compare each entry with non-entry seconds in the same block,
with the same active labels and the same prior presence or absence
of other roles. Count the fraction assigned lower risk, half for
ties. Average within entry, then within group and across groups.
One return, line 462, had no comparison. Across 53 entries in
seven groups there were 830 comparisons. Activity scored .775,
Separate .8024 and Joint .8028. Joint scored .798 for first
appearances and .752 for returns on their respective groups.
A high rank among available seconds does not imply a reliable alarm.

We then challenged this comparison. With only earlier controls
Joint scored .747 (620 comparisons). With controls containing an
incumbent start it scored .577, identical to Separate, against .555
for shorter time since the last start alone. This used 251 comparisons
for 40 entries in six groups. On those **same 40** the original
rank was .736. Among 38 with both kinds of control, Joint scored
.790 against seconds without starts and .581 against seconds with
an incumbent start. Some timing information therefore separates
active seconds from empty ones. Evidence for the newcomer specifically
is weaker.

## When a third number is already active on the other tag

We used [#3074's click matches](../../tools/coda-pairs.md) to
place the issue at the same lag before the matched onset on the
other recorder, for diagnosis only. The numbers are local. We
compare whether two marks have the same number **within** a tag.
We never require equality of the numbers across tags.

| Primary line → match | Last start of this role before issue, primary | Other tag | Earlier matched lines demonstrating the conflict | Difference in relative onset lag |
| --- | ---: | ---: | --- | ---: |
| 1396 → 1489 | First | Short history | — | — |
| 2095 → 2380 | First | 4.3001 s | 2093 → 2378 | 0.2 ms |
| 2176 → 2463 | First | 4.0165 s | 2174 → 2461 | 0.2 ms |
| 2182 → 2469 | 22.2150 s | 4.5202 s | 2180 → 2467 | 1.5 ms |
| 2185 → 2472 | 11.5217 s | 3.4181 s | 2184 → 2471 | 0.2 ms |

The last four are on 090a and 090b on 31 March 2015 in two
blocks of 090a. [#3264](../current/before-third.md) described the
first two of these four. Both additional **returns** were hits
for Joint and Separate. For example, on 090a the labels of 2180
and 2182 are 1 and 3. On 090b the corresponding 2467 and 2469
are both 2. Renaming speakers cannot reconcile equality with
inequality. Each displayed conflicting link and its target
shared at least four aligned clicks according to #3074. Each
earlier same-role start on 090b remained inside the lookback
under every shift of the issue by up to 200 ms either way.
This tests the earlier start only. A shift may cross the target.

The ambiguous 078a/078c link has only three aligned clicks.
Another 49 entry seconds lack this cross-check. The matches can
be wrong, and alignment uses the target itself. We cannot choose
the correct caller assignment or estimate a corpus-wide error rate.

## Sensitivities

Each row refits all models. The S01 alternate annotation covers
overlapping recordings and omits 103a. The strict check also uses
retrospective mark quality and has only 11 entries.

| Change | Seconds | Entries | Separate loss | Joint loss |
| --- | ---: | ---: | ---: | ---: |
| Include partial final seconds | 4,744 | 54 | .00771665 | .00772258 |
| Remove 2 March 2015 | 3,317 | 24 | .00671105 | .00671676 |
| First tag on each date | 3,422 | 48 | .00798087 | .00798415 |
| Move grid by 0.5 s | 4,683 | 58 | .00827682 | .00828286 |
| Two measured periods available | 4,125 | 47 | .00784009 | .00784315 |
| Strict mark and tag checks | 1,445 | 11 | .00566456 | .00566739 |
| S01 dialogues | 4,614 | 51 | .00650413 | .00651235 |

## Replay and limits

[Plan before scoring](https://github.com/dKosarevsky/whales2human/blob/ce1021703ada6f38bdcaf1946957dac04ecb719a/experiments/third-voice/plan.md)
and [dated follow-ups](../../experiments/third-voice/plan.md).
The plan lists dates, history windows, thresholds, training,
source faults and missing coverage. The matched-history witnesses,
alarm breakdowns and harder timing controls came after scoring.

Fieldwork and annotation by Shane Gero and the Dominica Sperm
Whale Project. [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagged table from Maor Assayag, Shane Gero, Orr Paradise and
Roee Diamant. [S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues from Pratyusha Sharma and colleagues with Project CETI
and DSWP. We used the original pinned tables and @lemonleks'
[derived pair list](../../tools/coda-pairs.csv). Separate dataset
terms unclear. No source rows redistributed.

From the root with Python 3.14.4, NumPy 2.3.5 and SciPy 1.16.3
as tested. The reader verifies both table digests. No manual steps.

```sh
D=../before24
python3 -I tools/originals.py get "$D" '^experiments/inputs[.]sha256: (S19A/.*[.]csv|S01/sperm-whale-dialogues[.]csv)$'
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/third-voice/run.py "$D"
python3 -I experiments/third-voice/checks.py "$D"
```

Expect 54 entries and 32 hits in 4,670 seconds. Vector columns
follow the model table. Case lines cover every entry and Joint
alarm. The checks print the five matches, four conflicts and
rank comparisons. Codex designed and ran the test. A second
implementation used a separate history scan and Newton fits.
It reproduced the S19A sample, main scores, alarms, ranks and
linked events. Removing later marks and inserting a start exactly
at issue left the inputs unchanged.

These are reused dates and noisy labels. A number may pool whales
or reset across blocks. Unmarked surface calls, echoes and shared
clicks remain possible. No verified path, individual assignment or
movement record shows that a third animal heard the pair. Retire
the joint peak rule here. A stronger test needs continuous recordings
with three independently localized sources and caller assignments
verified through the quiet interval.
