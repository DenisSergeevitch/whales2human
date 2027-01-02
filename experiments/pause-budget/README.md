# How much of the late excess comes from sharing one start?

[T-929](../../theories/current/catch-up.md) · [#4334](https://github.com/DenisSergeevitch/whales2human/pull/4334)
· @ormeilu with OpenAI Codex · 28 December 2026
· [Frozen plan](plan.md) · [Full output](output.txt)

**At most 14.875 of the 44.24 extra late starts** can come from redistributing
the early deficit alone on the original comparisons. Even if the reduction
can differ at every comparison, it cannot reach the original catch-up
threshold of half the deficit. The reverse explanation also falls short.
A larger late weight alone can account for at most 19.75 of the 35.46
missing early starts. These are bounds on expected counts with the observed
risk sets held fixed. They do not measure how many whales waited.

## Why the two counts move together

At every marked B start, [#929](../../theories/current/catch-up.md) asks
which of the pauses still under observation at the same time since B last
finished would end now. Each comparison distributes one unit of probability
among those pauses. A is the pool of other annotated voices on that tag.
The age of the latest A ending during each pause determines its band.
Early means more than 0.25 through 2 seconds, late means more than 2 through
4 seconds. The reference keeps B's own elapsed time, recent activity of B
and A, recent A endings before or at B's last end, and running and newly
started A calls. It removes the four band terms from the fitted weights.

Consider sw078a, S19A file lines 1408 → 1416. Two pauses compete. Their
reference probabilities are 0.49768 early and 0.50232 late. Removing the
early weight gives the entire start to the late alternative even though
its raw weight never changed. Such a comparison could produce a ratio of
one. Only 947 of 1,193 comparisons contain both bands, and other bands
usually take some of the redistributed probability too.

Let p and q be the early and late reference probabilities in one set.
Reducing early probability by d adds d × q/(1−p) to late. The most we can
remove is p when another alternative exists. Conversely a late increase
of d costs d × p/(1−q) early, with capacity 1−q when q is positive and
below one. Pure sets cannot move. For each experiment, hold the total
change in the manipulated band equal to its observed difference. Fill
the largest slopes first for the upper bound and the smallest first for
the lower. Transferring any available amount to a higher slope helps.

These bounds are sharp on the [planned domain](plan.md#test). For mass r
on the side being reduced, multiply its weights by
`(r−d)(1−r) / [r(1−r+d)]`. Use r = p for early reduction and r = 1−q
for late increase. Normalizing gives that side mass r−d. In the second
case a zero multiplier represents an infinite late boost in the limit.
The top late slope has capacity only 0.498 against a required 44.24, so
the reverse maximum is a supremum for strictly finite boosts. The code
reconstructs both extremes and checks the probability total in each
changed set and the sum of changes. Tied event ages would use the same
risk set. None occurred in the primary replay.

## Where the threshold fails

D is reference minus observed early starts. L is observed minus reference
late starts. C is L/D. The last two columns give the minimum, one common
multiplier and the maximum. All models were refitted separately before
the two one-band calculations. See [output](output.txt) for each date.

| Risk sets and clock | D | L | C | C from early reduction alone | D from late boost alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original, same tag | 35.46 | 44.24 | 1.248 | .039 / .230 / .419 | 0 / 7.33 / 19.75 |
| Same tag and activity cluster | 35.55 | 31.14 | .876 | 0 / .298 / .698 | 0 / 6.40 / 25.35 |
| Provisional endings | 34.59 | 46.01 | 1.330 | .021 / .241 / .469 | 0 / 10.68 / 24.67 |
| Provisional bands ten seconds earlier | 26.63 | −.94 | −.035 | 0 / .240 / .581 | Undefined |

Within an activity cluster the 0.5 gate **can** be passed by redistribution
alone. The actual .876 still exceeds the ceiling. The stronger restriction
of one common multiplier stays below .5 throughout. The shifted control
uses only earlier clicks and loses the observed late excess, so a positive
boost cannot match its negative L. It can lose history at clip edges.
Using [#3388's provisional clock](../../theories/failed/pause-prefix.md),
removing clicks at and after each return changed neither set of provisional
features at any of the 1,193 returns. Full-row eligibility and labels
remain retrospective. This is an in-sample diagnostic.

On deleting each of 15 date groups and refitting the original comparison,
the early-only ceiling ranged from .395 to .440 and the late-only limit
from 12.71 to 20.71 starts. Neither reached the opposite observed change in
any refit. Omitting the largest date, 2 March 2015, left D = 22.67 and
L = 41.03, with limits .395 and 16.19. On 23 May 2018 alone the pooled
fit gives an early deficit of 2.22 and a **late deficit** of 1.82. These
are sensitivity checks, not independent samples or confidence intervals.
The original C interval spans zero. Neither calculation tests the other
hazard and rotation requirements of #929.

## What was observed

The [plan](plan.md#frozen-reconstruction) lists dates, views, flags,
credits and digests. The same DSWP recordings appear in other studies.
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) provided
3,933 rows with 457 flags. [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
supplied dates only. Of 1,580 candidate origins, 157 lacked roles, two
lacked ends, 363 failed the duplicate screen, six were blocked and 50
lacked follow-up. Of 1,002 waits, 43 were censored.
[Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) gave 847 rows
with 41 flags across 30 sheets, 11 for duplicate checks only. Of 274 B
origins, 17 failed that screen, one overlapped and 12 lacked follow-up.
Of 244 waits, ten were censored.

No return was required to enter follow-up. Of 112,971 risk entries, 5,859
came from 45 censored waits. Eight more censored waits reached no event
age on their tag. The original 121 early and 287 late starts compare
with 156.461499 and 242.760184 expected. The comparison fixes the total
at one per event. It cannot tell whether B would have left the exchange
under a different cue. A change to the set of surviving pauses, shared
activity, mistaken caller labels, timing chosen by A or missing calls could
all affect these numbers. No identified listener, sound path, attachment
or continuous coverage was established. See the [pause guide](../../theories/current/pause-summary.md#where-we-stop).
The decisive next test needs new synchronized pairs with verified calls,
prior activity and follow-up to a fixed horizon even if neither calls
again. Estimate absolute return probability alongside the conditional score.

## Replay

From the repository root with Python 3.13 and xlrd 2.0.2 use the two
CSVs and 30 sheets under D as in [Catch-up](../README.md#catch-up).
Both readers check all 32 hashes. No external code files or audio needed.

```sh
python3 -I experiments/pause-budget/run.py --test
python3 -I experiments/pause-budget/check.py --test
python3 -I experiments/pause-budget/run.py "$D"
python3 -I experiments/pause-budget/check.py "$D"
```

[Plan commit](https://github.com/ormeilu/whales2human/blob/c79e0816aa64684460518bee5b298d6aca05a19a/experiments/pause-budget/plan.md)
and [both implementations](https://github.com/ormeilu/whales2human/commit/e7d8686c1e3ad313c53186d45608f8ca3f98cd92)
preceded the draft at 03:17:50 UTC. The first local scoring run started
at 03:17:57 UTC. Codex used the project readers for #929 and its separate
recount. [The checker](check.py) minimizes a piecewise linear upper bound
at all slope breakpoints. The two primary maxima agreed within 10⁻⁶.
The checker covers the pooled primary only. There were 240 synthetic
normalization checks. After scoring we added explicit multiplier and total
checks, diagnostic counts, capacity at the largest slope and regression
targets. Replaying left the planned scores unchanged.
