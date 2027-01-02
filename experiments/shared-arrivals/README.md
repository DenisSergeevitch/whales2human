# Two wearers and the callers neither tag names

[T-4441](https://github.com/DenisSergeevitch/whales2human/pull/4441)
· 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**The sign can reverse with the very same clocks, wearer assignments
and recorded calls.** In one minimum-edit fit, giving all unassigned
calls to a third voice yields **2.47 fewer changes** than the random
order mean. Alternating two outside voices within each stretch of
unassigned calls yields **21.89 more**. Neither assignment inserts
a missed call. These are possible reconstructions under stated
rules, not identified voices.

[First plan](plan.md) · [Exploratory follow-up](sensitivity-plan.md) ·
[Proof](proof.md) · [Full results](results.txt) ·
[Scope](../../theories/current/shared-arrivals.md)

## Why time two lists together?

[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks when a path changes source more often than random order.
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
allows each recording to miss calls. In
[#4418](https://github.com/DenisSergeevitch/whales2human/pull/4418)
we found apparent repeats even in shared parts of the lists.
Here a weaker excess of changes could survive some repeats. Following
the arrival-order question in [@aklto's #1940](../../theories/current/cross-view-callers.md),
use **one time conversion per pair per date**, never a separate offset
chosen for each call.

Assume two different wearers, one shared first click per matched
event and the recorded order as the true order. At a wearer call
assume the wearer's own tag can receive that click no later than the
other tag. Allow a fixed unknown offset plus a relative rate within
20 parts per million of one. Allow ±0.5 ms uncertainty per start in
its own clock. Each tag supplies a yes/no claim that its wearer made
the call. Count one edit per changed bit. A double yes must lose at
least one yes. Two no answers allow **any** outside caller.

At minimum edit count, retain all assignments compatible with
these tests. Reassigning an outside voice to another outside voice
requires no bit edit. The interpretation would change if a zero
meant an unclassified wearer as well as a nonwearer.

## Input and coverage

Used the 3,933 entries of [S19A](../../SOURCES.md#s19a-retagged-deployment),
Dominica Sperm Whale Project recordings reannotated by Assayag,
Gero, Paradise and Diamant. The 14 dates have all been used before.
There is no held-out test. [@lemonleks's paired list](../../tools/coda-pairs.md)
supplies links between two recordings. We keep all rows as barriers
to adjacency. The [plan](plan.md) gives source revisions, checksums
and rules.

* Exclude from endpoints all 59 late marks under
  [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254),
  501 on two dates with clock breaks, 14 with tied starts and 212
  failing a row check. There are 3,147 usable rows.
* Of 461 links, 18 fail the part or doubled-click rule. No remaining
  link fails uniqueness and 107 fail endpoint checks. Selecting the
  pair with most usable links each date retains all 336.
* Among 334 steps between successive usable links, 15 do not join
  consecutive rows in the same order on both full lists. A further
  22 cross a recording or bout boundary, 60 have insufficient
  separation and 41 fail the extra first-click alignment screen.
  That screen requires equal click counts and cumulative click
  offsets within 5 ms at each position. It cannot certify matching.
* This leaves 196 changes of position to score on 73 paths, with
  269 shared anchors. There are two dates with paths, numbered by
  order among the retained dates. Twelve dates supply none.

## Primary calculation

For each path with n calls, C observed changes and counts c for its
separate sources, score S = C − n + Σ c²/n. Zero is the expected score
under a random permutation of those same calls. Recompute the reference
after every reassignment or insertion. Sum the path scores. Optimize
the lower and upper ends separately over all minimum-edit fits. A
noninteger value is an excess over an expectation, not a fractional
call.

| Retained date | Paths | Steps | Double yes | Minimum edits | S with no missed calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 12 | 62 | 37 | 38 | −16.06 to +16.17 |
| 2 | 61 | 134 | 8 | 18 | −22.83 to +15.59 |
| Both | 73 | 196 | 45 | 56 | −38.89 to +31.75 |

Both planned predictions hold. Each date exceeds ten steps and
together they exceed 50. The single clock requires **11 extra bit
changes** beyond the double positives. Both strict signs of S are
possible, including after dropping date 2, the larger date. These
are attainable extremes conditional on the assumptions. They do
not estimate a frequency of tag errors.

An unlisted call may be placed in any internal gap of a path. Allow
any identity, at most one insertion per path and no extra bit cost.
These hypothetical calls need not have a specified duration. With
one such call allowed anywhere in the collection the bounds become
**−40.00 to +33.29**. Allowing one on each path gives **−71.48 to
+63.72**. The endpoints need not use the same insertion pattern.
The question of how many omissions erase a fixed sign never arises
here because both signs already fit at zero.

| Separate change to the rules | Steps | Minimum edits | S without insertion |
| --- | ---: | ---: | ---: |
| No arrival test | 196 | 45 | −39.74 to +33.00 |
| Offset only, rate exactly one | 196 | 64 | −34.63 to +28.97 |
| ±2 ms per reading | 196 | 45 | −39.74 to +33.00 |
| No extra first-click screen | 237 | 56 | −43.93 to +31.74 |

The extrema with fewer edits need not enclose those with more.
Changing the rules can change which assignments minimize edits.
[All date and omission variants](results.txt) use a shared clock
for every path on a date.

## What changes with **only** outside voices?

This [follow-up](sensitivity-plan.md) is exploratory. The initial
[public plan](https://github.com/weals-theater/whales2human/blob/301b9cf8439b3f5a02f8f1ccb7ae86a850082a35/experiments/shared-arrivals/plan.md)
came before scoring. The subsequent plan was fixed locally at
08:29:37 UTC on 28 December 2026, after those scores and before these
extra checks. It is published with their outcomes.

On date 1 the least timing tolerance that avoids edits beyond double
positives lies between **505 and 506 μs** per reading. On date 2
it lies between **1,449 and 1,450 μs**. These are requirements of
the model, not measured clock errors.

Return to ±0.5 ms and no insertions. Choose one minimizing fit per
date by the follow-up's deterministic rule. Hold the clock and
all wearer labels fixed.

| Outside identity assumption | Date 1 | Date 2 | Total S |
| --- | ---: | ---: | ---: |
| One outside source | +1.10 | −3.57 | −2.47 |
| Different every time | +0.60 | −2.72 | −2.12 |
| Alternate two within each outside stretch | +6.64 | +15.25 | +21.89 |
| Least over all partitions | −6.59 | −20.97 | −27.56 |

Alternating the same two identities starting with the same one
achieves the upper endpoint. The [proof](proof.md) explains why.
Even if every outside call were from one single other voice, freeing
the wearer assignments and clocks across all minimal fits gives
−14.13 to +7.40 pooled. Under that restriction, date 2 alone stays
below zero (−5.76 to −3.23). A new outside identity every time gives
−12.97 to +7.74 pooled and −4.10 to −2.39 on date 2.

## Scope and replay

This is a test of what the lists permit under a relaxed model.
Echoes, uncertain attachment, wrong row links, latency or a first
click missed on one side could violate its conditions. We do not fit
travel paths or infer hearing. Neither fitted order nor a positive
excess establishes a response. An independent record of positions
and a third voice marker with its own coverage audit would supply
different information from another fit to these same starts.

From this directory with Python 3.11 or later and the standard
library (checked on 3.12.14), supply the original S19A CSV as
S19A.csv or substitute its local path. Use this checkout's paired
list. No source material is copied into the experiment.

~~~sh
python3 -I score.py S19A.csv
python3 -I verify.py
python3 -I sensitivity.py S19A.csv
~~~

Compare [results.txt](results.txt). [paths.py](paths.py) verifies the
input bytes and selects paths. [switches.py](switches.py) and
[score.py](score.py) implement the exact calculation. Only the
printed decimals are rounded. [verify.py](verify.py) needs no data.
It checks all 21,844 masks through length seven, 1,360 short paths
with insertions, 2,304 artificial clock cases and every budget in
a two-date example. [sensitivity.py](sensitivity.py) implements the
follow-up and checks the precision thresholds a second way.
