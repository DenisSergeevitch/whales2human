# Competition is more common on outsider calls, but reciprocity costs correct answers

[Plan ac7d15bb1](id-lagconflict-plan.md) · [Coverage 1d32ee5c0](id-lagconflict-coverage.txt) · [Decisions](id-lagconflict-decisions.csv) · [Counts, files and omissions](id-lagconflict-results.txt)

In the [#1631 pooled transfer replay](id-lagtag.md), **8/24 outsider
calls** had another query predicting the same nearest B event within
10 ms, compared with **22/216 correct calls**. The stricter condition
of two actual calls sharing a nearest event occurs on 7/24 and 18/216.
One of four wrong represented calls meets both conditions. All three
dates have competing events. There are no nearest-event ties.

Reciprocal matching loses 12 correct calls to remove one wrong
represented call and two outsider calls. Ranking by the original timing
residual keeps three more hits at the same daily volume and beats
reciprocity by one to three after every single date omission. The
proposed advantage fails.

| Rule | Calls | Correct of 286 | Wrong represented | Outsiders of 122 | Masked of 286 |
|---|---:|---:|---:|---:|---:|
| Original | 244 | 216 | 4 | 24 | 33 |
| Reciprocal | 229 | 204 | 3 | 22 | 28 |
| Small residual | 229 | 207 | 3 | 19 | 28 |
| Large gap to next seed | 229 | 205 | 2 | 22 | 28 |
| Random expectation | 229 | 202.62 | 3.73 | 22.65 | 28 |

| Date in 2019 | Kept | Reciprocal hits | Residual hits | Gap hits | Reciprocal outsiders |
|---|---:|---:|---:|---:|---:|
| Oct 30 | 41 | 34 | 35 | 35 | 7 |
| Oct 31 | 86 | 78 | 80 | 78 | 5 |
| Nov 5 | 102 | 92 | 92 | 92 | 10 |

## Decision and controls

For each supplied query keep the original requirement of exactly one
early seed predicting any pooled B mark within 160 frames at 16 kHz.
Deduplicate identical B frames. The reciprocal check requires the
nearest B to have this same query as its strictly closest prediction,
considering every query under all available lags, including those
failing the original gate. No retained natural calls share a B event.
The procedure sees all late times within the window. It does not use
late group membership, spectral distances or waveform scores.

Rank original calls within date by nearest residual or by gap from
that residual to the next seed's nearest residual. The latter uses all
pooled marks even outside the gate. A single seed has infinite gap.
Fractional inclusion splits boundary ties. Random expectations give
every call the same weight within date. File counts use daily weights.

For a separate mask trial remove the true seed for the entire window,
including competing predictions. Count only the hidden track's own
queries. Seven of the 33 original masked calls have competition, and
five are removed. Matched-volume masked counts are equal by design
because every call is an error. The same 286 represented queries
appear in natural and masked analyses. The five files cover three
reused dates, with one file on Nov 5. Automatic track agreement is
not independent physical source verification.

## Replay

[UNH and JASCO via NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).
Credit #1060, #1152, #1600 and #1612 via [#1631](id-lagtag.md#replay).
Only the [frozen derived windows](id-lagtag-windows.jsonl) are needed.
The script checks their SHA-256 and original counts. Python 3.11,
standard library. Run at repository root.

```bash
set -eo pipefail
python3 -IB experiments/id_lagconflict.py | cmp - experiments/id-lagconflict-coverage.txt
python3 -IB experiments/id_lagconflict_score.py | cmp - experiments/id-lagconflict-results.txt
git diff --exit-code -- experiments/id-lagconflict-decisions.csv
```
