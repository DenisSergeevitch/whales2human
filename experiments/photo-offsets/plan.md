# Can photographs rule out a five-second error between two tags?

28 December 2026 - @ivanbaluta - exploratory T-2858 follow-up.
Frozen before matching photographs to repaired depth in this study.

## Prediction and rivals

On the same three March 2015 dates, [T-2858](../../theories/current/tag-names.md)
reported likely wearers and clock estimates, [#3323](../third-coda/clock-results.md)
checked three March 31 clocks and [#3385](../photo-clock-090/README.md)
enumerated alternatives for two. Can the best photo matches retain
the reference offset and exclude **both** five-second alternatives
even after losing one dive? A close point estimate might instead
depend on a single event or a choice among equally good clocks.

[#4296](https://github.com/DenisSergeevitch/whales2human/pull/4296)
tested errors in indexing two motion streams. Its pairs of errors
differ by 2.9, 3.8 or 5 s. Here these are challenges to the relative
time between two entire records. A clock between records cannot
detect a common shift or a delay between channels inside one tag.
No search clicks, coda times, acceleration or reference offset enter
the match. Test fixed offsets over a deployment, after all records
are available. No prediction of a caller, recipient or later behaviour.

## Previously seen evidence and fixed inputs

One group per date including all its tags, excerpts, calls, photos
and annotations. Earlier matches, clock differences, camera issues,
wearers and #4296 results are known. No independent encounters.
Use the fixed [T-2858 table](../tag-names/names.txt) in #4296 order.
IDs come from [S19A](../../SOURCES.md#s19a-retagged-deployment)
where available, including the unconfirmed photo case 078c.
061a, 061c and 090c were identified with these same photographs.
Results are conditional on the names. A companion can dive with
the wearer. Whale 5151 repeats across two dates.

| March | A, B, C (sw15_) | IDs A, B, C | Second camera behind (s) | A time minus B time (s) |
| --- | --- | --- | ---: | ---: |
| 2 | 061b, 061c, 061a | 5586, 5712, 5719 | 148 | 3833.84 |
| 19 | 078a, 078b, 078c | 5151, 5133, 6070 | 154 | 1224.22 |
| 31 | 090a, 090b, 090c | 5560, 5151, 6058 | 0 | 1449.72 |

Use the [photo-only extrapolation](../dive-order/two-cameras.txt)
for the two days with evidence of a second camera, one clock on
March 31. These are assumptions. Score against [project reference
values](../next_click.py) only after deriving the intervals. Those
values include sound travel and timing uncertainty. No acoustic
reference test for C, since two C clocks already use photographs.

- Dominica Sperm Whale Project field work. Konrad, Frasier,
  Whitehead and Gero [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records),
  2018, CC0. Original workbook. Verify SHA-256 using
  [photographs.py](../dive-order/photographs.py). For the given day
  and ID use unique seconds since midnight rounded as in that reader.
  Keep the [T-2858 codes](../tag-names/tag_names.py) F, NNF, ESCF,
  FF, ESF, SLOWF, NN1F, NN2F, FFF, NNFFCF, F/D and "NNF FCF".
  Keep the first shot after a gap >20 s in the raw sequence, including
  the first shot. Group consecutive retained times at most 180 s
  apart into one episode. This allows two cameras up to 159 s apart
  and a 20 s burst to represent one lift. For each retained time
  permit that time or that time plus the day's camera lag.
- Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture),
  CC BY 4.0, nine original prh10.mat files. Check the [SHA-256
  manifest](../behaviour-labels/inputs.sha256). Load only p and fs
  at 10 Hz with [s06.py](../../tools/s06.py), faults and end repairs.
  Use the earlier of this end and @yesetsissenov's [S1821W](../../SOURCES.md#s1821w-wear-estimates)
  wear end, with the on-whale start in [deployments.csv](../behaviour-labels/deployments.csv).
  Verify its LF-normalized SHA-256 as in [click_motion.py](../click_motion.py).
  [Known faults](../../tools/known-faults.md) include a false dive
  on 078b. Cut 078c before second 16346 because of the skip.
- Following [#3323](../third-coda/photo_clock.py), group samples
  from index zero into complete seconds. Take the median of values
  in [-5,1300] m with at least six valid. Otherwise break the run.
  Within wear [start,end) take the first second of each continuous
  run >5 m reaching at least 100 m. Require a preceding valid
  second at or below 5 m inside wear. No axis or posture fields.

## Keep every equally good clock

A clock x is camera time at tag zero, from 04:00 to 17:30 inclusive.
Match an episode to a dive if any permitted shot time differs from
x plus the dive start by at most 5 s. Maximize the number of ordered
matches, using each episode and dive once. Keep **all** x attaining
that maximum. The corrected episodes stay ordered because the
episode gap exceeds the largest camera lag. Every match interval
has integer endpoints. Check endpoints and the open gaps between
them, retaining continuous closed intervals including isolated ties.
Report numbers of episodes, dives and matches for each tag.

For each pair X,Y subtract each X start interval from each Y start
interval. This gives X local time minus Y local time. Keep gaps
between intervals. Require at least three distinct matches per tag
before any omission. Recompute after deleting each pressure dive
in turn from one tag at a time, keeping all photographs and requiring
at least two matches per tag. Include all ties again. Otherwise
abstain. This is a sensitivity check, not independent validation.

## Decision before fitting

For A/B require the reference inside the full set and every deletion
set, with both reference - 5 and reference + 5 outside every set.
Predict success on at least two of the three dates. Fewer than two
eligible dates is inconclusive. Otherwise retire this prediction
if fewer than two pass. Report by date, after leaving each date
out, and before deletions. Show which signs remain possible for
0.1, 2.9, 3.8, 5 and 30 s. The last is a coarse comparison. Report
the full and deletion-union ranges for all eligible pairs including C.
Give a concrete conflicting alignment if one exists. No inference
from treating tags, deletions or shifts as independent trials.

Repeat the A/B decision for each lag 140 through 159 s inclusive
on each date separately, and for a single camera. Include the
T-2858 choices 149, 155 and 0. No selection among these results.
Before real fitting check synthetic cases with competing cameras,
isolated boundary matches, ambiguous clocks and a deleted anchor.
Check the main counts and intervals independently.

Python 3.12, NumPy 2.2.6, SciPy 1.15.3. Run
`python -I experiments/photo-offsets/test_method.py` then
`python -I experiments/photo-offsets/run.py photo.xlsx S06`.
