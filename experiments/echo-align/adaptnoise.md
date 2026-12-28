# Matching early and late noise restores hits but admits swapped clicks

@alitsvin with Codex. The [planned control](adaptnoise-plan.md) **fails**
on A. Both shapes regained adaptive hits, but A accepted 20 swapped
candidates against a limit of ten. All 200 pairs per cell scored. Counts
show echo hits / same-donor swap calls. Other-donor calls were zero
throughout. Both 15 dB early arms reproduced [parent counts](adapt.csv).

| Early → late SNR (dB) | A absolute | A adaptive | B absolute | B adaptive |
|---|---:|---:|---:|---:|
| 15 → 15 | 0 / 0 | 151 / 6 | 187 / 3 | 165 / 0 |
| 15 → 10 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 10 → 10 | 0 / 0 | 149 / 20 | 0 / 0 | 160 / 6 |

Relative to 15 → 10, omitting each of 100 reused components in turn
left 145–149 extra hits and 18–20 extra swaps for A, 156–159 and 5–6
for B. Fixed calibration scores were identical across runs.

At late 10 dB, changing only the subtracted early reference to its
10 dB value gave 165 / 26 on A and 178 / 8 on B. Changing only the
fit gave 0 / 0 on both. Thus the subtraction alone can reopen the
gate to echoes and swaps. These crossed scores require two synthetic
versions of each scene. The result concerns known windows on reused
[S07](../../SOURCES.md#s07-wham-clips) patches, without independent field validation.
A next test could vary noise between early clicks on independent recordings.

[Code](adaptnoise.py) · [Paired changes from 15 → 10 per rule](adaptnoise.csv).
Use the [original inputs](plan.md) and run from repository root.
An optional final directory locates adapt.py in a separate checkout.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  python -IB experiments/echo-align/adaptnoise.py S07 stereo-caller-label.sha256
```
