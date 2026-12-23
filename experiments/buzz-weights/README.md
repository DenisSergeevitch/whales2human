# T-1226 · Replay the timing weights

[Report](../../theories/failed/buzz-weights.md) · [plan](plan.md)
· [decisions](decisions.md) · [PR #1226](https://github.com/DenisSergeevitch/whales2human/pull/1226).

## Inputs and commands

Run in a POSIX shell from the repository root with Python 3.11.
Set `D` to an external directory holding the two files named below.
For a fresh download, run the [T-1180 setup through both curl commands](../buzz-order/README.md#reproduce)
and keep that shell's `D`. Skip the venv line if already created.
No manual alignment, R execution or saved model is needed. Tested
with Python 3.11.9.

```sh
python3.11 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==1.26.4 pandas==2.2.3 scipy==1.16.2 rdata==1.0.0 xarray==2024.11.0
"$P" -I experiments/buzz-order/score.py "$D" --rows "$D/order.csv"
"$P" -I experiments/buzz-order/check.py "$D" "$D/order.csv"
"$P" -I experiments/buzz-weights/score.py "$D" --rows "$D/weights.csv" --bounds "$D/bounds.json"
"$P" -I experiments/buzz-weights/check.py "$D" "$D/order.csv" "$D/weights.csv" "$D/bounds.json"
"$P" -I experiments/buzz-weights/challenge.py "$D" "$D/weights.csv"
"$P" -I -c 'import pandas as pd, sys; d=pd.read_csv(sys.argv[1], dtype={"flags":str}); d[(d.offset==0)&(d.gain<0)].to_csv(sys.argv[2],index=False)' "$D/weights.csv" "$D/misses.csv"
```

Expected results are 2,874 parent rows at zero shift, 2,871 common
targets, `RETIRE fixed rule`, .000854915 nominal saving, 507 nominal
misses and 8,613 checked rows. The check prints ten bounds. The
last control prints a rounded upper bound of .000885907. Solvers
can select slightly different mixtures. Keep all generated files
outside the repository. The CSV gives tag suffixes and original R
row names (`a,ar,b,br`), five flags newest first, count `k`, latest
flag `x`, B outcome `y`, preceding flag `pre` before A's last minute,
`clear` for two prior B zeros, gap `lag` in seconds, probabilities
and losses. A miss is any increase in log loss over count.

## Audit and comparison

Reuse the [T-1180 split, full dates and sequential exclusions](../buzz-order/README.md#split-and-coverage).
The [pinned reader](../buzz-direction/score.py) checks SHA-256 before
decoding each original table with rdata.

- [S148M](../../SOURCES.md#s148m-norwegian-minute-records) · Isojunno,
  2005 and 3S field teams, St Andrews 2020, CC BY 4.0.
  `Manuscript_mtab_etab.Rd`, 966fe648…60bb. Fit on 3,708 rows,
  weighting each of 2,440 B minutes once, including simultaneous
  partners of one B on 199. Use the within-deployment clocks.
- [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) · Wensveen
  et al. and 3S-2019-OPS, 2025. `Supplementary_data.Rdata`,
  aba021b7…d7b8. Article CC BY 4.0, no separate data license identified.
  No source rows redistributed. Evaluate the four paired deployments
  in the [plan](plan.md) once as reused groups. Prior analyses include
  [#547](https://github.com/DenisSergeevitch/whales2human/pull/547),
  [#613](https://github.com/DenisSergeevitch/whales2human/pull/613)
  and [#1180](https://github.com/DenisSergeevitch/whales2human/pull/1180).

Both directions and all nights stay together. No claim of different
animals across dates. The parent run prints one UTC range and baseline
count per tag. We exclude all unlisted tags, including same-animal
[double deployments](../../theories/failed/two-tags.md). The field
deployments and teams' wearer labels are independent of our forecast.
We rely on study masks and recorded depth for coverage. Attachment
over each minute cannot be checked here. [The study](https://doi.org/10.1016/j.marpolbul.2025.117742)
used listening and spectrograms to mark buzzes. We cannot reassess
direct paths, competing peaks, echoes, clipping, masking, detector
delay, clock drift or travel time from minute flags. No individual
arrival or response order established.

Of 8,774 B boundaries at nominal alignment, exclude 1,773 for B
history or depth, 2,037 shallow, 2,077 for A history and 13 outside
the target mask (6 latest A ones, 7 zeros). No missing B flags
thereafter. The target mask is retrospective and never enters the
forecast. Intersect the three A offsets by B row. This drops 3
nominal targets on 241 (one latest A one, two zeros), 8 rows at
−15 and 1 at +15 seconds. The intersection does not depend on
the value of the target flag. The scorer calls the parent flip
test in all eight directions. Changing later flags including the
target leaves the features, five-flag count and outer two flags
at each end unchanged. These fix the middle flag too.

Use the [parent training fits and probabilities](../buzz-order/README.md#calculation)
unchanged. H uses B's first depth at the boundary, one- and five-minute
changes, strokes and earlier starts. C adds A's motion, older starts,
depth separation and lag. M averages the parent update to H over
all 120 orders, recomputing the expected latest flag from both
histories. This is a specified count comparator. Movement need
not be equally probable under different orders. The [new score](score.py)
adds the planned timing term to logit(M), leaving the intercept and
count unchanged. For a start the loss is −log(p), otherwise −log(1−p).
Savings are count loss minus adjusted loss. Every pair gets one vote.

The first tag's shift relative to the second is `shift`. A's shift
relative to B is `offset` and takes the opposite sign when A is the
second tag. Re-select the latest complete A minute ending ≥30 s before
the decision on the shifted clock and recalculate lag and M. Moving
A by −15/+15 s changes the selected row 1,189/1,211 times, the
five-bit history 588/630 times and the sign of a nonzero adjustment
to its opposite 53/68 times. Timing is on the source grid rounded
to tenths of a second. This precision does not date individual clicks.

## Why a different weight cannot close the gap

Let x be the five flags, w their weights, y the B start and
p = logistic(logit(M) + x·w). Within one clock setting the gradient
of mean saving is the same weighted mean of x(y−p). The second
derivative along any direction v averages −p(1−p)(x·v)². Hence each
saving and any probability mixture of savings are concave. The
worst saving is at most the mixture, which is at most its tangent.

For a trial w let the mixture value be F and subtract the mean
component from its gradient to get g. Every allowed weight vector
is a vector in [0, log(3)]⁵ with its mean subtracted. Thus the
largest tangent value is

```text
F − g·w + log(3) × sum of positive components of g.
```

With nonincreasing weights use the largest prefix sum including
the empty prefix instead. A decreasing box vector is a mixture
of full-height prefixes, with remaining mass on zero.

[score.py](score.py) searches for w with SLSQP and a mixture with
linear programming over the box vertices. It recomputes lower
(worst saving at that feasible w) and upper bounds from the returned
witnesses. [check.py](check.py) uses the alternate source reader,
parent probabilities checked by explicit permutation, direct odds
and the formula above. No optimization needed for verification.
Both bounds agree to within 2 × 10⁻⁹ for each entry below (rounded
to six decimals). Three pairs give 27 settings after an omission.

| Omitted | Recent first | Any order |
| --- | ---: | ---: |
| None | .000860 | .000885 |
| 241 | .000959 | .001251 |
| 245 | .001227 | .001227 |
| 255 | .000614 | .000701 |
| 259 | .001005 | .001005 |

A simpler check in [challenge.py](challenge.py) uses only two
settings in pair order 241, 245, 255, 259. Give (−15,+15,+15,−15)
weight .987 and (−15,+15,+15,+15) weight .013. At
w = (.16743,.01600,.08629,−.05585,−.21387), F = .0008850633 and
g × 10⁷ ≈ (3.154,−2.892,−2.875,4.936,−2.323). Even this looser
upper bound is below .000886. These are mathematical weights for
a bound, without a claim about the likelihood of clock errors.

## Check after a gap

[Post hoc decision](decisions.md) · [Results](../../theories/failed/buzz-weights.md#was-b-already-active).
With B's last two flags zero, compare the actual increment with every
rotation among the same B, uninterrupted baseline stretch at ≥20 m
and A count. A stretch can include unscored moments. Each row receives
each increment once across rotations, so a matrix of all row-by-increment
losses gives their exact average. Include zero differences for fixed
cells. Drop each whole B stretch in turn and recompute its pair mean.
Moving increments can disrupt overlapping histories and their link
to motion. This is a timing control, with no randomization p-value.
