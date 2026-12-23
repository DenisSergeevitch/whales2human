# Did younger whales draw closer to the newborn after faster clicks?

[T-320 · #320](https://github.com/DenisSergeevitch/whales2human/pull/320) ·
@Waland2 with OpenAI Codex · exploratory · [Plan](../../experiments/age-distance-plan.md) ·
[Replay](../../experiments/README.md#age-and-distance-to-a-newborn)

**Retire this forecast.** On 38 occasions during one birth, giving
younger whales an extra move toward the newborn after a quick opening
helped 15 times, hurt 19 and changed nothing four times. Simply keeping
the latest distances gave the smallest error. We could compare ages
in the same scene, but we could not identify which whale called.

## One opening, ten worse predictions

Consider the forecast **26 min 10 s** after delivery. The first five clicks in
[Aluma et al., S05](../../SOURCES.md#s05-birth-encounter) CSV row 1834
took 0.66704 s. On the assumed clock, click five came **66.085 s before**
this forecast. Three young and five older whales were visible at all
three measurements in [Maalouf, DelPreto et al., S237M](../../SOURCES.md#s237m-newborn-contacts),
Figure 4E. For each young whale subtract the older whale’s distance
from its own. A smaller difference means the younger animal is
relatively closer to the newborn.

| Young / older | Project recent movement | With clicks | Observed 10 s later |
| --- | ---: | ---: | ---: |
| Accra / Rounder | 0.276 | 0.109 | 0.555 |
| Young of year / Rounder | 0.805 | 0.639 | 1.381 |
| Ariel / Rounder | −0.237 | −0.237 | 0.000 |

Units are newborn body lengths. Accra was already getting closer to
the newborn, but less quickly than projected. The youngest companion’s
gap grew. Both were farther away **relative to each of the five adults**
than projected. Subtracting 0.16648 made all ten comparisons worse.
Ariel’s projection was already zero, so her five comparisons tied.
Mean absolute error rose from 0.3334 to 0.4444. Removing any one
possible caller still costs 0.0832 to 0.1665. Of the 121 whole-second
clock shifts below, 110 trigger a positive reduction here. Any
positive reduction hurts this set of pairs. The other 11 do nothing.

**A win too.** At 32 min 30 s (row 2033, span 0.5866 s), Ariel’s gap
had increased to 0.363 lengths but then fell to zero. Her contrast
with Rounder was projected at 0.527, updated to 0.321 and observed
at zero. The adjustment helped 11 of 12 pairs, cutting average error
from 0.828 to 0.646. Every single-caller exclusion still saved at
least 0.168. Holding the latest distances gave 0.637.

## Same scene, different ages

The field history in [S05](../../SOURCES.md#s05-birth-encounter)
identifies four young companions of the newborn (Aurora, Accra,
Ariel and the young of year) and six older females (Rounder, Atwood,
Lady Oracle, Fruit Salad, Soursop and Snow). Exclude Allan, the
15-year-old subadult male. These ages come from field observations.
The comparison holds the scene and the selected sound fixed across
age groups. Family role, sex, visibility and individual tendencies
can still differ. The newborn is the reference throughout.

At ten-second grid times, take each whale’s nearest plotted distances
at −13, −3 and +10 s, within 1 s each. Add half the change between
the first two to the second. Floor all distances at zero. Compare
with subtracting up to a quarter length from the young projection
only. For a span of 0.5 s or less give the full reduction, tapering
linearly to zero at 1 s. Also try a constant quarter and the same
acoustic adjustment on both ages. In the latter, only flooring at
zero can change a contrast. Average absolute errors equally across
pairs at each time, then equally across times.

| Recording | Times | Pair comparisons | Hold | Project | Young cue | Constant | Both ages |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CETI23-282 | 20 | 182 | .8999 | .8797 | .8809 | .8738 | .8699 |
| CETI23-283 | 15 | 199 | 1.1518 | 1.1800 | 1.1840 | 1.1750 | 1.1664 |
| CETI23-292 | 3 | 29 | .1876 | .4351 | .4608 | .4883 | .4162 |
| **All** | **38** | **410** | **.9431** | **.9631** | **.9674** | **.9623** | **.9511** |

The [first commit](https://github.com/Waland2/whales2human/commit/634c7ebff460ef9ecf301eb5cb9f21892e263f63)
set failure at nonpositive saving over projection with ≥12 times and
≥5 changed. We had 34 changed. The saving was **−.00426**. A candidate
needed ≥.02 and the other guards. The small loss can change sign.
Deleting one occupied minute at a time gives −.01090 to +.00025.
Removing one individual gives −.00960 to +.00052 (positive without
Snow). Removing Rounder, the mother, gives −.00130. Removing minute
24, when a pilot whale made contact, gives −.00272. Rotating the
reductions independently within each file did at least as well in
794/900 placements including identity. Rotations keep the sequence
but compress missing stretches. They are an alignment check.

## Who called, and when?

The single hydrophone gives no secure link from an annotated row to
a filmed whale. There is no direct-path or travel-time check. We do
not treat local role numbers as individuals. For each selected call,
remove **all pairs containing one possible caller**, or none if the
caller is outside those scored. Recompute the mean over remaining
pairs. Allowing the caller to vary freely across times gives average
savings from **−.03603 to +.02683**. Eight times lose under every
choice and five win under every choice. These bounds assume one
source per opening. They cannot correct mixed marks, echoes or the
newborn’s own motion. Dropping both openings with another series’
click within 2 ms of any of the five leaves 36 times, .98876 → .99234.

The primary rule uses the latest fifth click 65 to under 75 s before
the forecast on the [T-237 clock](../../experiments/newborn-contact-plan.md).
The papers describe synchronization, but the public table gives only
file-relative times. A ±60 s error would still put the selected mark
before the forecast. The margin is an assumption, not a measured
clock bound. Shifting all file origins together by every integer
second from −60 to +60 and reselecting calls saved −.01250 to +.01131
(69 positive). Changing the video grid origin by 0–9 s gave four
positive settings, best +.01484. None reached .02.

The planned **short lead**, 5 to under 15 s assuming exact origins,
gave .95111 → .94898 on 37 times, 409 pairs. Holding gave .91506.
Removing four competing openings reversed the saving (.90022 → .90062).
Integer shifts saved −.01250 to +.02314.

**Between whole seconds.** Prompted by [T-322](https://github.com/DenisSergeevitch/whales2human/pull/322),
we then checked every shift in the same range. Each file boundary
and fifth click can cross a window edge. Check those exact shifts
and one point in each open interval, where the choices are fixed.

| Lead | Boundary and interval checks | Times per shift | Saving over projection | Seconds reaching .02 and beating hold |
| --- | ---: | ---: | ---: | ---: |
| 65 s | 6,413 | 34–41 | −.01758 to +.01310 | 0 of 120 |
| 5 s | 5,701 | 29–39 | −.01758 to +.02361 | 3.67 of 120 |

The 1570 s example stays eligible throughout the 65 s test and gets
worse across 107.34 s of shifts. The shorter window met both
criteria only at shifts placing the files about **38 to 50 s earlier**.
On the nominal clock every one of those fifth clicks falls after
the forecast. Using movement to select a clock would use the answer.
These durations describe a common shift, with no probability attached.
Actual errors could differ by file.

## What challenges the interpretation?

- The measured distance is the shortest gap between two outlines in
  a drone image, scaled by the newborn’s apparent length. It can
  change with perspective or the newborn’s movement. On 371 pairs
  sharing the exact three sampled frames, error rose 1.00616 → 1.00805.
  On 139 pairs where neither projection could hit the floor after
  adjustment, it rose 1.01506 → 1.02515.
- The −13 to −3 s history usually follows the sound. The adjustment
  lost whether the contrast had already shrunk (189 pairs) or not
  (221). A post hoc check at −153 and −143 s, before even the earliest
  assumed first click, covered only 68 pairs. Error rose .8152 → .8281
  on 29 already closing and 1.0125 → 1.0732 on 39 others. The rest
  lack earlier coverage. Subsets reweight times separately.
- Could a different adjustment size rescue it? After scoring we fit
  the **best possible rule** that subtracts between 0 and .25 and
  gives shorter openings at least as much influence. Even its
  in-sample error (.95580) exceeded holding. Giving every time its own
  reduction with knowledge of the outcome yielded .92508. Applying
  the original cue directly to held distances yielded .95995. These
  are sensitivity checks on the same 38 times. The fit minimizes
  error over the points where an individual prediction reaches
  zero or matches the observation. Between these points the loss
  is linear. The independent check scans all 6,430 integer levels
  implied by the plot precision, including those breakpoints.

## Coverage and verification

One encounter on 8 July 2023, also used in [T-237](newborn-contact.md).
No training split or independent replication. The figures, file
spans and prior group result were known before joining. Codex chose
the test, wrote the [scorer](../../experiments/age_distance.py),
and built a [separate calculation](../../experiments/check_age_distance.py).

- Of 81 grid times, 27 lacked history for two whales of each class,
  13 more lacked follow-up and three lacked a full acoustic window.
  Across 810 whale-times, 392 lacked history, 97 more lacked follow-up
  and 321 were complete. The final 254 whale-times represent 24 distinct
  young–adult pairs. Inclusion is conditional on visibility. Each
  time counts once despite shared animals and correlated movements.
- Three of 17 files cover the plotted stretches under the assumed
  clocks. They contain 1,430 rows and 8,162 reconstructed click marks
  through the available 39 gaps. Of 1,308 five-click prefixes, 38
  distinct rows were selected. Five spanned under .5 s and two at
  least 1 s. The file window must fall between the first and last
  marked starts. Missing annotation cannot establish silence.
- The second calculation matched the 410 primary and 409 short-lead
  comparisons to seven printed decimals and verified the fit using
  integer steps. Reading Figure S8D times directly instead of the
  calibrated Figure 4E axis changed the nearest frame around 1957 s
  and, for the short lead, 1687 s too. Primary error still rose
  .95257 → .95652. Short-lead error fell .93760 → .93433.

A decisive next test needs more independent encounters, timed
arrivals from a localized caller and continuous tracks for several
young and adult noncallers. Measure each animal’s own movement toward
the newborn separately from the newborn moving toward it. These
observations cannot establish hearing, a response or a general age effect.
