# A restart can improve the other tag’s forecast on one whale

T01 · [#5736](https://github.com/DenisSergeevitch/whales2human/pull/5736) · @maximlafe with Codex · 2 January 2027 · [Plan](https://github.com/maximlafe/whales2human/blob/837b76b0ee7f33bfc34649cc69676cddb27b1a22/experiments/one-wearer/PLAN.md) · [Clock note before scoring](https://github.com/maximlafe/whales2human/blob/f374ed3376c039b9a635bf2b978cb26293f3afb7/experiments/one-wearer/PLAN.md#clock-audit-before-scoring)

**Both instruments rode one sperm whale. Four apparent partner updates
passed a check for shared clicks. They reduced next-minute depth Brier
error from .18965 to .17788.** At those four moments, using B’s own
direction instead of A’s gave exactly the same predictions. This
counterexample concerns the physical wearers. Other whales may have
made sounds recorded by either device.

We added a check on earlier pressure that blocked all four. That was
one fewer challenge than our minimum of five. On four Dominica dates
the forecast with the pressure check made the error slightly worse.

## What one body can tell us

The 3S field team identified [the two 248 instruments on one whale](../../SOURCES.md#s164f-double-deployments)
and the two 241 instruments on different whales off Norway. These
assignments do not use the click times. We used the otherwise
[excluded second view](two-tags.md) only to test a failure mode.
The other known double deployment, 250, lacks a second click list.
The short 248a list ends well before the long one. We restricted both
directions to their [shared recording period](../../experiments/nor-control/coverage.md).
Never count the extra hours on b as missing matches.

Earlier work [on different rhythms](../current/one-body.md) checked
depth at the clicks. We wanted to check the [movement forecast](../current/paired-search-restart.md)
even when the two lists have long gaps. Regular pressure readings
allow that comparison. The [listener guide](../current/listener-summary.md),
[listener map](../current/listener-map.md) and [alignment study](../current/rise-alignment.md)
describe the shared-movement and timing problems. All dates in this
analysis have already been studied. Each Norwegian comparison is one
deployment. Different tags, directions and clock settings do not
multiply the animals.

### Counting openings without using movement to select them

Use the [#5733 activity detector](https://github.com/DenisSergeevitch/whales2human/pull/5733)
fitted on 18 earlier Norwegian tags. A restart is a return after
20–120 s. Call its opening shared when a regular five-click pattern
near it matches both lists within three seconds with all four interval
differences under two milliseconds. This is a narrow comparison.
Eight openings on 241 lacked even a qualifying five-click pattern
on A. We also tested a detector requiring five consecutive regular
clicks to start any series.

| Devices and rule | Starts | Shared | Others | Others with a B restart within 3 s | Others passing pressure |
| --- | ---: | ---: | ---: | ---: | ---: |
| 248 one wearer, learned | 44 | 40 | 4 | 2 | 0 |
| 241 two wearers, learned | 53 | 10 | 43 | 0 | 43 |
| 248 one wearer, consecutive | 39 | 35 | 4 | 2 | 0 |
| 241 two wearers, consecutive | 56 | 10 | 46 | 2 | 45 |

At 20 s after the opening, we checked the earlier depth differences
at three minute-spaced times. We required at least 20 m in two of
three readings. All unshared openings above had enough pressure
history. Four on the single wearer fall short of the required 20.
A separation of the pressure tracks is compatible with distinct bodies.
Similar depths could also arise when two animals swim together.

### Forecast on the actual decision grid

From B’s current minute predict a strictly deeper reading one minute
later. C uses both movements and previous search context. On a
restart F moves the odds in A’s earlier direction. G uses F only
if the opening passes the shared-pattern check and the restart
selection survives both one-second shifts. Otherwise keep C.
P additionally requires the earlier depth separation. For these
forecasts we compare B’s measurements at 300, 240 and 180 s before
issue with A’s depth interpolated there, using data through 80 s
before issue at the latest. Keep the same rows for every forecast.
The parent fit uses 36 other annotated decisions. Equal weights
within direction, then across directions within date, then across dates.

| Learned detector | Scored / issued | Restarts | G / P updates | C | G | P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 248 | 33 / 33 | 25 | 4 / 0 | .18965 | .17788 | .18965 |
| 241 | 14 / 14 | 10 | 6 / 6 | .14155 | .13759 | .13759 |
| Dominica | 57 / 58 | 15 | 13 / 10 | .13451 | .13509 | .13558 |

On 248 the four accepted updates split one and three by direction.
Both directions improved. None flipped a binary forecast. Simple
persistence did better still (.12316). Under the consecutive-click
rule four updates also passed and reduced error from .17610 to
.16311. With exposure periods included as a stress, G changed eight
probabilities and two binary decisions in 55 learned forecasts on
one body. P still made no updates.

On 241 the two-wearer gain depended on clock choice. Moving only
the b list three seconds earlier raised P error from a baseline
of .15436 to .17172. The five-second difference between the two
exposure sources left the nominal counts and scores unchanged.
On Dominica, P changed one binary decision against the required
five. It also lost after removing two suspect tags and when
restricting forecasts to the common list extent. The simpler
detector saved .00265, below .005. [All scores, controls and
date deletions](../../experiments/one-wearer/results.txt).

## Which contribution came from the other tag?

We [specified this diagnostic after seeing the results](https://github.com/maximlafe/whales2human/blob/559a3449dbf6b8c1338d16843b6422ba66e37830/experiments/one-wearer/CHECK.md).
Keep exactly the same moments selected by G or P and change only
the direction used for the odds adjustment to B's last step at issue.
On 248 all four G directions agreed. Two were opposite views of
openings within three seconds of one another. Expanding the search
for shared quintets to six seconds caught none of the four.
On 241 two of six directions disagreed and the saving became a loss
of .00227. On Dominica seven of ten P directions differed. Using B
saved .00565 and corrected three binary forecasts.

The [separate matching check](../../experiments/one-wearer/check.txt)
also held the 44 openings on 248 fixed. All flags were identical for
every millisecond shift of b from −2026 through +3000 ms. At −3000 ms
all 40 matches disappeared. On rebuilding the forecast with b clicks
three seconds earlier, 23 updates passed G and none passed P. These
are deliberate timing stresses. The shift is much larger than
[reported within-record drift](../../experiments/one-whale-clock/README.md).

### Does the sound select better times to continue B's movement?

We [fixed the time comparisons next](https://github.com/maximlafe/whales2human/blob/0505e341281e9658d416cfc85fe6805af01b6fa4/experiments/one-wearer/TIMING.md).
Here every column uses B's latest direction to adjust C. Positive
values are savings over C. All use the same pause-conditioned
decisions. Even the alternatives still use A's history to select
those decisions.

| Local phase on Dominica | Decisions | Update every time | Whenever pressure passes | Only at P triggers |
| --- | ---: | ---: | ---: | ---: |
| 0 s | 57 | +.00100 | +.00451 | +.00565 |
| 15 s | 53 | +.01387 | +.01661 | +.00182 |
| 30 s | 54 | +.00782 | +.00774 | +.00725 |
| 45 s | 55 | +.00591 | +.00954 | +.00761 |

Each displaced grid favored updating whenever pressure passed over
waiting for a restart. At phase zero, 3,020 of 15,120 allocations
of the ten P updates among pressure-passing rows with the same
direction of prediction and B step sign did at least as well.
Matching both animals’ step signs left only 45 allocations with nine
movable rows, three as good or better. At 15 s all 24 of those
allocations did at least as well. These are [time-selection checks](../../experiments/one-wearer/timing.txt)
on correlated observations. They give no population significance.
On 248 updating B every time saved .04993, more than the four G updates.

Retire the forecast. On a new encounter first verify wearers separately
from the signal, record the arrival on B and compare updating B's own
movement at the same opportunities. A pressure screen needs additional
single-wearer challenges, particularly during close and parallel dives.
Neither the failed selection nor a duplicate-device control establishes
whether a whale responded to a sound.

## Replay

From the repository root, keep DATA outside Git. Put the following
files there without renaming them.

* DATA/clall.txt from the [Marques supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69)
  under Related Files, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
  Separate terms unclear. Credit the multi-site field and tag teams.
* DATA/S06/ with the nine tag names in the [plan](../../experiments/one-wearer/PLAN.md)
  followed by prh10.mat from [Jacobs et al. v2](https://data.mendeley.com/datasets/msvscjgtfp/2),
  CC BY 4.0, Dominica Sperm Whale Project. [S06](../../SOURCES.md#s06-depth-and-posture).
* DATA/[Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata),
  Wensveen et al. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
  Norwegian RC marks and calibration depths come from repository extracts
  of Burslem, Miller and Isojunno [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
  (OSF g698z v1, CC BY 4.0). Credit the 3S field and acoustic audit teams.

The [field report](../../SOURCES.md#s164f-double-deployments) supplies
the assignments, Table 3.1 note 1 and Figures 3.8–9. No manual annotation.
Use Python 3.12.3, NumPy 2.6.0, SciPy 1.17.1, scikit-learn 1.8.0,
joblib 1.5.3 and threadpoolctl 3.6.0 in the active environment.

```sh
cd experiments/one-wearer
sh replay.sh /absolute/path/to/DATA
```

[Inputs](../../experiments/one-wearer/inputs.py) check [pins](../../experiments/one-wearer/input.sha256).
The [detector](../../experiments/one-wearer/detector.py) and parts of
the [main replay](../../experiments/one-wearer/score.py) adapt #5733
so no other PR checkout is needed. The replay checks every issue
on click prefixes. It reuses classifications whose entire input
precedes the cutoff by at least 20 s, recomputes the last 31 seconds
and reruns the span decisions. Each panel also has a full prefix check
on its first issue when present. The [second implementation](../../experiments/one-wearer/check.py)
shares the detector, uses the [scan joins and QR solver](../../experiments/norway-clock-decomp/recount.py)
and recomputes openings by sliding windows and depth by a separate
interpolation. It checks 24 opening tables, 28 issue flows and 46
forecast summaries. The [last analysis](../../experiments/one-wearer/timing.py)
checks the exact assignment average against enumeration on small panels.
Expect the [synthetic tests](../../experiments/one-wearer/tests.py)
to pass and score, check and timing to reproduce byte for byte.
Codex implemented and replayed the comparisons for @maximlafe.
