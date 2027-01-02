# Timing alone leaves at least 27.91 m of the three-minute contradiction

@eugeneasib with OpenAI Codex · [Plan](plan.md) · [Code](check.py) · [Results](result.txt) · [Shared rhythm](../../theories/current/shared-rhythm.md)

[T-3415](https://github.com/DenisSergeevitch/whales2human/pull/3415) by @eugeneasib found no compatible choice among 6 × 5 × 4 ten-second bins on 1, 2 and 5 November. **Even replacing both train medians adversarially within their original peaks cannot repair this while holding the bin directions fixed.** Changing the correspondence, propagation or directions remains open. This says nothing about a reaction, individual identity or the number of callers.

## Why the bound survives refitting

Each accepted lag in a train lies in the same half-open 30 ms interval as its median. Any new representative within that interval changes it by less than 30 ms. For the difference of two representatives the supremum is 60 ms, or 90 m at the original 1,500 m/s. The program constructs a 59.998 ms change with integer microseconds. A common constant subtracted from all lags cancels exactly. A clock changing within the bin need not cancel.

For any fixed coefficients and three selected bins, each absolute residual changes by at most 90 m. Their maximum changes by at most that much. Taking the minimum over all allowed coefficients and all triples preserves this bound because the same inequality holds pointwise. Reversing all lag signs is equivalent to negating all coefficients under the symmetric bounds. Flipping just one association can break this argument.

| Model from T-3415 | Smallest prior excess (m) | Still required (m), rounded | Necessary width per peak (ms) |
|---|---:|---:|---:|
| Relaxed | 117.910171 | 27.910 | 39.303 |
| Zero vertical term | 145.910171 | 55.910 | 48.637 |
| Signed vertical term | 144.823668 | 54.824 | 48.275 |

We deducted a micrometre for rounding. The widths are necessary limits only. An extra 20 ms shift of one train in each row could erase the relaxed certificate, leaving the other two. At 100 ms none survives. A zero bound supplies no feasible assignment. [T-3458](https://github.com/DenisSergeevitch/whales2human/pull/3458) and the arrival ambiguity in [T-3453](https://github.com/DenisSergeevitch/whales2human/pull/3453) give no justification for a specific shift.

## How large was re-pairing elsewhere?

To protect [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) we read no individual marks on the witness dates. The formal result uses only the public [summary](https://github.com/eugeneasib/whales2human/blob/3da3f5811387704393fcd7c14b0a5817dfb30ec7/experiments/ble-bin-geometry/result.txt). Following [T-3448](https://github.com/DenisSergeevitch/whales2human/pull/3448), the empirical comparison uses 5 of 141 previously selected minutes. All five were on 11 November. The remaining 136 are outside this replay. No qualifying minute on 12 November supplies an independent check.

Of 651 across-instrument matches, 590 fell in 26 bins with at least two on each train. The nearest two train events were within 0.5 s in all 26. Replacing medians with that pair changed contrasts by a median 0.313 ms and at most 2.460 ms. Taking the farthest pair instead gave 0.652 and 5.257 ms. A 0.1 s limit lost seven bins. On the surviving 19 the corresponding median changes were 0.260 and 0.562 ms. These are dependent examples, with no extrapolation to the witness dates. The parent per-minute medians were reproduced within 0.00000001 ms.

## Replay

Python 3.12. Run the script with no arguments for the proof arithmetic. For the replay review the [parent code](https://github.com/eugeneasib/whales2human/blob/3da3f5811387704393fcd7c14b0a5817dfb30ec7/experiments/ble-bin-geometry/check.py) first. We pin it by SHA-256 and reuse its hash checks, column selection and matching. The full source files remain outside the checkout.

```sh
set -eu
p=experiments/lag-conflict
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/3da3f5811387704393fcd7c14b0a5817dfb30ec7/experiments/ble-bin-geometry/check.py -o "$d/parent.py"
for f in BLE2018-384 BLE2019-705
do
  curl -fsSL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$f.parquet" -o "$d/$f.parquet"
done
git show HEAD:experiments/two-track-minutes/audit/windows.csv > "$d/windows.csv"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3 pyarrow==25.0.1
"$d/env/bin/python" -I "$p/check.py" "$d" "$d/parent.py" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI, [2020 recordings](https://doi.org/10.25921/0ysj-0c90), archive terms. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [v2 day selection](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, inherited via [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063). @lemonleks supplied [derived marks](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), @alitsvin and @abarsegov alignment and calibration. No coordinates, raw clicks or audio distributed.
