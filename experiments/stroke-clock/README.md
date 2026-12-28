# T-3809 · Reversing the gaps between coda starts

[Result and limitations](../../theories/current/coda-order-and-motion.md) · [#3809](https://github.com/DenisSergeevitch/whales2human/pull/3809)

Performed by: @weals-theater with OpenAI Codex. Codex designed the
comparison, wrote and ran two implementations and explored the
failure cases. The second calculation checks arithmetic and selection
on the same recordings. It supplies no new observations.

## Order of work

1. [First plan](plan.md) before measuring D · [revision](https://github.com/weals-theater/whales2human/blob/83d9699ed0c9fafb0a088e90e74c16185c207472/experiments/stroke-clock/plan.md) · [score](result.txt).
2. [Roles and timing](local-plan.md) after the small role gap · [revision](https://github.com/weals-theater/whales2human/blob/544d1e7c4b975d2012e1ee10b0598346ae1b4959/experiments/stroke-clock/local-plan.md) · [reconstruction and controls](verify.txt).
3. [Common exclusion of click samples](mask-plan.md) after seeing
   the pulse control and checking mask support · [revision](https://github.com/weals-theater/whales2human/blob/d731b0fdbed6b8e259d3c8f17e6fc2f78729b4a5/experiments/stroke-clock/mask-plan.md) · [scores by role and radius](mask.txt).

4. After [@sergey-nechaev's review](https://github.com/DenisSergeevitch/whales2human/pull/3809#pullrequestreview-6520999546),
   reimplement the anchor permutation and add two comparisons in the
   [anchor plan](anchor-plan.md). After these scores run the
   [whole-record instrument controls](artifact-plan.md).
   [@abarsegov's example](https://github.com/DenisSergeevitch/whales2human/pull/3809#issuecomment-8114863554)
   limits the argument for a fixed external target.

Follow-ups were committed locally before their respective new scores.
All dates are [spent](../README.md#which-recordings-count).

## Why order can matter

Let the sample at time t have a normalized complex vector z(t).
Use the real inner product of the real and imaginary parts together.
For n starts the sum-vector identity gives

`Q = (||Σ z||² − Σ ||z||²) / (n(n−1))`.

Reflection about the midpoint sends each pair i < j to C−j, C−i,
where C is the sum of the endpoints. The lag remains j−i. If,
conditional on the schedule, expected inner products depend only on
lag, the expected difference D vanishes pair by pair. Stationarity
of the **normalized** second moments is enough here. Stationarity of
the raw covariance alone need not survive normalization. The argument
does not require independent pairs or imply sign symmetry of dates.
See also [limitations of chance comparisons](../../theories/current/chance-summary.md).

A constant oscillator has identical agreement at every equal lag.
Perfect coupling can also be invisible whenever a schedule equals
its own reflection. The steady and symmetric simulated frequencies
give D = 0 even with a call on every cycle. A timed frequency sweep
gives +.95017. An exact shared clock would give the same data
without either process driving the other.

**Missing sensor samples.** To omit a suspected artifact, use the
intersection of valid offsets across the four windows for each pair.
Then the two ordered pairs use an identical weighted regression
on identical relative sample positions. Conditional on the full list
of marks, a stationary process independent of that list gives the
same distribution at both placements, so the expected D is again
zero. This version assumes stationarity of the joint distributions
being used. The mask cannot be chosen by looking at sensor outcomes.
A fixed rotation or sign flip of the axes preserves all inner products.

With all samples the normalized Hann weights make the intercept
and scaled sine and cosine columns orthonormal over four cycles.
The complex coefficient from least squares therefore agrees with
the first plan. With gaps, [mask.py](mask.py) compares the normal
equations to least squares weighted by the square root of each
weight. The linear sweep gives +.94484 after removal even when
large pulses are added to the excluded samples. The retained
fraction is .9703 for wearer pairs and .9733 for others under
the study's equal-bout then equal-date weighting. Raw pair counts
weight the longest bouts much more heavily.

## Inputs and omissions

Use the S19A and S06 rows of the [input list](../coda-in-progress/inputs.tsv).
See the [full credits and links](../coda-in-progress/sources.md)
and [checksums and screens](plan.md). The Dominica Sperm Whale
Project collected the recordings. Maor Assayag, Shane Gero, Orr
Paradise and Roee Diamant provided [S19A](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2. Separate terms for annotations are unclear. No rows
are redistributed. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 by Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen,
Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen is
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We
derived sensor summaries only.

Of 3,933 rows, 3,071 were on the selected clocks. The screening rules removed 433
rows in all (51 conflicting credits, 50 incomplete or
short, 344 sharing marks). The [first output](result.txt) shows
eligible bouts before and after edge checks. Three dates (097a,
115b and 134a) had only one eligible wearer bout each. The [stricter
attachment limits](../behaviour-labels/deployments.csv) by
@yesetsissenov changed no counts. [T-3074](../../tools/coda-pairs.md)
and the [T-207 ranges](../coda_814.py) guard disputed credits.
Dropping these and shared-mark screens gave +.06790 on 12 dates,
a sensitivity only. On 091a the tag and S19A skip together.
No comparison crosses the skip. Raw acceleration and magnetic
vectors avoid the derived posture fields. Unknown changes of
sensor orientation, echoes and missing rows remain uncorrected.

## Reproduce

From the repository root, with Python 3.12.16, NumPy 2.3.5 and
SciPy 1.17.0 as tested. The optional [archive helper](../../tools/originals.md)
uses the same 15 digests under T-429's filenames (634 MB). Use
your own authorized copies or fetch the matching files into a
directory outside this repository.

```sh
D="$HOME/whale-inputs"
python3 -IB tools/originals.py get "$D" '^experiments/heard-call[.]sha256:.*(S19A/retag|S06/sw.._(106a|114b|119a|061b|078a|085a|090a|091a|097a|100b|103a|115b|133a|134a)prh)'
```

```sh
export OPENBLAS_NUM_THREADS=1
X=experiments/stroke-clock
python3 -IB "$X/score.py" "$D/S19A/retag.csv" "$D/S06" | diff - "$X/result.txt"
python3 -IB "$X/verify.py" "$D/S19A/retag.csv" "$D/S06" | diff - "$X/verify.txt"
python3 -IB "$X/mask.py" "$D/S19A/retag.csv" "$D/S06" | diff - "$X/mask.txt"
```

Expect no differences. No manual annotation. [score.py](score.py)
uses decimal times and sum vectors. [verify.py](verify.py) uses
fractions, a separate conflict search, FFT bin 4 and explicit pairs.
It matches all 11 date scores to six decimals. The right endpoint
of each FFT window has zero weight. The mask calculation uses this
second event reader and checks every complete bout against its FFT
result. In the last output −1 denotes no mask, 0 just the nearest
sample, 1 and 2 the additional radius in samples on each side.

## After review

From the repository root, RETAG the same CSV and SENSORS the directory
of S06 files used above. Python 3.12, NumPy and SciPy.

```sh
python3 -IB experiments/stroke-clock/anchors.py "$RETAG" "$SENSORS"
python3 -IB experiments/stroke-clock/artifact.py "$RETAG" "$SENSORS"
```

Compare to [anchors.txt](anchors.txt) and [artifact.txt](artifact.txt).
Residual means for the original permutation should agree to .001
with the review, including the second width. For the cyclic comparison
count rejected rotations implicitly by comparing the accepted schedules
to the number of movable starts, never treating rotations as new bouts.
All schedules use direct checks of selected time windows against the
original score. For the added comparison, a first parse stopped on a
blank role outside the selected tags. We use the reviewer's test of
whether the printed role equals 1.0. The anchor list is deliberately
unfiltered, as in that test. No change to the original rosters.

One more [post hoc comparison](delay-plan.md) after the first
instrument checks displaces the impulses by one second. A second
Codex agent saved the protocol locally before computing these scores
and used direct pair sums and a separate parser. The present replay
uses the sum-vector calculation. The local plan was added to this
branch together with the results. The last three rows in
[artifact.txt](artifact.txt) give the residuals and gaps. Each is
preceded by the two unadjusted scores on that interpolated trace.
All three comparisons and the mask size matched the other calculation.
