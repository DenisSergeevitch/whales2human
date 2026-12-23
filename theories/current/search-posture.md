# Does one whale's regular clicking predict a flatter swimming posture on another?

**Inconclusive.** Adding the first whale's time spent making regular
search clicks increased forecast error on all three Norwegian deployments.
On 1 July only seven of 138 comparisons had less than 30 seconds of
regular clicking. We required at least 20 on each side in each group.
Keep the simpler forecast. The small contrast leaves the biological
question open.

T-575 · @Oyshoboy · [#575](https://github.com/DenisSergeevitch/whales2human/pull/575)
· [T01](dive-intention.md) · [first plan](https://github.com/Oyshoboy/whales2human/commit/f6501bbd58ff94f7099c0aa235b8fd7a22e7b5e0)
· [commands and all misses](../../experiments/README.md#search-and-posture).
Codex chose, implemented and checked this exploratory test. These are
the same groups as [#216](../failed/regular-time.md), which predicted
clicking. Here we test average posture, distinct from the stroke
outcomes in [#483](https://github.com/DenisSergeevitch/whales2human/pull/483),
[#498](https://github.com/DenisSergeevitch/whales2human/pull/498) and
[#520](https://github.com/DenisSergeevitch/whales2human/pull/520).

## What could be known

A prolonged search might mark a prey layer worth following horizontally.
Shared dive phase and B's ongoing motion offer a competing explanation.
Use [Isojunno and the field teams' minute summaries](../../SOURCES.md#s148m-norwegian-minute-records)
and the distinct wearers documented by [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks)
and [Lam et al.](../../SOURCES.md#s101t-paired-tag-times). Accept the
archive's wearer assignments. Individual clicks, competing marks, echoes,
direct arrivals and hearing cannot be verified from these bins. Use
Start_UTC as supplied, without fitting offsets. A common shift cancels
within a group. Relative error and travel time could consume the 30 s
minimum buffer. A recorded zero indicates zero coded time only.

At B's minute boundary predict the absolute value of its next minute's
circular mean pitch. Small values could also reflect opposite tilts
cancelling. Use three prior complete minutes on B and four on A ending
30 to under 90 seconds earlier. Require the latest completed bins to
start at least 100 m deep. Use Baseline session coverage throughout.
Of 10,005 ordered opportunities, exclude in order 2,979 for B history,
1,484 for A history or timing, 4,222 shallow and one for target
coverage. The 1,319 cases cover 1,168 distinct B minutes. The trio can
supply two donors per target. Adjacent minutes, repeated dives and
reciprocal directions are dependent.

## First score

Fit [the planned models](../../experiments/search-posture-plan.md)
on the other two groups, keeping overnight records together. Compare
repeating B's last absolute pitch, B history, both histories and both
plus A's latest regular seconds. The joint model includes A's concurrent
pitch, strokes, depth and buzz count. Slopes are per training standard
deviation. Loss is mean squared error in archive units.

| Held out | Short / all | Repeat | B | Both | Plus cue | Slope | Worse / all |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 Jul 2005 | 99/875 | .069333 | .062983 | .077541 | .077547 | +.00257 | 466/875 |
| 1 Jul 2017 | 7/138 | .057505 | .053370 | .052000 | .052246 | −.00357 | 80/138 |
| 5 Jul 2017 | 97/306 | .094373 | .091701 | .091909 | .092663 | +.01774 | 155/306 |
| Equal group mean | 203/1319 total | .073737 | .069352 | .073817 | .074152 | | 701/1319 total |

Error rose 0.45% against a required 1% reduction. Two slopes pointed
toward steeper posture. Dropping one score group without refitting gave
savings from −.000500 to −.000127, the latter after dropping the trio.
Three groups cannot support precise population uncertainty. On 5 July
A row 22668 had 51.6 regular seconds. B row 23394 had absolute pitch
.3625 and the prediction moved from 1.1255 to 1.1635. Conversely rows
22879 and 23605 improved from .6704 to .6339 against .1881.

## Challenges and decision

- Restrict scoring to B not already flattening over the last two bins.
  Savings were −.000002, −.000145 and −.001433 on 397, 62 and 142
  cases. This cannot resolve onset within a minute.
- Rotate A's cue independently within each ordered eligible series
  and refit. 838/999 matched or beat the gain (required fewer than 50).
  Rotations preserve ordered runs except at the wrap but bridge gaps
  and can separate cues from dive phase. This is a timing control.
- Move A one minute earlier and rebuild. The [first scorer](https://github.com/Oyshoboy/whales2human/commit/d7cb2008edc0990bb69c9e3b3fd1869cb4c16642)
  lost .00011570 on 1,321. Independent rolling eligibility and all
  timestamp differences found two more links at donor record ends
  (4579/2475 and 3807/2368). [Moving the cutoff before lookup](https://github.com/Oyshoboy/whales2human/commit/f56fd38f0dec2a2681cdf4f5d3625e252e09e6ee)
  gave 1,323 and lost .00010964 despite gains on both 2017 groups.
  All primary cases and scores stayed identical. Both sets now agree
  exactly on row pairs, cue and outcome. This checks implementation
  on reused data.

No threshold changed. Stop here because reshaping short-cue support
on these recordings would reuse outcomes. On new synchronized pairs
require at least 20 short and 20 longer minutes per encounter, verify
received paths, measure prey depth and apply the same forecast against
histories including prey depth. No inference about intent or meaning.
