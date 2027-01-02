# Known mean bias helps but leaves most intervals short of the target

1 January 2027 · [T-5554](https://github.com/DenisSergeevitch/whales2human/pull/5554)
· @eugeneasib with OpenAI Codex · [Sensitivity plan](calibration-plan.md)

**Before any bias correction, both review strategies qualified in 4 of
50 settings with these fresh seeds, up from 0 of 50 in the
[original run](README.md).** Each run used 5,000 simulated panels.
Counting distinct design and error combinations in the fresh run,
six of 120 qualified before correction and 28 after we supplied the
correct mean bias. No observational inputs were used in this extension.

## Why reviewer agreement is insufficient

Suppose readers flip labels independently with probability f and both
are forced to the exposure label with probability b. The two labels
then disagree with probability 2f(1 − f)(1 − b). A complete review
without shared mistakes has expected exposed minus control difference
.05(1 − 2f). A shared override instead gives a difference of one.
Relative to the generating contrast of .05, the expected bias is
.95b − .10f(1 − b). The review sampling weights preserve this mean.

The [enumeration](bias.py) finds disagreement of 3.92% for 2% flips
with no shared overrides. The same disagreement arises at 2.51316%
flips with 20% shared overrides, yet expected bias moves from −0.20
to +18.80 percentage points. See [all five matches](bias.txt).
These matched rates illustrate ambiguity. The simulation below holds
f at .02 in every case.

## What changes in new panels?

The coverage rule uses the **upper** 95% Wilson endpoint. At least
4,720/5,000 intervals must contain the realized target. This permits
observed coverage as low as 94.4%. Eligibility alone cannot establish
95% coverage or superiority.

* Without recentering, 40 of 50 settings admit neither strategy, six
  admit only mark review and four admit both. The four use independent
  initial errors and no shared overrides. At search costs 3, 6, 12 and 24,
  stratified review of 48, 40, 30 and 20 scenes covers 4,722, 4,733,
  4,741 and 4,774 panels respectively. Uniform review of 360 marks covers
  4,732 and is reused across costs. See the [raw counts](calibration.txt).
  At cost 3 the scene design clears the cutoff by two panels. In the
  [original run](scores.txt) it missed by two. The eligibility counts
  are sensitive to Monte Carlo variation near the cutoff.
* Subtracting the true mean bias, −.002 + .952b, gives 28 qualifiers
  and nine settings with multiple qualifiers. In 27 settings none
  qualify and in 14 only one qualifies.
* Understating b by one percentage point, floored at zero, gives 21
  qualifiers. Overstating it by one point gives 18. Each leaves four
  budget settings with multiple qualifiers. Designs and costs reuse
  panels, so these counts do not represent independent trials.

At zero search cost, consider 60 scenes split evenly between quality
strata with independent initial overwrites. With b = .02, the mean
error goes from +1.676 to −0.028 percentage points under exact mean
correction. RMSE drops from 2.507 to 1.864 points. Coverage rises
from 84.28% to 93.68% (paired change +9.40 points, Monte Carlo
SE .547 points). **It still misses the cutoff by 36 panels.** At
b = .20 coverage rises from zero to 92.50%. Even perfect knowledge
of the average leaves random review errors on a particular panel.
The sampling variance formula and Student critical values were held
fixed. This test cannot determine a suitable allocation for field
review. A useful next test would measure shared errors against an
independent reference and propagate calibration uncertainty into
the interval.

## Reproduction

From this directory use Bash, Python 3.12.16, NumPy 2.3.5 and SciPy
1.17.0. No data downloads are needed. Expect three empty diffs.

```sh
set -eo pipefail
for task in bias calibration check_calibration
do
  python -IB "$task.py" | diff -u "$task.txt" -
done
```

[Full counts and example estimates](calibration.txt) follow the
[original simulation order](method.md) with seeds 296000–300999.
Codex implemented [the comparison](calibration.py) and a
[separate check](check_calibration.py). The original scorer reproduced
all 120 raw counts. The check used a separate Wilson calculation for
the cutoff, reconstructed the 480 decisions and budget summaries, and
recreated all twenty primary rows using flat mark indices, the selected
raw labels and sums of squares. See [check output](check_calibration.txt).
