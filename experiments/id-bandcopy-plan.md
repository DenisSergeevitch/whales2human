# Do copies of one donor change the dominant stereo decision?

Exploratory T-2538 audit by @alitsvin with Codex. The known
[two-donor grid](https://github.com/alitsvin/whales2human/blob/7d4964786648d37429a5428e6c65afe9fa775fc4/experiments/id-bandnull-mix.md)
tests mixtures on 1360/1381. [Path veto](stereo-path-veto/plan.md)
plants distant copies to test linkage across a train, [coincident
stereo](coincident-stereo/plan.md) tests reconstruction at 48 kHz,
and [echo or pair](echo-or-pair/plan.md) tests a frequency score.
Here hold each single donor fixed and test the original M1 decision
on its sum with its own nearby copy. No new separation algorithm.
This is constructed input sensitivity after both cuts end, without
a known physical echo, emitter, recipient, behavior or prediction.

Use the frozen 7d4964786 grid and reconstruct all original solo and
mixture decisions first. Retain all 45 W/O folds, holding one click
from each template out (four W and eight O delays left, medians
>4 µs apart). For each fold test W plus W and O plus O separately.
In each case add a positive copy of the same raw and 2–45 kHz filtered
stereo snippet to itself. Gain −12, −6, 0, +6 or +12 dB by amplitude
10^(dB/20), offset −120, −60, 0, 60 or 120 samples at 120 kHz relative
to the unshifted peak. Negative offsets are ordering controls. Zero
is a gain check. In primary copies delay both channels equally.
In separate sensitivity arms shift the right copy by another −1 or
+1 sample using the same gain. Extend the donor slice by one sample
per end from the original full-crop filter for indexing, verify the
extended cuts are disjoint. Never wrap or substitute other donors.

Retain the original root-sum-square floor for comparability even
though copied noise is correlated. Apply a common downscale when
the raw maximum exceeds .99. For each nominal center find the
largest sum of absolute filtered channels within ±240 samples,
first on ties. Require identical peaks. Use original T-914 M1 on
the 120 samples starting 60 samples before that peak. Reject edge
of ±40 µs search, NCC below .70, raw clipping at .999, or either
peak within ±3 samples failing to exceed ten times its floor.
Issue W or O only within 2 µs inclusive of one template and more
than 4 µs from the other. Compare to the original solo under the
same templates. Any lost issue or switch defeats invariance. A
refusal alone cannot discriminate two donors if copies also fail.

Show all and both-solos-correct panels, changes including new issues,
reason for refusal, donor reuse and each single donor omission, by
side, shift and gain. Compare to two-donor refusals on those cells.
Report actual donor and template multiplicity. Distinguish the
same-delay and perturbed cases. No natural prevalence estimate.
