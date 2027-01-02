# The same two measures of dive phase allow opposite Gulf comparisons

T-4386 · [#5851](https://github.com/DenisSergeevitch/whales2human/pull/5851)
· 2 January 2027 · Performed by @weals-theater with OpenAI Codex

**Of 73 encounters in the original test, 52 permit an exact match on
two measures of recent activity. In those 52 the difference in net
sinking can range from −.02469 to +.19334 with those means held fixed.**
The remaining 21 had a larger original contrast and lie outside the
available comparisons. We cannot carry this range over to them.

This is a sensitivity analysis on spent recordings. It reproduces
[@Tenischev's original result](../../discoveries/down-after-a-call.md)
of +.115 over all 73 encounters. It also reproduces the +.031 after
the stricter comparison suggested by @siriusfreak. The recorded
association stands. The contribution of the call beyond the moment
in the dive cycle remains open.

[First plan](https://github.com/weals-theater/whales2human/blob/b070db410da20e13334071be8edf8da29486a680/experiments/echo-balance/plan.md)
· [Program](../../experiments/echo-balance/analysis.py)
· [Every encounter, weight and omission summary](../../experiments/echo-balance/result.txt)

## How a single encounter can reverse

Take encounter 1 in the original test. Compare the marked call with
a weighted average of other moments in that recording. Both of these
choices match its preceding 15-minute balance of sinking and rising
echo pieces and its preceding six-minute count of pieces exactly.

| Moments after the marked call | Weights | Call minus comparison, 6–18 minutes later |
| --- | --- | ---: |
| 18 and 21 minutes | ¾ and ¼ | −.24305 |
| 33 and 51 minutes | ⅓ and ⅔ | +.23807 |

We chose those extremes **using the outcomes**, to show what the
constraints allow. Neither is a prospective forecast. These controls
can include the consequences of the call itself. Only 26 of 73
encounters allowed exact balance using earlier offsets alone, 33
using later offsets alone, and 13 had a single exact match anywhere.

## Separating the choice of encounters from the choice of weights

The original comparison gives equal weight to all eligible offsets
within each encounter. The strict version keeps offsets showing at
least as much ascent and at least as few pieces. That can overshoot
both measures. Exact balance allows nonnegative weights summing to
one on all eligible offsets. It matches both measurements **on average
within each encounter**. No sound is moved from one encounter to another.
Each supported encounter then counts once.

| Panel and support | Encounters | Uniform | Strict | All exactly balanced differences |
| --- | ---: | ---: | ---: | ---: |
| Original test, any balance possible | 52 | +.09000 | — | −.02469 to +.19334 |
| Also has a strict comparison | 48 | +.08495 | +.04175 | −.03255 to +.19117 |
| Outside balance support | 21 | +.17838 | — | unavailable |
| Earlier material, any balance possible | 49 | +.05576 | — | −.09070 to +.17689 |
| Also has a strict comparison | 48 | +.05547 | +.03768 | −.09218 to +.17802 |
| Outside balance support | 38 | +.21823 | — | unavailable |

A dash means no strict estimate on that exact roster was requested.
The earlier panel reproduced +.12672 across all 87 and +.01995 on
the 61 with a strict comparison. Panels are kept separate. Neither
provides new evidence of transfer.

Among the 52, 15 encounters favor more net sinking for every balance,
seven favor less, and 30 allow zero. All 44 single date-group deletions
leave both signs possible. One of 16 deployment deletions changes this.
Without dep03_s1, the 45 remaining encounters give **+.01579 to
+.22935**. Encounter 43 alone in that deployment stays negative from
−.76523 to −.74675. In the earlier panel the corresponding counts
are 15, six and 28, with both signs possible after any one date-group
or deployment deletion. These are feasible ranges, not confidence
intervals.

## Why checking triples is sufficient

The weights must satisfy three equalities, one for their sum and two
for the histories. If more than three weights are positive, their
columns are dependent. Move along that dependence in a direction that
does not worsen the objective until one weight reaches zero. Repeat.
An optimum exists on a point, segment or triangle. The program checks
all such supports with rational arithmetic, then solves both full linear
programs separately. A second implementation from the same piece tables
also recovered both panels, including the deployment exception.

This tests a choice of comparison. The nearest three offsets, a fitted
[history forecast](../failed/gulf-phase.md) and the [surface-mark
check](surface-controls.md) answer different questions. Two means need
not determine the physical dive phase. The receiver measures changes in
echo delay. Movement towards it, detection loss and the caller's own
dive are possible. The result identifies no listener. To go further,
fix the control weights without outcomes, collect independent encounters
with synchronized tags and measure both animals' motion before arrival.
See the [listener guide](listener-summary.md).

## Replay

From the project root with Python 3.12 and SciPy 1.17.0 run

```sh
python3 -I experiments/echo-balance/analysis.py
```

Expect 52 and 49 supported encounters, both signs attainable in each
panel and agreement with the full programs. The [plan](../../experiments/echo-balance/plan.md)
pins the six public [#4386 tables](../../experiments/group-turns/)
and describes coverage, clocks and the ±2 h date grouping.
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI via NOAA NCEI. No raw sound, new locations or external
data were added.
