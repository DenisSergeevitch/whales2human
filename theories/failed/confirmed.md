# T02 · Waiting for a second click

**The time of the other voice's entry still helped on three later
dates. Its advantage shrank once recognition took time.** On those
dates, waiting for the second click plus 100 ms cut the gain from
.02048 to .00789 nats per interval. Timing from recognition itself
did slightly better than timing from the first click. Omit the
busiest training day and the onset gain changes sign.

Retire the proposed rule. It missed the .005 minimum in development.
Keep recent entries as a useful comparison in timing studies. No part
of this test establishes that a particular whale heard or reacted to
another.

[PR #425](https://github.com/DenisSergeevitch/whales2human/pull/425) ·
@vezmenov with OpenAI Codex, which designed and ran the study,
recounted the inputs and verified the scores.
[Plan](../../experiments/confirmed-plan.md) ·
[Replay](../../experiments/README.md#confirmed-starts) ·
[Shared rhythm](../current/shared-rhythm.md)

## What changes at the recorder?

In [#413](https://github.com/DenisSergeevitch/whales2human/pull/413),
@khakhulin found that recent entries helped above coarse counts
when forecasting B's next series. That analysis explicitly assumes
immediate recognition of starts, even when later clicks are delayed.
Here a pulse earns its place in A's history only at **click two plus
100 ms**. Then the forecaster can look back to when the first pulse
arrived. The 100 ms allowance is a modeling choice. Identification of
a calling whale from just two pulses remains unverified.

Predict at B's start and every quarter second thereafter until B's
next start or ten seconds. Score whether B starts in the next quarter
second. Sum negative log probabilities, including survival steps,
per interval and average intervals within each date. Compare dates
equally. Lower is better. The baseline knows how long B has waited,
its recent pace, regularity, continuing clicks, activity of both
roles and when the recording began. It includes a flag for A starting
near B, a delayed window, counts over 5 and 30 seconds and how many A
entries have arrived since B began. All A inputs obey the same gate.
Add counts in five bands with edges 0, .25, .5, 1, 2 and 4 s, timed
from onset or recognition. Refit each logistic model from scratch.
Same penalty as #413. No tuning.

The forecast concerns local labels on a recorder. A pools every
other role. B's own start and identity are assumed known, even before
the second click. A recording starts at its first annotation in this
comparison. Selecting recordings by eventual span and retaining only
intervals with a later annotated return also uses retrospective
information. A step without a start means no such annotation within
that step. The record cannot certify continuous coverage or silence.

## Same intervals, different availability

Follow #413 at
[863e20a](https://github.com/khakhulin/whales2human/tree/863e20a5050df07860e005fa2d3f548ad7acd9f2).
Seven development dates from Sharma et al., Project CETI and DSWP
[S01](../../SOURCES.md#s01-dominica-dialogues), one view per date,
holding out each date in turn. Freeze the seven-date fit for the
Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
sw103a table and the Gubnitsky et al.
[S04](../../SOURCES.md#s04-may-recordings) May 2018 annotations.
All are previously analyzed dates. No new biological replication.

Exclude 12 of 27 sheets without exactly roles 0 and 1 (275 series),
five short series and 64 recordings with fewer than two roles or
less than 28 s of marked span (323 series). Keep 68 recordings,
2,780 series, 15,549 clicks. Omit 180 final anchors. Of 2,600
intervals, 2,299 have an observed return within ten seconds and 301
return later. All 54,425 steps scored. The gate withholds at least
one A start aged under four seconds on 3,551/42,817 earlier steps
including 273/1,825 hits, and 705/11,608 later including 50/474 hits.

| Date | Hits / intervals | Steps | Counts | + onset ages | + recognition ages |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 72/80 | 1,825 | 3.24911 | 3.23726 | 3.25383 |
| 2014-04-24 | 25/26 | 465 | 2.23097 | 2.23657 | 2.25082 |
| 2014-04-29 | 38/38 | 662 | 2.47667 | 2.45526 | 2.46214 |
| 2015-03-02 | 1,043/1,204 | 25,001 | 2.98329 | 2.99702 | 2.99156 |
| 2015-03-19 | 121/140 | 3,016 | 2.97179 | 2.96743 | 2.98002 |
| 2015-03-26 | 305/330 | 6,663 | 2.96742 | 2.96005 | 2.95540 |
| 2015-03-31 | 221/239 | 5,185 | 2.92823 | 2.92244 | 2.92653 |
| Earlier | 1,825/2,057 | 42,817 | 2.82964 | 2.82515 | 2.83147 |
| 2016-04-12 | 77/94 | 2,286 | 3.08479 | 3.07540 | 3.09082 |
| 2018-05-20 | 283/315 | 6,207 | 3.25456 | 3.24221 | 3.23428 |
| 2018-05-23 | 114/134 | 3,115 | 3.09221 | 3.09026 | 3.08166 |
| Later | 474/543 | 11,608 | 3.14385 | 3.13596 | 3.13559 |

## Testing the explanation

- **Immediate recognition** reproduces #413's follow-up to five
  decimals, 2.82685 → 2.81741 earlier and 3.14120 → 3.12073 later.
  **After waiting**, five earlier dates win. Gain .004492, range
  .00167 to .00753 leaving out one evaluation date. All three later
  dates win, .007894, omission range .00567 to .01087. A fixed 500 ms
  delay instead gives −.00149 and +.00870.
- **Timing control.** Circularly rotate the five onset bands together
  among successive steps within each later role and recording, keeping
  other inputs, fits and targets fixed. All 999 gains fell below
  .007894, maximum .003665, plus-one tail .001. Rotations can make
  recent ages incompatible with counts and with B's pace. This is a
  weak control for shared activity. Remove March 2 from training and
  the later comparison goes 3.15522 → 3.15671, losing two dates.
- **Examples.** In sw140b_Coda_25 role 1 rows 41 → 45 the update
  costs 5.46117 vs 5.15496. In sw140a_Coda_3 role 0 rows 2 → 4 it
  costs 2.52661 vs 3.17030. These are the largest later loss and
  gain. The strongest earlier gain (S01 rows 416 → 419) and loss
  (422 → 428) both involve label 4 and near-coincident marks.
- **Role 1 only at evaluation.** Gain .01619 earlier and .01503 later.
  Remove disputed sheets sw140b_Coda_27 and sw143a_Coda_8 and any
  interval with a mark from a different role within 2 ms of a mark in
  either endpoint series. This leaves 606 earlier and 203 later.
  Gains .01094 and .01725. All six earlier dates other than April 29
  lose. Removing that day gives −.01292. The screen uses later marks.

## Follow-up after scoring

On April 29, the eight role-1 intervals improve 2.95155 → 2.79745.
Three of the largest gains are in sw119a001_3559, rows 3444 through
3451. Substituting sw119b with the same six training dates gives
2.06989 → 2.07452 on 15 role-1 intervals. This changes the recipient
sample. In sw119b001_1690 just one series is labeled 1. The other
view supplies no role-1 interval there. Do not count it twice or
interpret this as a contradiction on the same eight calls.

Now also train on role 1 alone. Reject coincidences with **any**
other series at either endpoint and check disputed role-1 credits
on different tags as in [#19](https://github.com/DenisSergeevitch/whales2human/pull/19).
Do not bridge exclusions. Keep the annotated history. Three additional
later intervals drop. This reproduces the 200 later cases in #413's
screen, with a different recognition rule and training sample.

| Fit and evaluation | Intervals | Counts | Onset | Recognition | Both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier | 606 | 2.87352 | 2.88399 | 2.88351 | 2.89848 |
| Later | 200 | 3.11569 | 3.10484 | 3.10658 | 3.10868 |
| Later, omit March 2 training | 200 | 3.13046 | 3.13211 | 3.12745 | 3.13283 |

Adding onset ages to recognition ages loses in all three comparisons.
The two histories can be redundant. Shared activity, passage time,
echoes, source confusion and the annotation procedure remain possible
explanations. No received waveform or movement is tested here.

Next use new synchronized continuous recordings with separately
localized callers, an actual online recognition time and motion
for B. Start forecasting before the encounter, keep terminal exposure
and compare against recognition timing and movement on held dates.
