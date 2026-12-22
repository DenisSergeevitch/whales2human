# T-634 · When even the runner-up cannot rule out a stranger

**At the exported values, two first visits block all five correctly
ranked returns.** Perturbing the pulse intervals by up to half a grid
step lets one return through in 46.4% of draws. None reaches three. In
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment), SAM
and TWEAK each looked like a different enrolled whale. For every original
correct return one of these mistakes had both a closer winner and a
more distant second choice. An identification rule that favors both
advantages cannot keep that return while rejecting both mistakes.

[Plan](../../experiments/pulse-rival-plan.md) ·
[Replay](../../experiments/README.md#pulse-rival) ·
[Precision check](../../experiments/pulse-rival-precision.md)

## Why this goes beyond choosing a cutoff

A click contains pulses. [T-71](../current/voice-marker.md) found
repeatable intervals between pulses. [T-166](remote-voice.md) tried
fixed tolerances on another recorder.
[#592](https://github.com/DenisSergeevitch/whales2human/pull/592) tested
timing between clicks. Here we use the screened tag records from
[#609](https://github.com/DenisSergeevitch/whales2human/pull/609), where
no single cutoff on the nearest distance retained a hit without error.
We knew those profiles and scores. This exploratory test asks if the
**second** distance can rescue even half the returns without errors.

Write x for distance to the closest reference, y for distance to the
next. Consider one shared decision rule using just x and y. It either
takes the nearest name or abstains. If it takes a name it must also
accept any smaller or equal x with larger or equal y. This includes
ratios, differences and joint cutoffs, even ones picked after seeing
all the answers. It excludes rules that also use candidate identity,
library size, the third match or other acoustic information.

| Query on its own tag | Closest name | x (ms) | Next name | y (ms) |
| --- | --- | ---: | --- | ---: |
| New SAM 091b | ATWOOD | 0.02917 | TWEAK | 0.18125 |
| New TWEAK 078c | TBB | 0.02292 | FRUIT | 0.12917 |
| FORK 085a | FORK | 0.06250 | JOCASTA | 0.14583 |
| FORK 090b | FORK | 0.07500 | JOCASTA | 0.13333 |
| TBB 091a | TBB | 0.05833 | TWEAK | 0.06042 |
| TBB 097a | TBB | 0.02500 | TWEAK | 0.04792 |
| JOCASTA 133a | PINCHY | 0.07500 | JOCASTA | 0.13750 |
| LAIUS 134a | LAIUS | 0.04717 | ATWOOD | 0.05900 |

SAM blocks both FORK returns. TWEAK blocks both TBB returns and LAIUS.
JOCASTA already loses to PINCHY. All six winners stay fixed and the
two witnesses suffice even if **every pairwise distance** moves by
up to 0.001 ms independently. The two ordered distances can each
move by at most that much, so we required gaps exceeding 0.002 ms
between first and second and allowed opposite shifts for each comparison.
This post-score check perturbs derived distances. We overstated its
scope when we said it covered rounding of the underlying measurements.

## What changes when the intervals move?

The [review](https://github.com/DenisSergeevitch/whales2human/pull/634)
identified a fragile comparison. The gap between the nearest distances
for TWEAK 078c and TBB 097a is about 0.0021 ms. Half a nominal interval
step is about 0.0042 ms, or 0.0040 ms on sw134a. We knew the reviewer's
44–47% escape frequency for TBB 097a before this retrospective check.

Following the [review protocol](../../experiments/pulse-rival-precision.md#review-follow-up-on-pulse-interval-steps),
move each usable interval independently, uniformly within half a step
of its export. Rebuild profiles and all comparisons on the same screened
series. Each cell counts **blocked correct ranks / correct ranks** in
1,000 draws. The counts agree for blocks by first visits alone and
blocks by any error, including masked challenges. No return ties.

| Return | Seed 609 | Seed 634 | Seed 1634 |
| --- | ---: | ---: | ---: |
| FORK 085a | 1,000/1,000 | 1,000/1,000 | 1,000/1,000 |
| FORK 090b | 1,000/1,000 | 1,000/1,000 | 1,000/1,000 |
| TBB 091a | 826/826 | 833/833 | 852/852 |
| TBB 097a | 531/1,000 | 529/1,000 | 548/1,000 |
| JOCASTA 133a | Always wrong | Always wrong | Always wrong |
| LAIUS 134a | 1,000/1,000 | 1,000/1,000 | 1,000/1,000 |

TBB 091a lost the nearest rank in 489 draws. TBB 097a alone could
be accepted without error in 469, 471 and 452 draws respectively.
The remaining 1,608 draws admitted none. Thus the universal block at
the exported values does not survive. No draw admitted two, let alone
the three required to retain the proposal. These frequencies describe
the chosen perturbations. They do not estimate real recording errors.

## How many false names are unavoidable at the exported values?

There are six returns from four names, ten first visits with prior
candidates and six extra challenges deleting the true name on each
return. These last six are paired counterfactuals on the same recordings.
Count a false name for each accepted mistake, including a wrong winner
on an unmasked return. The table gives the **minimum** at each target.

| Require at least this many correct returns | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Threshold on x | 2 | 3 | 5 | 8 | 8 |
| Threshold on x/y | 4 | 6 | 8 | 13 | 15 |
| Any allowed rule on x and y | 1 | 2 | 3 | 3 | 5 |
| Same, no masked challenges | 1 | 2 | 3 | 3 | 4 |

For each set of k correct winners, count all distinct errors at least
as favorable as any of them. Accepting precisely the union of those
favorable regions is allowed, so this lower bound is attainable in
hindsight. Take the minimum over the sets. A second implementation
using a binary accept decision per case and pairwise constraints
reproduced the bounds. None of these minima estimate future error.

One fixed rule, x at most half y, kept only FORK 085a. It wrongly named
TWEAK, PINCHY and SAM on first visits and gave names to the masked
TBB 097a and JOCASTA 133a. A smaller library can itself improve the
ratio. For each return remove each single wrong reference instead of
the true one. With equal library size the masked ratio still looked
at least as good as a correct one on four of six returns. In tag order
above this happened in 0/7, 0/7, 7/8, 8/9, 1/1 and 10/11 comparisons
where the remaining library ranked the true name first. For JOCASTA
only deleting PINCHY allowed that. These deletions are correlated.

Rebuild the library after dropping each of the 12 qualifying dates.
The two-distance ceiling at zero errors was zero nine times, one
without 24 April 2014 or 31 March 2015, and two of five without
19 March 2015. It never reached half. Dropping 29 April 2014, where
[T-71](../current/voice-marker.md) questions both labels, left three
correct ranks out of five and a zero ceiling. Using only median pulse
spacing on the full set also gave zero and required four errors at
three hits. The count depends on which names enter the library.

## What was measured

Of 3,933 Dominica series, 1,423 carried a focal mark. Exclude 47
unnamed, 25 near or after suspected release, one with too few usable
intervals and 109 with competing marks. The last screen removes both
sides of equal-count focal pairs across tags on the same date when
every gap agrees within 2 ms, regardless of clock offset. Similar
rhythms can trigger it. One 54-click row lacks a complete gap list
and cannot trigger the veto. It never enters a selected ten.

Of 1,241 series (7,170 reported clicks), sw114a, sw078b and sw115b
have only 1, 8 and 7 series. Take the first ten by tag time on each
remaining deployment. These 180 series (1,010 clicks) represent 18
deployments on 12 dates. Enroll each name once on its earliest
qualifying date. Use strictly earlier dates only. The two initial
deployments have no library. All other cases have at least two
candidates and no first-place ties.

For each series use the median internal pulse interval and its median
absolute deviation. Across the ten take the median and median absolute
deviation of the centers and the median of the deviations. Sum absolute
differences across those three features. Compare exact fractions
from the table. The [script](../../experiments/pulse_rival.py) gives
the source lines, exclusions and two leading names for every decision.

These are annotated tag wearers. The focal marks may themselves use
pulse timing. Even after screening we cannot identify callers
independently, separate echoes or infer what a listener heard.
The bound applies to this library and these rules. Before using a
name in a response forecast, test a separately calibrated rule with
independent localization and genuinely unseen animals on new dates.
