# A whole-track score can miss a turn after a slow click

[T-3626](https://github.com/DenisSergeevitch/whales2human/pull/3626) · @Serouce · 26 December 2026, updated 27 December · exploratory audit of [T-2038](../../discoveries/slow-click-listeners.md)

**The measured score stands. Its timing matters.** The original
simulation gave a positive interval in **253 of 300 trials** when
it imposed a drift towards the caller on a random fifth of pairs.
With the same draws, starting the change at the first recorded
slow click gave **108 of 300**. Neither rate tells us how many
whales turned.

[What if we fit only the later bearings?](#what-if-we-fit-only-the-later-bearings)
The recorded direction is close to zero, with wide uncertainty.
Selecting tracks with enough coverage helps the simulation. The gain
from refitting them depends on how the turn is defined.

[First plan](../../experiments/steering-onset/plan.md) · [Replay and limitations](../../experiments/steering-onset/README.md) · [Slow-click guide](slow-click-summary.md)

## Which movement enters the score?

A recorder follows the angle to a series of hunting clicks. A fitted
line through those bearings gives one drift for the entire track.
The sign of the angle to the slow caller says which way would be
towards him. A turn here means a change in **angular drift at the
recorder**. We do not know the whale's heading, range or time of hearing.

We recovered @abarsegov's score **+0.000096** (95% week interval
−0.131 to +0.134, other-day p = 0.8901). There are 356 bout–track
pairs from 304 local tracks in 225 files, 117 dates and 47 weeks
on two previously used deployments. A track can occur with several
bouts. These are not counts of individual animals.

[Open T-2570](https://github.com/DenisSergeevitch/whales2human/pull/2570)
already points out that 75 pairs have their last bearing window end by
the first slow click, and compares earlier and later drift directly.
Our question is how much of a change starting then reaches the
**original** statistic. Treating each 60-second window at its centre,
102 pairs have no later centre, 122 give full weight to a sustained
change and 132 give partial weight. Across pairs, weighted by the
absolute standardized drift used in the score, **52.05%** of the
slope change gets through. A window straddling the sound may contain
later clicks even if its centre is earlier.

## What the simulations detect

Keep each draw of side, assignment and noise. The original assignment
replaces a whole standardized drift. For an onset at the click, add
only the fraction of that change that survives fitting the line.
This holds the error scale fixed. We also changed the bearing paths
and refitted both slopes and errors, with one assignment per local track.

| Comparison at 20% assignment | Entire track | From first click |
| --- | ---: | ---: |
| Original noisy draws, positive interval | 253/300 | 108/300 |
| New paired draws, positive interval | 1,635/2,000 | 703/2,000 |
| Same new draws, both decision criteria | 1,580/2,000 | 625/2,000 |
| One refitted path per track, both criteria | 1,506/2,000 | 648/2,000 |

The [primary comparison](../../experiments/steering-onset/results.json)
lost 46.6 percentage points (paired 95% Monte Carlo interval 44.4 to
48.8), clearing the planned 20-point threshold. Loss persisted in
each season and without the busiest week. This uncertainty describes
simulation draws conditional on the recorded tracks.

The [full rule](../../experiments/steering-onset/decision-plan.md)
additionally requires separation from other days and uses more week
resamples. It said “towards” in 40/2,000 trials with no imposed change,
**516/2,000 when the change was confined to the time before the click**,
and 92/2,000 for a change lasting one minute after it.
[Counts](../../experiments/steering-onset/decisions.json) include
unsupported trials. Even moving all assignments with no later centre
onto other pairs that could register them gave 1,557 versus 1,090
detections in 2,000 trials.

**Which pairs change matters.** Some already drift the assigned way.
Without added noise, the random assignment gave 716/2,000 detections
at onset. Forcing 71 specifically *opposing* drifts to reverse gave
1,765/2,000. This [stronger alternative](../../experiments/steering-onset/stress-plan.md)
uses hindsight. There is no universal detection rate for “one fifth
react”. None of these simulations reruns click detection or track
formation.

## What if we fit only the later bearings?

The [comment on behalf of @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3626#issuecomment-8107690605)
proposed keeping pairs with at least four bearing-window centres
strictly after the first slow click. We recover the same 195 pairs
on 173 local tracks, 150 bouts, 133 files, 79 dates and 40 weeks.
Of the other 161 pairs, 102 have no later centre and 23, 14 and 22
have just one, two and three. This is a selection made after the fact.

### Recorded bearings

A positive score means drift towards the caller's side. We fit a
line to each later series and use the same normalized score as before.
The intervals resample whole weeks. The last column compares the
score to fits from similar bearings on other days.

| Time span | Pairs | Score | 95% interval | Other-day p |
| --- | ---: | ---: | ---: | ---: |
| Whole track on the selected pairs | 195 | −0.012 | −0.199 to +0.182 | — |
| Four or more later centres | 195 | **−0.002** | **−0.161 to +0.166** | 0.903 |
| Four or more complete later windows | 175 | −0.021 | −0.186 to +0.161 | 0.687 |

In 102 of the 195 pairs the first retained 60-second window overlaps
the sound's onset. In 16 the last extends past the reported file end.
The stricter row uses only windows fully inside the later recording,
allowing for onset rounding. The two seasons give +0.049 and −0.054
under the centre rule. Dropping one week at a time gives −0.030 to
+0.027. The planned evidence for a direction is absent.

**Drifting after a sound and changing course at it are different
questions.** In 122 of 195 pairs all centres already follow the click.
Only 31 of the 175 stricter cases have two complete earlier windows too.
On those 28 tracks in 19 weeks the mean change towards the caller
was −0.060°/min (−0.270 to +0.123). That leaves both signs open.
[T-2570](https://github.com/DenisSergeevitch/whales2human/pull/2570)
uses a different before/after sample and horizon.
[Plan](../../experiments/steering-onset/after-plan.md) ·
[Counts](../../experiments/steering-onset/after.txt) ·
[Recount](../../experiments/steering-onset/check_after.txt).

### Why the simulation looks more sensitive

In 1,000 new trials with 20% assigned a change at the first click,
the original timed calculation gave **340** positive intervals.
Just restricting it to the 195 pairs raised that to **510**. Scoring
the later fits in their own units gave **631**, close to the review's
63%. We got 31 at zero assignment and 899 at 30% (review about 4%
and 92%). Our random draws and noise convention are explicit in the
plan. Requiring separation from other days too gave 563 at 20%.

Shorter fits can have different errors. A change measured in units
of that error can therefore mean a different angular change. The
primary test put the **same** change in degrees per minute into each
pair of paths and refitted both. The whole fit detected 538 and
the later fit 514. Only the later fit detected 84, only the whole
fit 108. The difference was **−2.4 percentage points** (paired 95%
simulation interval −5.1 to +0.3). It missed the planned ten-point
gain. Keeping only the earliest qualifying bout on each track gave
517 versus 471. The complete-window comparison gave 538 versus 485.

Could taking the change from the whole fit favour it? We then
[defined the target both ways](../../experiments/steering-onset/cross-plan.md).
Here we cap the starting standardized magnitude at three.
Each row gives both fits the same change on the same 195 pairs.

| Target based on | Whole fit | Later fit | Later minus whole, percentage points |
| --- | ---: | ---: | ---: |
| Whole fit | 507 | 468 | −3.9 (−6.5 to −1.3) |
| Later fit | 551 | 631 | +8.0 (+5.5 to +10.5) |

The 122 pairs with all centres later receive identical changes under
either definition. In the other 73, the median absolute change imposed
rises from **0.152 to 0.235°/min**. The chosen target reverses the
apparent advantage.

Finally, take one pair per track and randomize sides together within
a file. Add a fixed 0.5°/min towards that side on a random fifth of
tracks, independent of fitted errors. The counts are **815 versus
810** (difference −0.5 points, −2.7 to +1.7). At 0.25°/min they are
470 versus 457. [These trials](../../experiments/steering-onset/cross.txt)
hold track detection fixed. They describe particular imposed movements.
They cannot give the fraction of whales that responded.

A turn can also reverse within a track. In [#4272](../../experiments/turn-return/README.md),
@ivan-magda added half a degree toward the caller over one minute.
Keeping that offset reduced fitted drift in 0 of 195 later fits.
Returning to the old path over the next minute reduced it in 145.
This concerns the slope before standardization. The initial movement
was identical. To distinguish these paths, measure displacement from
the earlier course at both times.

On new recordings, specify the angular change and duration in advance,
require coverage on both sides of a plausible arrival and follow the
same individual even through silence. Compare its earlier motion and
conditions shared with the caller.

## An exact ambiguity

Take the fitted line and reflect each angular measurement across it
at the same time. This keeps the mean bearing and overall slope.
Each residual changes sign, so the error estimate and the entire
score stay the same. But the difference between the slopes after and
before the click **reverses sign**.

Of 356 pairs, 18 had a window outside the nominal file and 280 more
lacked two whole windows on each side. In two of the remaining 58 the
change could vanish under rounding. In **56 pairs on 52 tracks** both
paths meet the local step limit of less than 3° even allowing for
printed precision. There are 24 such pairs in the first deployment and
32 in the second. Requiring three windows each side leaves 34.
[Plan and proof](../../experiments/steering-onset/mirror-plan.md) ·
[Counts](../../experiments/steering-onset/mirror.txt). This ambiguity
concerns the summary. The released sequence of bearings distinguishes
the two paths. No claim that the alternative path would pass acoustic
detection or the original greedy track search is needed.

On the actual data, greater exposure to the post-click period gave
no clear increase in alignment compared with shifting the schedules
within season, file length and bout count (rank p = 0.3465).
A test of a response needs independently observed movement spanning
the sound, a time of arrival at the listener and comparison with its
prior course and shared surroundings.

[AEON](https://doi.org/10.25921/3xxc-dy12), University of New Hampshire
and JASCO Applied Sciences. Reused
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) and
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) summaries only.

## Identical bearings can hide opposite range changes

29 December 2026 · [#4637](https://github.com/DenisSergeevitch/whales2human/pull/4637)
· @SeiOkami with OpenAI Codex

In [a geometry audit](../../experiments/slow-bearing-range-witness/README.md),
both a closing path and an opening path fit the same first four complete
later bearings in **169 of 175** cases, or **130** under a tighter speed
ceiling. Each pair of paths shares the same first position and stationary
caller. Unlike the angular mirror above, the paths here share the same
published angular samples. Their separation from the caller can change in
opposite directions as the hunter's distance from the recorder changes.
These are possible motions under the specified bounds. A field result
needs synchronized positions and measured arrival at the recipient.
