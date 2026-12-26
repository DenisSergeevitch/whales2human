# Historical offsets recover 5560 but have no independent test for 5130

[Plan 4cd1c71c3](id-pcmpast-plan.md) · [Support](id-pcmpast-support.csv) · [Offsets](id-pcmpast-offsets.csv) · [Decisions](id-pcmpast-decisions.csv) · [Results](id-pcmpast-summary.csv) · [Recount](id-pcmpast-check.txt)

**Strictly earlier offsets pass the planned descriptive screen but
depend on the February 1 gallery.** Of 36 ordered date pairs, 21
have enough earlier verifier training. Only 15 of those have at
least one intervening date independent of training, reference A and
query B, covering 236/351 slots. For each A clip subtract its average
logit against intervening clips. No other B query enters ranking,
offsets or acceptance. The .80 raw forward rule determines which
slots both methods answer, so absence errors cannot change by design.

| Independent intervening pool | Slots issued | Raw hits / wrong | Adjusted hits / wrong | No candidate, issued / total |
|---|---:|---:|---:|---:|
| Forced |236|23 / 213|54 / 182|166 / 166|
| Fixed accepted slots |85|5 / 80|31 / 54|42 / 166|
| Forced without February 1 references |132|19 / 113|18 / 114|107 / 107|
| Accepted without February 1 references |5|3 / 2|2 / 3|0 / 107|

Dropping each query date from totals preserved 9–32 extra forced
hits and 4–26 extra accepted hits. But on February 1 references
alone forced hits rose from 4 to 36. Across all galleries, label
5560 accounted for 15 → 48 forced hits. The other labels together
fell from 8 to 6. February 1 to 3 alone gained 22 hits, using
February 2 as the offset day. Slots reuse the same queries.

## Can the pool exclude matching names?

Anonymous calibration cannot guarantee unrelated examples.
Retrospectively removing all pool components touching the reference
label leaves support for all 15 intervening pairs, giving 56 forced
and 33 accepted hits. That diagnostic needs known labels and does
not establish independent emitters.

**No independent offset is available on February 1 to 2.** Both
January dates are essential to train the cross-day model. There is
no intervening day, so the four 5130 queries have no independent
estimate. Reusing the 87 January training clips reduces their hits
from 4 to 3. Excluding matching names retrospectively gives 2.
All seven absent 5561 queries still receive wrong links in both
diagnostics. Six of seven go to 5130, down from seven.

## Training reuse

For a separate 15 date pairs (also 236 slots, different histories),
estimate the offset using the latest date C before A. Compare
the same C vectors with C included or excluded from model training.
Counting 114 distinct reference clips once, inclusion shifts the mean
offset by −0.255 logits, median absolute change 0.556, maximum 3.813.

| C in fit | Raw forced hits | Adjusted | Adjusted after oracle removal | Raw → adjusted accepted hits / issued |
|---|---:|---:|---:|---:|
| Yes |52|54|53|4 → 5 / 8|
| No |51|55|30|5 → 6 / 11|

Changing training also changes scaling, coefficients and accepted
slots. These contrasts do not isolate bias from reuse. The oracle
result is especially sensitive to pool composition. A new reference
day with a separate calibration day and confirmed sources would be
needed to test transfer.

[Requiring a new maximum](id-pcmreject.md) against the frozen gallery withdrew all 85 answers, including the 31 correct links.

## Replay

S07 boat clips joined to S01 catalogue labels, credit Paradise et al.,
DSWP and Sharma et al. [Sources](../SOURCES.md). Python 3.11.6 with
NumPy 2.4.6 and scikit-learn 1.7.2. Use #2221 [inputs at 72e6cb5dc](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoffmask.md) and pcmhub
5bd1356b4 with #2141 edges, #2215 witnesses and #2218 shortlists
in inputs. The script checks whole-date components, reproduces the
full-history raw choices and tests independent pool disjointness.
The recount checks repeated offsets and removes duplicate galleries
from the shift calculation.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmpast.py ../inputs ../research-id-runoff/experiments experiments/id-pcmhub-decisions.csv
python3 -IB experiments/id_pcmpast_check.py | cmp - experiments/id-pcmpast-check.txt
git diff --exit-code -- 'experiments/id-pcmpast-*.csv'
```
