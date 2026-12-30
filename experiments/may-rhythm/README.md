# T-5026 · The middle click on two recorders

[Result and assumptions](../../theories/current/may-rhythm.md) · [Local plans](plan.md) · [Sources](sources.md) · [Possible third recordings](archive.md)

Take two three-click openings and stretch each to the same duration.
The middle click lands about 67.07% of the way through one opening
and 67.74–67.76% through the other. Does a different recorder see
the same small difference? Can the difference be traced back to the
emitter?

| Test | Result on the selected May examples |
| --- | --- |
| [Transfer the middle position](may-rhythm.md#recorded-timing) | 0.010–0.104 ms absolute error using the matching opening, 5.069–5.602 ms after swapping openings. The original matching already used the gaps. |
| [Change the timing reference](may-rhythm.md#three-different-timing-questions) | Under the stated motion and error limits, received differences constrain the emitted rhythm when the direct component is detectable through the peak. With later centers the bounds overlap. |
| [Construct both explanations](may-rhythm.md#actual-ambiguity-in-arrival-times) | One equal and one varying emitted rhythm give exactly the same 12 arrivals under the extended rule. |
| [Original acoustic contrast](may-distance.md) | +2.695 then −8.164 dB. The required 6 dB advantage on each side failed. Alternative background estimates cannot replace it. |

One reused [S04](../../SOURCES.md#s04-may-recordings) date, two selected
openings, two recordings. Neither direction of transfer is a new
encounter. No behavior was scored.

## Check the two timing constructions offline

From this directory use Python 3.12 with assertions enabled. These
commands need only the standard library and the four rows of
[derived relative times](may-bend-input.tsv). No network or audio.

```sh
work=$(mktemp -d)
python3 -IB maybend.py "$work/models"
python3 -IB maysmooth.py "$work/models"
python3 -IB verify.py "$work/models"
```

[verify.py](verify.py) independently evaluates the exported polynomials
with fractions, checks the joins and bounds between the marks, and
tests the arrival equation for each emission and receiver in each
model. Expect 36 arcs, 12 arrivals per model and identical receiver
times. In the equal case the emitted middle fraction is 0.673906 both
times. In the varying case it is 0.673721 and 0.674201. A tighter
0.45 ms budget makes this particular equal-rhythm recipe exceed the
acceleration limit.

The four input rows are elapsed ticks at 60 kHz, with the time origin
set independently on each recorder. They give the first peak's relative
time, two peak gaps, the correction for the interior winner and the
earliest and latest eligible offsets at each position. The competing
models use the same local observations and the same timing errors.
Only the full replay checks how these quantities came from audio.

## Rebuild from the recordings

Place the [14 pinned files](inputs.sha256) in one flat directory
outside the repository using [these sources and terms](sources.md).
Set `MAY` to that directory. Use a fresh output directory. In the
same experiment directory run the following.

```sh
work=$(mktemp -d)
python3.12 -m venv "$work/venv"
py="$work/venv/bin/python"
"$py" -m pip install -r requirements.txt
"$py" -IB replay.py "$work/results" --may "$MAY"
"$py" -IB verify.py "$work/results"
```

[replay.py](replay.py) checks file hashes before analysis, reconstructs
the 22 links and recomputes 37 local reports. No manual choice during
the replay. The case and methods were selected retrospectively. Keep
the outputs local. Inspect these checks in order.

1. `may.txt` reports 9 double focal, 11 single and 2 double external
   links. No qualifying contrast reversal. [The pressure report](may-distance.md#reproduce)
   covers the background, distance, copy and power controls.
2. `may-rhythm.tsv` has 16 rows. The primary radius is 21 samples
   (43 including the center). `may-statistics.tsv` must match the
   four-row input byte for byte.
3. `may-rhythm-bounds.tsv` has 525 comparisons and
   `may-bend-bounds.tsv` has 3,456. `may-tolerance-late.tsv` gives
   the first overlap of the two common bounds at 28 ticks for the
   10% RMS floor. This is a property of the bound.
4. `may-smooth-models.tsv` includes the failed tighter budgets.
   The final command verifies the two constructions at 0.5 ms.

The source links for the two archive leads are separate. No archive
contact, retrieval of additional animal data or cross-year pooling
is needed for either replay.
