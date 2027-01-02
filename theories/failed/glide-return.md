# T01 · Did the listener start swimming again?

**All five windows called quiet by [#76](../current/partner-fluke.md)
already contained repeated motion before the coda.** The three published
threshold crossings reproduce, against 1.175 expected from nearby
moments. None meets the extra requirement of low prior motion followed
by two similar cycles near the crossing. The first fluke stroke remains
unidentified.

27 December 2026 · @ormeilu with OpenAI Codex · [#3702](https://github.com/DenisSergeevitch/whales2human/pull/3702) · exploratory audit ·
[Plan](../../experiments/glide-return/plan.md) · [Movement and hunting](../current/listener-summary.md)

The agent designed the test, wrote both programs and checked the counts.
The [local plan commit](https://github.com/ormeilu/whales2human/commit/a15e25310d829d99b64281da74a8c8aeb9b7bd55) preceded scoring. Both the score and the independent calculation preceded the first push and draft.

## Two readings of the same record

The original test measures how much the tag accelerates along the estimated
up-down axis. A five-second centred average can pass its threshold on a
single jolt. The tag also records three axes each of acceleration and
magnetic field. We looked for two similar swings lasting 3 to 8 seconds
each on **both** sensors, using the original tag axes because
[estimated posture can drift](../../discoveries/drifting-posture.md).
Both sensors move with the same tag. A turn, rocking near the surface
or a moving mount can also register on both.

Of 112 partner-labelled rows in [S19A](../../SOURCES.md#s19a-retagged-deployment),
34 starts remained after spacing them by 30 seconds within listener.
The original surface test lost 21 at depth and eight already above
threshold. Here are all five left. Times in seconds are relative to the
new decision one second after the listed end, rounded down to a sample.
The repeat time starts a qualifying block and needs two periods of
follow-up. The last column gives the two five-second acceleration
strengths immediately before the first click. Both must be below .020.

| B line | Day in March 2015 | Original crossing | First repeat / period | Prior strengths |
| --- | --- | ---: | --- | --- |
| 1333 | 19 | none | 0.1 / 6 | .0476, .0398 |
| 2329 | 31 | 12.8 | 4.1 / 4 | .0516, .0494 |
| 2405 | 31 | none | 11.1 / 5 | .0482, .0390 |
| 2422 | 31 | 12.6 | 0.1 / 7 | .0341, .0489 |
| 2463 | 31 | 8.4 | 9.1 / 4 | .0699, .0702 |

Only line 2463 has a repeat starting within one period of the crossing.
Moving the scan half a second earlier or later moves that first block
to 18.1 or 17.1 seconds relative to the shifted origin. None of the five
passes the low-motion screen at either the first click or the decision.
All five have a repeat in the preceding 30 seconds and all five in the
following 30. A three-sample median leaves those five starts unchanged.

**How common is a repeat?** After seeing those counts we shifted both
windows to every original comparison moment, retaining its offset from
the rounded end. Of 591 overlapping grid positions, 396 showed prior
repeats and 409 later repeats. Only 98 passed both low-motion screens.
The two tests see different movements. These frequent repeats cannot
by themselves establish stroking.

With one impulse on a flat trace the original detector fired in 10 of
20 challenges, the two-sensor rule in 0 of 20. The latter also returned
0/5 on linear drift and 15/15 on planted cycles. These are four impulse
sizes, one drift and three periods repeated at the five cases, with only
two tag thresholds. The impulse enters the original vertical channel and
the other test's two direction vectors separately. This checks how a
detector can fail, without establishing that a jolt occurred here or
estimating an error rate at sea.

## Can the coda improve a forecast during a glide?

We screened all depths for weak motion before the start and through
the decision. A glide is one possible explanation for weak motion.
All 34 windows had sensor coverage. Nine had a click shared with another
listed call on at least one tag. We excluded them before the movement
screen. All nine also failed the prior screen.

| 2015 | Episodes | Shared click | Other prior motion | Low motion | Earlier comparison | Later repeats, cue / past |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Mar 19 | 3 | 2 | 1 | 0 | 0 | — |
| Mar 31 | 20 | 5 | 14 | 1 | 1 | 1/1 vs 1/1 |
| Apr 1 | 11 | 2 | 8 | 1 | 0 | — |

On 1 April, line 2665 had a repeat starting at +0.1 s and no eligible
comparison. On 31 March, line 2544 had one at +8.1 s, against +10.1 s
at the nearest eligible state 75 seconds earlier. The history prediction
already gave the event probability one. Moving halfway toward one left
squared error at zero under both raw and median readings. Dropping that
day leaves no comparison. Both candidate callers were moving by our
rule. Requiring a still caller also leaves none.

Even the lone comparison is poor. B was rising at about 1.20 m/s at both
moments but at 35 versus 125 m depth. Each tag listed five starts from
30 to 5 seconds before the decision against zero at the comparison.
Including cycle phase, depth, changing vertical speed and both animals'
activity in the distance could not supply a closer match. Pressure
history alone cannot separate buoyancy from propulsion. Shared ascent
remains plausible. With at most three dates the smallest one-sided
sign probability is 1/8 even under independence. We cannot judge the
size or absence of a response.

## Limits and replay

These are the same [Dominica dates](../../tools/encounters.csv) used
for [partner effort](partner-strokes.md), with FORK on both March days
and 1 April already spent. The signatures and two-tag links use the
full annotation retrospectively. [Focal credit](../current/caller-audio.md)
and [pulse intervals](../current/audio-ipi.md) can mislead. The row on
B dates a recorded candidate. Direct arrival, distinct caller, hearing,
attachment throughout and continuous sound coverage remain uncertain.
An empty surface interval can hide calls. New paired recordings need
verified direct arrivals and stroke marks independent of tag orientation,
including glides at comparable depth with the caller still.

Use [Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen,
S06 v2](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0) and the
[Assayag, Gero, Paradise and Diamant retagging, S19A](../../SOURCES.md#s19a-retagged-deployment)
of Dominica Sperm Whale Project recordings (separate data terms unclear,
link only). Place six sw15_*prh10.mat files for 078a/c, 090a/b and
091a/b in D/S06 and dswp-2014-2016-retagged-maor-2025.csv in D/S19A.
Both commands check [SHA-256](../../experiments/stroke-pause.sha256).
Tested with Python 3.12, NumPy 2.5.5 and SciPy 1.18.1.

```sh
python3 -I experiments/glide-return/run.py "$D"
python3 -I experiments/glide-return/check.py "$D"
```

[Run](../../experiments/glide-return/run.py) prints every B and A line,
decision index, exclusions and first blocks as (delay, period) in tenths
of a second. Expect 5, 3, 1.174955 and impulse / drift / planted counts
10, 0, 0, 15. Across all 34 unfiltered episodes there are 33 prior and
32 later repeats. At −0.5 and +0.5 seconds the later count falls to 31
and 30 respectively. Replacing both tags' movement after the matched
decisions with constants preserves the comparison and its features.
An initial exact-equality check changed memory layout too, shifting a
feature by 3.35 × 10⁻¹⁶ even with unchanged data. Preserving layout
isolated the intended test.

[Check](../../experiments/glide-return/check.py) shares the pinned reader
and #76 cohort. It reloads the vectors and solves the linear fits by
least squares over all candidate blocks independently. It agrees on
33 and 32, the five cases, both low-motion lines and the repeat at
control sample 315359. It also reproduces the post hoc grid breakdown.
