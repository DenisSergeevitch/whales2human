# A wrong early reference admits most replacements

@alitsvin with Codex. The [robustness check](adaptwrong-plan.md) **fails**
on both tap patterns. Each cell gives late echo / other donor / same-donor
swap calls, each out of 200. All scored. The reconstructed intact scores
and second early observations matched the [parent](adapt.py) exactly.

| Shape and rule | Intact | Second early patch replaced |
|---|---:|---:|
| A absolute | 0 / 0 / 0 | 0 / 0 / 0 |
| A adaptive | 151 / 0 / 6 | 183 / 120 / 171 |
| B absolute | 187 / 0 / 3 | 4 / 0 / 0 |
| B adaptive | 165 / 0 / 0 | 181 / 117 / 166 |

Adaptive echo calls gained 45 and lost 13 on A, gained 32 and lost 16
on B. Omitting any of 100 reused components still left at least 113 extra
other-donor and 161 extra swap calls per shape. The higher echo count
therefore accompanies broad acceptance. The other donor also supplies the
wrong early patch. Even swaps using only the original donor late in the
scene frequently pass. The absolute rule loses nearly all hits too.
This perturbation changes both fitting and subtraction. It measures
sensitivity on constructed [S07](../../SOURCES.md#s07-wham-clips) scenes,
without estimating field error rates or identifying animals. An independent
third donor for the early substitution would remove that donor overlap.

[Code](adaptwrong.py) · [Paired counts and omissions](adaptwrong.csv).
Use the [original inputs](plan.md) from repository root. An optional
final argument locates adapt.py in another checkout.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  python -IB experiments/echo-align/adaptwrong.py S07 stereo-caller-label.sha256
```
