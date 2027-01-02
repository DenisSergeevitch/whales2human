# T-5008 · Can a straight array tell an echo from a second source?

[Field example](six.md) · [Vertical test and proof](design.md) · [Plans](plan.md) · [Inputs and selection](sources.md) · [Open question](../../theories/current/hawaii-array.md)

An echo looks as if it came from a point above the surface. On a
straight cable, rotating that point around the cable preserves every
distance to every receiver. In this example the rotated point can
lie underwater. The same late times can then come from a second
point emitting in perfect synchrony with the first.

* On one selected [NOAA PIFSC HICEAS 2017](../../SOURCES.md#s08-hawaiian-array)
  minute, three pulses with two arrivals on six channels give 36 marks.
  Seven geometries fit every mark within 100 µs. For each geometry the
  **two predicted time vectors coincide exactly**. At a fitted 1 km
  range the largest error against the recording is at most 63.350 µs.
* The pressure control fails to identify the path. Moving the extra
  window 1.5 ms away from its prediction improves the flexible fit
  in 15 of 18 pulse-channel cells. The third pulse is sensitive to
  the choice of correlation window.
* A **hypothetical** synchronized vertical string can distinguish a
  reflection in these examples from any one direct underwater point
  under the stated assumptions. With independent 10 cm position
  and 100 µs timestamp errors on both sides, the initial bound
  certifies 75 m. A sharper joint calculation certifies 60 m.
  At 50 m a surface point remains possible. All spans run from
  the upper to the lower station, with the middle 20 m below the top.

These are timing and instrument results on one reused example.
No source count, biological synchrony or preference between physical
stories follows. The string was never observed in this recording.

## Check the design with no data download

From the repository root, use Python 3.12 with assertions enabled.

```sh
python3 -IB experiments/hawaii-array/stringproof.py
```

This checks the supplied coefficients, geometric bounds and 280 direct
controls. Under `H = six`, look for a positive 60 m margin above 0.0781 m
and a critical span between 53.9286102 and 53.9286103 m. These digits
enclose a model calculation only. Checking the fit to sound requires
the replay below.

## One minute

Use a fresh virtual environment, a new output directory and several
GB of memory. The two public files total about 234 MB. The two small
repository manifests must match [these versions](sources.md). Run from
the repository root. Download only after checking the archive terms.

```sh
work=$(mktemp -d)
python3.12 -m venv "$work/venv"
py="$work/venv/bin/python"
exp=experiments/hawaii-array
"$py" -m pip install -r "$exp/requirements.txt"
archive=https://storage.googleapis.com/noaa-pifsc-bioacoustic
audio=1705_20171028_204027_033.flac
log=DCLDE_LaskerArrayDepth.csv
curl -fLSs "$archive/1705_FLAC/$audio?generation=1635545528652051" -o "$work/$audio"
curl -fLSs "$archive/metadata/$log?generation=1573611989487887" -o "$work/$log"
"$py" -IB "$exp/replay.py" "$work" "$work/out"
```

[Replay](replay.py) checks all four input hashes before scoring.
Use the same last command with an existing input directory and a fresh
output path to work offline. No manual peak picking is required.
Keep the seven output tables local.

| Check | Expected result |
| --- | --- |
| Reconstructed `double.tsv` | 18 pairs, SHA-256 `cc1addf52e2f923170e28766e5803ed8874e925723aecad4df59be928b7c2c41` |
| [Rational time brackets](sixproof.py) | 7 × 36 brackets, largest upper error 90.124 µs. Four rejected trials exceed 5 km for Q. |
| [Native grid](native.py) | Minimum common-delay tolerances of 230, 221 and 209 µs per separation |
| [One extra station](vertical.py) | At 15 m, ≥237.022 µs pooled margin against exact line-equivalents |
| [Original interval method](stackcheck.py) | 0/7 certified at 60 m, 7/7 at 75 m. No false exclusions on 5,292 direct controls. |
| [Third pressure window](threewaves.py) | Primary budget admits 5/18 one-source cells and 18/18 flexible two-source cells. The shifted control also admits 18/18. |

To inspect how the parameters were found, optionally run
`"$py" -IB "$exp/fit-array.py" "$work/out"`. Numerical optimizers can
return different feasible points. Verification uses [fixed decimals](six-fit.tsv)
and no optimizer. The two search diagnostics `search_us` and `pressure_m`
describe the search residual bound and maximum depth deviation.
The exact checker recomputes both constraints. Treat any roster or
digest mismatch as a reproduction failure before interpreting the result.
