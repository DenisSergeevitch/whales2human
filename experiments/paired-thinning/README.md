# Reproduce a history-selection effect

[T-4136](../../theories/current/paired-thinning.md) ·
[#4136](https://github.com/DenisSergeevitch/whales2human/pull/4136) ·
Performed by: @weals-theater with OpenAI Codex

**One distinction matters.** We measure every interval on the original
click lists. A comparison is allowed or rejected using the two pasts.
Changing only that choice can make a cue from an unrelated list useful.
The [proof](proof.md) gives the worst case. The finite examples below
measure the effect on deliberately unrelated recordings.

## What was fixed when

1. The [initial question](plan.md) was withdrawn before calculations
   after finding [#2458](../../theories/failed/paired-deletions.md) and
   [#2568](../../theories/failed/forecast-mask.md).
2. The [replacement](screen-plan.md) fixed the bound, the eligibility
   test, an independent assignment design and a weighting control.
   One implementation check initially stopped because times in the
   table can have more than six decimal places. Both implementations
   now represent the printed values exactly in 10⁻¹³ s units. This
   precision is for boundary comparisons only.
3. After the finite gains were known, the [extension](scale-plan.md)
   specified comparisons on different blocks, including cases where
   neither role had contributed to the fitted means.

## Commands

Obtain `clall.txt` as documented in
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) by
Tiago A. Marques and the original tag teams, including the Dominica
Sperm Whale Project. The analysis uses the local supplement under the
terms in that record. No separate redistribution licence assumed. Keep
the data outside the repository. Set CLALL to its absolute path.
The published [T-2446 file](../search-irregularity-coupling/score.py)
by @kviz781 provides the pair table. Only its literals are read. In a
sparse checkout add `--pairs PATH` to each command using CLALL. Both
file digests are in the [plan](screen-plan.md).

Run from the repository root. Tested with Python 3.12.14 and NumPy
2.3.5. The proof and second implementation need only Python.

```sh
python3 -IB experiments/paired-thinning/proof.py
python3 -IB experiments/paired-thinning/screen.py "$CLALL"
python3 -IB experiments/paired-thinning/scale.py "$CLALL"
python3 -IB experiments/paired-thinning/check.py "$CLALL"
```

[proof.txt](proof.txt) checks 500 rational conditional null laws, equality
for 100 retention rates and a weighting counterexample. No data needed.
[screen.txt](screen.txt) reports the full product, panel comparisons and
omissions. [scale.txt](scale.txt) reports transfer. [check.txt](check.txt)
comes from a separate implementation by the same agent. It rebuilds
inputs, ranks, possible pairings and eligibility by a moving pointer,
then compares direct sums of squared errors with [screen.txt](screen.txt).
To check a different report use `--result PATH`. The two programs agree
on all 42 panel counts, gains to printed precision, support losses and
four transfer scores with the full summary.

## Finite populations

One pair per group of consecutive deployment dates leaves seven groups.
Take an A pool from each left list and a B pool from each right list on
a **different** group. The records contain 685,831 distinct marks and
no time ties within a list. Every A pool has at least 241 eligible
blocks and every B pool at least 117. Use 64 evenly spaced eligible
blocks per list. In each of 42 panels independently draw one of the
64 A and one of the 64 B blocks. Enumerate all 4,096 possibilities.
Any gain before the paired test is zero by construction.

Use only 30 seconds of each past to decide eligibility. To measure
rhythm spread take the difference between the .75 and .25 quantiles
of log gaps between 0.25 and 2.50 s. The cue X says whether A's spread
exceeds its own pool median. H says whether B's past spread, typical
log gap, depth and vertical speed exceed their separate medians.
Y is the spread on B between 30.15 and 60 s divided by ln(10).
The availability of Y is decided separately for B before assignment.

For eligibility flag each click within 0.15 s of a mark on the other
list, using the original histories for both masks. Both screened lists
must still have eight marks and six originally consecutive valid gaps
with both endpoints kept. Each such gap is still valid when joining
across exclusions is allowed, so the latter condition follows.
No flagged mark is deleted from X, H or Y.

Use the optimal means within each known population. Within a selected
cell h, write n₀ and n₁ for counts by cue and m₀ and m₁ for corresponding
means of Y. Sum n₀n₁(m₀−m₁)²/(n₀+n₁) over h with both levels and divide
by the total number selected. This gives G. Use total weights in place
of counts for weighted means. Report panels separately before taking
their unweighted mean.

| Comparison | All 42 panels | 30 excluding sonar group |
|---|---:|---:|
| Kept / total | 129,929 / 172,032 | 96,193 / 122,880 |
| Mean gain with H | 1.416 × 10⁻⁶ | 1.238 × 10⁻⁶ |
| Mean gain with constant H | 2.748 × 10⁻⁷ | 2.460 × 10⁻⁷ |
| Mean gain after weighting by H and X | 1.520 × 10⁻⁶ | 1.294 × 10⁻⁶ |
| Mean gain after weighting by B block and X on supported blocks | 0 | 0 |

All 42 panels have both cue levels and gains above 10⁻¹⁰. The plan
required 30. Retention ranges from 60.5% to 86.5%. The largest
fraction of the general upper bound attained by a panel is 0.00791%.
The example attaining the bound is deliberately extreme.
The weighting control drops one of 2,688 B block appearances because
one cue level never passed there. The maximum weight was 32.
The unweighted gain on this same restricted set was 1.416 × 10⁻⁶.
See the [identity](proof.md#a-design-that-recovers-the-original-comparison).

## Do the means carry to other blocks?

On the known populations, the two errors with H are .001300847 and
.001299432. That is a 0.1088% reduction, ranging across panels from
0.00565% to 0.3400%. In the extension the same four summaries are
available. Estimate each mean on one half of the blocks and apply to
the other, then swap. Keep pool medians fixed. If a cue and H cell
is missing, fall back to H. If H is absent, use the training mean.
The two-role splits include only combinations where both members
fall in the same half. Pool predicted errors within each panel, give
panels equal weight, then compute the relative gain.

| Split | Held cases | Missing H / missing H,X | Relative gain | Panels helped |
|---|---:|---:|---:|---:|
| B by time | 129,929 | 31,342 / 31,342 | −0.180% | 9 |
| B by parity | 129,929 | 10,757 / 10,757 | −0.052% | 11 |
| Both by time | 65,048 | 15,736 / 15,736 | −0.215% | 15 |
| Both by parity | 64,922 | 5,377 / 5,388 | −0.236% | 17 |

With constant H the four gains are also negative. These checks show
how little the exact finite association guarantees for a fitted
comparison. Shared blocks, a reused set of dates and the design itself
preclude treating these combinations as independent field tests.
