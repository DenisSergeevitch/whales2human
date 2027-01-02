# Which companion's depth? A falsification of two apparent pulls

26 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit of
[T-2061](../../theories/failed/towards-buzz.md), following the
[movement guide](../../theories/current/listener-summary.md). Base 8f7bf60a.

**Closest result:** T-2061 found +5.97 and +7.24 m toward b and c in 51 and
40 cases with the same listener a on 10 September 2003 in the Mediterranean,
the exact encounter reused here, and only a movement favoring the buzzer
when the two companions point opposite ways can distinguish targeting that
whale from moving toward their common depth layer.

I saw the published scores, breakdowns, clock checks and source code, and
verified the download digest. No new case scores seen. The two directions
are selected for their positive results. The seven-date parent failed overall.
[T-641](../../theories/failed/third-depth.md) asks about convergence of two
listeners in Norway. Here there are two possible targets for one listener.

## One group, no holdout

[Marques and field teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
supplement f35af43, clall.txt SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Local use only. Each row below uses the whole available listed interval on
the same date, including overlapping time, with the parent hunt and grid
exclusions below. No splitting, new annotation, training outside this group
or reservation. Other views of these deployments remain spent.

| Tag | Role | Seconds added, [T-1284](../sonar-on/clock.txt) |
| --- | --- | ---: |
| sw03_253a | listener | 0 |
| sw03_253b | sender or alternative | 582.55 |
| sw03_253c | alternative or sender | 2363.91 |

These are tag lists and pressure tracks, with putative wearer clicks.
Clock alignment used shared runs. That cannot verify the source of any buzz.
No waveforms, independent arrival times, attachment log, sampling or drift
bounds here. Test all four combinations of ±1 s added to b and c around
nominal (stress beyond the 0.38 s triangle mismatch, no guarantee).
Distinct depths help separate tracks. They cannot exclude copying.
No claim of reception, causal order or silence.

## Reproduce then try to break it

Copy the [parent scorer](../towards-buzz/towards_buzz.py) rules, including
its join at exactly 1 s. Sort each list by seconds then depth, add offsets.
A buzz is ≥10 consecutive gaps <0.1 s, joining qualifying runs ≤1 s apart.
Split hunts at gaps ≥480 s, keep spans ≥600 s with median click depth ≥200 m,
including endpoints. Depth uses linear interpolation when the nearer
bracketing click is ≤10 s away (constant extension up to 10 s at ends).
Depth increases downwards.

For a, regress next 60 s depth change by least squares on intercept,
changes over the last 60 and 20 s, depth minus median of all depths ≥200 m
divided by 100, log of minutes since hunt start, and squares of the latter
two. Use each hunt's start +60 s in 5 s steps strictly before end −60 s,
current depth ≥200 m and all values finite. Residual R(t) is actual minus
fitted change. This reconstructs an **in-sample description**. Interpolated
depth, hunt membership, model and follow-up use later data. No live forecast.

For each sender separately take g from later first click +70 s every 5 s
strictly before earlier last click −130 s. Require sender hunting at g−5,
a in one hunt from g to g+60 and ≥60 s into it at g, both respective depths
≥200 m and ≥30 m apart, finite R(g). Keep directions with >96 eligible ticks.
A buzz gets the first eligible g in [end+5,end+10), otherwise abstain.
The 5 s allowance is inherited, not a measured travel time. Score
S = sign(sender depth at g−5 minus a depth at g) × R(g).
Reproduce the mean excess exactly by subtracting from each S the mean
at the same index rotated by every integer 24 through N−25 inclusive
modulo N eligible ticks for that direction (parent sampled these turns).
Report sums divided by all cases as contributions, separately and pooled.

At the **same** g−5 require the alternative hunting at ≥200 m and ≥30 m
from a at g. Otherwise mark unavailable. If the two signs agree the decoy
gets exactly the same S. On opposite signs it gets −S. Flag competing
evidence if a or the alternative has a listed buzz intersecting [sender
start−5,g] inclusive. Keep all in accounting, abstain on flagged cases for
the primary contrast. This screen cannot find every copied click.

Primary is mean S minus decoy score on unflagged opposite cases, one vote
per buzz. Compare with the identical contrast using R at sender start−60,
keeping the same signs, on cases with that minute within one a hunt, ≥60 s
history at its beginning and finite residual. Also compare with S at all
other eligible grid ticks ≥120 s away in the same a hunt with both targets
qualifying and the same two opposite signs, averaging controls per case
then differences across supported cases. This breaks exact timing while
keeping geometry and a's dive. Controls can include real buzzes.
Report individual wins, ties and misses by within-sender buzz ordinal
(1-based, before exclusions), missing controls, hunt means and range
dropping each represented a hunt. Check signs using the last listed depth
at or before each geometry time within 10 s instead of interpolation,
on the same primary set with the same 200 and 30 m floors.

A sender-specific lead needs positive primary, positive paired differences
against both controls, both senders positive, and positive after dropping
any one hunt and under every clock stress. A nonpositive contrast fails
that prediction. Missing support leaves it unresolved. Recount independently
from the lists. No inference from treating buzzes as independent.

## What could this study detect?

This audit can establish exactly which contributions permit an equally
good alternative and falsify a descriptive directional advantage (>0 m).
One selected date becomes zero on deletion. Even perfect date agreement
gives one-sided sign probability 1/2, so a listener effect of any size
cannot pass a 5% date test. No absence inference or progress check.
Replay with Python 3.11+ and NumPy from root using
`python3 -I experiments/buzz-depth-decoy/score.py "$D/clall.txt"`
and `python3 -I experiments/buzz-depth-decoy/check.py "$D/clall.txt"`.

## Dated challenge after seeing the five cases · 26 December 2026

All five point down. The original contrasts were positive. In the independent
recount also tally all opposite grid opportunities by sign before linking
buzzes, compare choosing deeper on the five decisions, show actual vertical
change separately from residuals, count overlapping 60 s outcome pairs
(strictly positive intersection) and drop each case in turn from the
pre and matched comparisons without rematching. In particular check the
largest S (c116). This diagnoses directional ambiguity and influence on the
same results, with no new gate or claim of independent confirmation.
Report Monte Carlo standard error of each parent 999-draw mean using the
population SD across its allowed shifts divided by sqrt(999).
