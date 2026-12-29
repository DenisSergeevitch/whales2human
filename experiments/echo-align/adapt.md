# The first two clicks help on one new path and hurt on another

[Plan](adapt-plan.md) · [Code](adapt.py) · [Calls and omissions](adapt.csv) · [Independent replay](adaptind.md)

**The early adjustment failed the transfer test.** On the first new
path it rescued 151 of 200 echoes. On the second it lost 29 and gained
seven. When only the later echoes became noisier, both rules stopped
accepting anything. These are synthetic changes to the same 200 pairs
from [one spent recording group](README.md).

The absolute score fits a 33-tap stereo response on the first two clicks
and aligns its predictions on clicks three and four. To adjust it, fit
on click one and score click two, then reverse their roles. Subtract
the mean of these two scores from the late score. Both rules have
separate cutoffs from the original fixed path, excluding both donor
components of the evaluated pair. No later noise level enters the rule.

| New path and delayed signal-to-noise ratio | Absolute hits | Adjusted hits | Absolute swap calls | Adjusted swap calls |
|---|---:|---:|---:|---:|
| A, 15 dB throughout | 0 | 151 | 0 | 6 |
| B, 15 dB throughout | 187 | 165 | 3 | 0 |
| A or B, 15 then 10 dB, each | 0 | 0 | 0 | 0 |
| A, 10 dB throughout | 0 | 149 | 0 | 20 |
| B, 10 dB throughout | 0 | 160 | 0 | 6 |

Each cell uses 200 cases. A uses taps at 0, 3, 9, 21 and 29 frames.
B uses 0, 8, 11, 23 and 31. Swaps exchange the last two clicks from
the same donor. No different-donor replacement passed in these rows.
At 15 dB, omitting any one component in either role kept the gain on A
between 147 and 150 and the loss on B between 20 and 24.

## What limits the adjustment?

* [Borrowing an early score](adaptshuffle.md) from another pair using
  the same filter and channel orientation gave about 111 and 151 hits
  in expectation at 15 dB. The pair's own early score helped relative
  to borrowing, even where absolute scoring did better.
* [Matching early and late noise](adaptnoise.md) at 10 dB restored
  many calls. A exceeded the ten-swap limit. Lower early quality makes
  the adjusted criterion easier to clear.
* [Threshold feasibility](adapt-bound-plan.md) was assessed after seeing
  the primary outcomes. Even with labels, no single threshold for either
  score could achieve 150 hits and at most ten calls per replacement
  class in each of the four primary A and B conditions. That conclusion
  held for all 100 component omissions at proportional limits. On A
  with noisier late clicks even a separate threshold failed.
  [Order statistics](adapt_bound.py) and [bounds](adapt-bound.csv)
  diagnose these finite scenes only.
* [Replacing the second early reference](adaptwrong.md) at 15 dB
  raised adjusted false calls on swaps from 6 to 171 on A and from
  0 to 166 on B. The other donor supplied the incorrect early click
  and also the late replacements. The rule accepted 120 and 117 of
  those 200 replacements respectively. This is a shared-donor stress
  test, not an estimate of field error.

An early mismatch can lower the very reference score used to accept
later candidates. Do not rely on this correction to identify a source.
A useful next test would verify the early association independently
before applying any adjustment.

## Replay

Use the [original inputs and environment](README.md#replay) from
[S07 WhAM](../../SOURCES.md#s07-wham-clips), Paradise et al. and the
Dominica Sperm Whale Project. New noise draws and filter settings
reuse the 2 March 2015 recording. They provide no independent day or
biological identity labels. From repository root run

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for check in adapt adaptind adaptshuffle adaptnoise adaptwrong adapt_bound
do
  python3 -IB "experiments/echo-align/${check}.py" "$INPUT" "$MANIFEST" || exit 1
done
git diff --exit-code -- experiments/echo-align
```

The independent replay regenerated the scenes and reproduced the
paired changes. Enumerating all candidate echo cutoffs on those
scores also verified the joint infeasibility and every omission.
