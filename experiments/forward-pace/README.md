# Forward pace forecasts on nine AEON deployments

[T-2930](https://github.com/DenisSergeevitch/whales2human/pull/2930)
· 25 December 2026 · @khakhulin with OpenAI Codex ·
[Result and interpretation](../../theories/failed/forward-pace.md)

## Start from the same evidence

@abarsegov's [T-2310](../../discoveries/own-pace.md) measures a
conditional association with the **later** track as the starting
point. [Recount](results/scores.json) from the 13 tables using
the parent's rounded hour and symmetric centring, before changing the
unit of observation. Slopes below give own then other. The last column
only uses earlier files with both histories together for that target.

| Published panel | Later tracks with both | Slopes | Together in a file |
| --- | ---: | ---: | ---: |
| Entrance 2022 | 180 | +0.691, +0.014 | 130 · +0.713, −0.037 |
| Entrance 2023 and 2024 | 144 | +0.683, −0.053 | 71 · +0.792, +0.023 |
| Six deployments inside | 213 | +0.732, −0.015 | 158 · +0.680, +0.038 |

See the earlier [development](../who/development.txt), [test](../who/test.txt),
[same-file](../who/break.txt) and [inside](../who/inside-test.txt)
comparisons. Our forward question has different denominators. A
later row can have several possible earlier matches and a forecast
can go unmeasured. The forward screen also asks for overlap, separate
bearings and no competing B signature in the index file. We use a
past-only local average and fixed weights. This is no correction to
those regressions.

## Start the clock before follow-up

[Plan](plan.md) · [issue and matching](tracks.py) · [score](score.py)
· [full results](results/scores.json). A positive gain is improvement over
history in units of 100 times absolute log error. One row per B at
issue, even when A and B swap roles. The issue time is after the
whole index file. The script rebuilds the decisions with every later
file removed at each issue time. No future file selects a pair,
features, timing or forecasts. The underlying released tracks do
use retrospective detection and direction calibration.

Of 6,691 tracks, 3,582 lacked clear peaks, 243 had a competing B
signature and 2,279 had no distinct candidate A. The bearing rule
excluded another 151 and overlap 50. All remaining tracks had local
history. This left **386 decisions in 190 files on 97 dates**.
There were 165 unique follow-ups from 111 issue files, 46 dates and
31 weeks. No two issued forecasts used the same target row. There
were 51 issue weeks including those with no follow-up. Neither files
nor weeks establish independence of the whales.

| Panel | Checked / issued | History | With A | Gain |
| --- | ---: | ---: | ---: | ---: |
| Earlier entrance | 51/124 | 13.25 | 12.76 | +0.486 |
| Later entrance | 33/127 | 13.28 | 14.94 | −1.655 |
| Inside | 81/135 | 15.88 | 16.06 | −0.187 |
| All | 165/386 | 14.54 | 14.82 | −0.273 |

The three entrance deployments had 51/124, 24/70 and
9/57 matches. Inside, 64 of 81 matches came from Jordan Basin over
five weeks. Georges Basin supplied no issues, Wilkinson Basin two
with no match. [Every deployment and omission](results/scores.json)
· [each UTC issue date](results/dates.csv).

| A's intervals versus local history | Issued | No row | No clear peak | No match | Ambiguous | Checked |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shorter | 224 | 22 | 23 | 78 | 6 | 95 |
| At least as long | 162 | 23 | 12 | 56 | 1 | 70 |

### Attempts to break the comparison

- On 160 checked cases with a donor, errors were **14.47** for
  history, **14.72** with A and **15.20** with a cue from at least
  a day earlier. The actual cue beat the displaced one but still
  lost to history. On the 93 with both earlier and later matches
  the gain was +0.656 going backward and −0.355 going forward.
- Deleting one deployment at a time gave −0.612 to −0.099. Deleting
  one UTC week at a time gave −0.568 to +0.006. The 10,000 week
  resamples in both weighting checks had no empty draws.
- Requiring a wider pulse separation (>0.50 ms) gave 124/303
  (41 checked cases lost) and −0.614. Tightening later matches to
  <0.05 ms gave 145/386 and −0.665. It lost 23 checks, added three
  and changed the matched row in five retained cases. A tighter
  screen can pass over an earlier ambiguous match. Neither ±60 s
  shift of later file times changed any link. Keeping only the
  earliest prediction per target also changed none.
- The [individual rows](results/decisions.csv) give deployment,
  UTC date, line numbers in the corresponding pace table (header
  line 1), status, signed gain and maximum absolute possible gain
  (`leverage`). The [assignment table](results/assignments.csv)
  uses the same line numbers. Never treat the row indices as names.

## What the bounds mean

Let H and Q be the forecasts with history and with the cue, in log
seconds. For a hypothetical later pace y, the error difference is
`100 (|y − H| − |y − Q|)`. It cannot exceed `100 |H − Q|` in either
direction. Assigning y equal to H or Q attains the endpoints separately
for any missing row. This gives sharp bounds under **unrestricted
separate completions**, keeping all checked links fixed. If B was no
longer hunting there might be no such pace. The bounds are a sensitivity
calculation and cannot estimate what happened during a gap.

Arbitrary replacement of just two of the 165 measured outcomes could
erase the loss. That argument ignores what was actually recorded.
The [second plan](relink-plan.md) asks what is possible with later
recorded matches at least as close to the current pulse spacing,
allowing one predecessor per target. Of 165 rows, 121 have one
candidate, 33 have two, eight have three, two have four and one
has six. The 121 without a choice gave −0.018. The 44 with choices
account for 42.86 of the total 45.01 points lost. The spacing-only
solution reduced mean mismatch from 30.11 to 27.53 microseconds but
raised mean delay from 36.85 to 40.85 minutes. It changes **when**
as well as which appearance is scored.

[Linear assignment](relink.py) and an [independent dynamic program](audit.py)
agree on both extrema and the outcome-blind closest solution. The
second method retains a used target only while another source could
still claim it. It counts the possible paths through these choices.
[Separate enumeration](weights.py) within 142 connected components
gives the same product. The [date check](results/weights.json) also
verifies both date-weighted extrema by the two algorithms. No timing
shift or weighting replaces the original result.

## Sources, scope and decision history

[UNH and JASCO Applied Sciences, AEON Raw Passive Acoustic Data,
2025](https://doi.org/10.25921/3xxc-dy12) via NOAA NCEI,
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). The release
requests citation and gives no warranty. See the ledger for the
metadata discrepancy about access. Credit @yesetsissenov for AEON,
@abarsegov for [tracking](../aeon/plan.md), [intervals](../adeon/pace.py)
and [identifying peaks](../who/plan.md), and @Shalimov04 for
[forward pairing](../faster-side-plan.md). Only the public derived
tables are read. No audio copied. Dates, joins and thresholds are
in the [plan](plan.md#data-and-previous-use). All nine deployments
and their other views were used previously. No fresh split.

- [`f97df880`](https://github.com/khakhulin/whales2human/commit/f97df8807cf165c381b0f51a8ca92f522914b7c8)
  was public before scoring. The primary results are in `e6353c9f`.
- [Relinking](relink-plan.md) was specified in `58b89aa0` **after**
  that score, then calculated. Its output is preserved at `d56babfb`.
- [Date sensitivity](weight-note.md) was specified in `b0c5c50d` after
  seeing both the equal-date mean and the primary assignment bounds.
  The group breakdown and reweighted bounds are exploratory.

The hydrophones track directions at one receiver at a time. Phase
distortion, masking, echoes, daily selection, tilt, missing peaks
and direction changes remain possible. The summaries cannot verify
clipping, direct arrivals, path lengths, offsets to a listener or even
a listener's identity. The ordering check concerns file times on one
receiver. A matching pulse width can come from two whales. Earlier
behaviour may already reflect shared hunting conditions. These limits
preclude an inference about whether B responded to A.

## Replay

Use Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0 for exact comparison.
The [manifest](tables.sha256) is local to this experiment. Its four
pace and nine peak files are included on main. From the repository
root set `OUT` to a new directory outside the checkout. Leave Python
assertions enabled. All inputs are local. The run requires no manual identity
decisions or audio reconstruction.

~~~sh
set -eu
: "${OUT:?choose a new external directory}"
test ! -e "$OUT"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd experiments/forward-pace
python3 -IB test.py
python3 -IB score.py "$OUT"
python3 -IB relink.py "$OUT"
python3 -IB audit.py "$OUT" > "$OUT/audit.txt"
python3 -IB weights.py "$OUT"
diff -qr results "$OUT"
~~~

Expect ten tests, 386 issues, 165 checks, gain −0.272800,
[seven lines of recount](results/audit.txt) and seven matching
files. Last digits or tied solutions could differ on other builds.
OpenAI Codex designed the study, wrote both implementations and
checked the tables for @khakhulin. The [recount](audit.py) uses
only the Python standard library to reconstruct decisions from
the pinned inputs and verify all links, date means, gains and
completion bounds. It does not independently verify the original
signal processing or all sensitivity checks. Same analyst and same
recordings. No independent encounter replication.
