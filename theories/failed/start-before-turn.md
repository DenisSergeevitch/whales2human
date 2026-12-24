# Does the other whale start a coda before turning?

**Retire this forecast.** After half a second of clicks from one
whale, we tried to predict whether the whale wearing the recorder
would start a marked call before turning 10° in the next four seconds.
Counting four or more clicks in the opening barely changed forecast
error on either set of dates. **Only 12 of 693 predictions had a
different target because of the turn deadline.**

[T-1332](https://github.com/DenisSergeevitch/whales2human/pull/1332) ·
@levdikpavel with OpenAI Codex · exploratory · 22 December 2026 ·
[Frozen plan](https://github.com/levdikpavel/whales2human/blob/1934e0798767839cc0f6434d179b52165266c9f2/experiments/start-before-turn/plan.md) ·
[Decisions](../../experiments/start-before-turn/decisions.md) ·
[Replay and misses](../../experiments/README.md#marked-start-before-a-turn)

## Two events on the same tag

A coda is a short series of clicks. A compact opening might leave time
for another whale to call while still facing the same way. Shared
activity, a turn already underway or easier annotation in quiet periods
could also predict the order. [T-688](incoming-rotation.md) tested
rotation, [T-760](hydrotime.md) the timing of a marked start. Here the
turn sets a different deadline for each opening.

A is a local nonwearer label in [Assayag et al.'s S19A](../../SOURCES.md#s19a-retagged-deployment)
from the Dominica Sperm Whale Project. B wears the tag in
[Jacobs et al.'s S06 v2](../../SOURCES.md#s06-depth-and-posture).
Use one tag per date. At 0.5 s after the first marked click, take
openings with at least two clicks and no competing row's click from
0.5 s before onset through that decision. Keep opportunities 4.5 s apart.

Compare B's forward direction from heading and pitch every 0.1 s
with its direction at decision time. Roll about that axis alone cannot
win the race. A positive means B's next marked start in the same
recording segment came within four seconds, before the first sampled
change of at least 10°. The clock starts even if B is already turning.
A missing mark in this partial catalogue cannot establish silence.

| Panel | Start only | Start then turn | Turn then start | Turn only | Neither | Total |
|---|---:|---:|---:|---:|---:|---:|
| Development | 92 | 25 | 9 | 178 | 265 | 569 |
| Later | 12 | 4 | 3 | 40 | 65 | 124 |

## What did counting add?

B's history H includes recent direction changes, depth, posture and
marked calling activity. C also knows recent activity by other voices
and A's first gap. Each uses 30 similar development cases from other
dates, excluding B's recorded ID. For F, increase C's probability if
at least four clicks have arrived and decrease it otherwise. Make a
smaller change when the count category was already predictable from
those neighbours. The [plan](../../experiments/start-before-turn/plan.md)
specifies the formula. No fitting on later tags.

Mean squared probability error (Brier loss), lower is better. Give
each date equal weight. The two count columns show positive outcomes
over chances. Gains use unrounded losses.

| Tag | 4+ clicks | 2–3 clicks | H | C | F | C−F |
|---|---:|---:|---:|---:|---:|---:|
| 106a | 1/4 | 0/2 | .137207 | .146159 | .148619 | −.002460 |
| 114b | — | 2/10 | .091113 | .095215 | .092615 | +.002600 |
| 119b | 0/6 | 0/15 | .023531 | .017718 | .020463 | −.002746 |
| 061b | 3/49 | 73/255 | .138405 | .139208 | .141369 | −.002160 |
| 078a | 1/6 | 11/33 | .186398 | .180288 | .178192 | +.002096 |
| 085a | 9/17 | 15/58 | .199740 | .210443 | .204257 | +.006186 |
| 090b | 2/35 | 0/79 | .039525 | .047081 | .050748 | −.003667 |
| **Development** | **16/117** | **101/452** | **.116560** | **.119444** | **.119466** | **−.000022** |
| 097a | 3/12 | — | .129476 | .133626 | .119673 | +.013954 |
| 100b | 2/13 | 4/30 | .093296 | .095976 | .099411 | −.003435 |
| 103a | — | 2/35 | .051144 | .052093 | .050347 | +.001746 |
| 115b | 1/20 | — | .041650 | .030127 | .034007 | −.003880 |
| 134a | 2/10 | 2/4 | .139579 | .128418 | .135452 | −.007034 |
| **Later** | **8/55** | **8/69** | **.091029** | **.088048** | **.087778** | **+.000270** |

Both panels met the support floors and missed the required .001 gain.
Even choosing the multiplier in hindsight within the planned family
could save at most .000193 and .000383. At a .5 decision threshold,
adding count changed 10 and 4 choices. Errors rose from 115 to 119
and 12 to 14. For example, on 061b row 1160 only two clicks had
arrived. F cut the chance from .500 to .471. B started at +1.0199 s
(row 1161) and turned at +3.3 s. On 097a row 2850, five clicks raised
.406 to .503. B started at +.1493 s (2851) with no turn by four seconds.

## Does the apparent gain when both events occur survive?

This planned subset looked persuasive. On the 34 and 7 windows with
both events, F saved .033403 and .028229. But we could only identify
those windows afterwards. **Five of six development dates in this
subset had just one order.** On the only date that had both orders,
061b, F lost .002573 over 25 cases.

In a post hoc check we kept the forecasts and shuffled who won
within each date of that subset, preserving how many starts beat
turns. Even random order assignment expected savings of .032818 and
.017042. The upper tails including ties were .26138 (99,999 draws
plus the observed order) and 2/9 (all assignments). This diagnoses how
date composition can reward a forecast with little information about
order. It conditions on observed events and uses overlapping training
sets. It cannot test a biological response.

## What else could change the result?

- **Date mix.** The central 95% of 20,000 date bootstrap gains spanned
  [−.002284, +.002621] and [−.005053, +.007315]. Removing 061b,
  the largest development date, leaves +.000335. Removing 100b,
  the largest later date, leaves +.001197. Without 097a, where all
  openings were dense, the later gain becomes −.003151. Repeated
  wearers and few dates limit these summaries.
- **Timing.** Moving the task six seconds earlier gave +.002127 and
  −.006114. Rotating counts within recording segments gave upper tails
  .264 and .548. Only 16 of 64 development segments and 3 of 26 later
  segments had both categories among scored openings. These checks
  preserve much of the local context.
- **Clock error.** Sampling movement 0.2 s earlier changed 189 and 47
  crossing times, including missing crossings, and 3 and 2 outcomes.
  Gains became −.000080 and −.000448. Sampling 0.2 s later changed
  199 and 43 times, 3 and 1 outcomes, giving −.000409 and +.000279.
  For row 2974 a start at +1.3141 s beat +1.4 s but lost to +1.2 s.
  These offsets are stress tests, not measured error bounds.
- **Activity and annotation.** With at most 5° prior movement,
  gains were −.003050 and +.002827 (431 and 87 cases). Requiring a
  mark at or beyond the horizon gave +.000007 and +.002937 (528
  and 104 cases). This cannot guarantee continuous annotation.
- **Post hoc.** Row 3083 began just 7.4 ms after the forecast for
  row 3082. Omitting starts within 200 ms left 543 and 118 cases and
  gains of −.000206 and −.004004. Ignoring the turn deadline for
  scoring gave −.000154 and +.000682. Dropping dates with disputed
  credits or [compass concerns](incoming-rotation.md) from scoring
  left 424 and 110 cases with +.000916 and +.002096. None of these
  selections changed fitting or replaced the original test.

These are reused dates. Credits come from the release, independent
of this race but potentially informed by the full recording. We lack
independent localization and continuous attachment checks. A tag
mark alone cannot separate a direct arrival from echoes, masking,
a caller error or a missed peak. Sensor smoothing, clock drift and
propagation to B's ear remain unresolved. The angle measures orientation,
not travel. On new synchronized pairs, verify arrivals and continuous
coverage and forecast order in windows chosen **before** either event,
with enough of both orders on each date.
