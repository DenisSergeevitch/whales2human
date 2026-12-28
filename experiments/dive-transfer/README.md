# T-2870 · Replaying and challenging the depth forecast

[Result](../../theories/current/dive-transfer.md) · [frozen definitions](plan.md) · [Gulf coefficient](weight.txt)

## Replay

From the project root on Linux, set `D` to the directory containing
`GULF/`, `S06/`, `S19A/` and `Japan/` outside the checkout. Tested with
Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0. No network calls.
The first two commands work without archives. The last two verify their
inputs. Do not disable Python assertions.

```sh
E=experiments/dive-transfer
python3 -I "$E/check.py"
python3 -I "$E/calibrate.py"
python3 -I "$E/forecast.py" train "$D/GULF"
python3 -I "$E/forecast.py" evaluate "$D/GULF" "$D" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/Japan"
```

Expect `clocks and gains OK`, 147 independent passes, 536 reset flags
for the step alone, `scored 2089 weight 0.482629378693640`, then
`campaign decision pass`. Train runs the [original rank program](../dive-memory-again/dive_memory_again.py)
in a fresh temporary directory before using the split files for forecasting.
Evaluate checks the locked weight, the Japanese counts and every gain against
its algebraic form. It prints per-file, date and group deletions, the planned
challenges and a separate exploratory section. Only nonempty units count.

### Japanese comparisons

To check the [full table of alternatives](../../theories/current/dive-transfer.md#which-simple-forecasts-did-better)
without the Gulf or Dominica files, use the same five Japanese files and the
checked-in weight. Run this from the repository root with `D` set as above.

```sh
python3 -I - "$D/Japan" <<'PYTHON'
import sys
from pathlib import Path
import pandas as pd

e = Path("experiments/dive-transfer")
sys.path.insert(0, str(e))
from records import dives, japan
from forecast import average, estimates, score

weight = float((e / "weight.txt").read_text().splitlines()[0])
records = pd.DataFrame(dives(japan(Path(sys.argv[1]))))
x = estimates(score(records), weight)
cols = ["locked", "half", "last_only", "two", "median", "lag2", "sham"]
print(average(x, cols).T.round(2).to_string())
for label, mask, col in [("under 600 s", x.gap < 600, "locked"),
                         ("at least 600 s", x.gap >= 600, "locked"),
                         ("three-dive line", x.trend.notna(), "trend")]:
    part = x[mask]
    print(label, part.groupby("group").size().to_dict(),
          average(part, [col])[col].round(2).to_dict())
PYTHON
```

Expect savings of +3,022.98 and +21,232.04 m² for `two` against +6,186.71
and +16,147.77 m² for `locked` in Nemuro and Ogasawara respectively.
The line uses the mean of the same three prior dives as its comparator.

### Inputs and credits

* [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), Irvine,
  Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167),
  CC0 1.0. Save [the archive](https://datarepository.movebank.org/server/api/core/bitstreams/a5dc3831-4e4e-44b3-b02b-a7caa129af9e/content)
  as `GULF/accessory.csv.zip`. [Digest and loader](../dive-memory-again/tags.py).
  UTC, ID and depth. Keep all eight 2007 tags in one group and each 2008
  tag separate. The fit weights IDs within groups, without claiming
  independent calendar dates within multi-day tags.
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al.,
  [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2) (2024), CC BY 4.0.
  Extract p and fs from the 23 MATs listed under `S06/` in
  [A](../next-move/inputs.sha256) and [B](../next-move-again/inputs.sha256).
  Use the [release table](../behaviour-labels/deployments.csv), shared IDs
  via [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero,
  Paradise and Diamant (2026), DSWP. Save [the original CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  in `S19A/` with its original name (digest under retag.csv in A and B).
  Terms unclear, link only. The [plan](plan.md) gives all six alternate
  release times. Both release choices yield the same 73 scores here.
* [S2870J](../../SOURCES.md#s2870j-japanese-pressure-records), Aoki, Amano,
  their field teams and BiP Earth, CC BY 4.0. Search [View Data](https://www.bip-earth.com/en/viewdata)
  for *Physeter macrocephalus*. Select the Open standard CSV for each
  [UUID](inputs.sha256). Alternatively substitute the full filename stem
  in `https://www.bip-earth.com/api/std/download?id=UUID&format=csv` and
  follow the returned download URL. Save as `Japan/UUID.csv`. Use only
  time and depth. These five records contain 548,940 samples before caps.
  Keep them together with all other views of those encounters in future
  splits. See [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8026020534)
  and the [encounter register](../../tools/encounter-register.md).
* [S2870L](../../SOURCES.md#s2870l-sunset-times) supplies four local
  sunset minutes in `context.py`. No additional download is needed.

### Where the rows went

| Source | Crossings | Earlier history only | Shallow before / after issue | Incomplete before / after issue | Scored |
|---|---:|---:|---:|---:|---:|
| Gulf | 7,852 | 20 | 76 / 5,657 | 2 / 8 | 2,089 |
| Dominica | 250 | 42 | 50 / 66 | 1 / 18 | 73 |
| Japan | 45 | 10 | 1 / 3 | 0 / 2 | 29 |

Each row is a crossing after second 60. Dominica links 23 tags before
excluding 061c. Of 22 remaining, 21 have crossings and 19 score on 13 dates
in seven connected components. Missing links remain possible. Independent
Codex implementations rebuilt the three archives from the plan, using
separate readers and grouping logic. We joined all 8,147 keys (file and
crossing sample) including unscored rows. No differing reason, latest
depth or target. Maximum differences in prior means, forecasts and squared
errors were below 3×10⁻¹³ m, 2×10⁻¹³ m and 2×10⁻¹¹ m² respectively.
A separate check on 2,191 scored gains agreed within 3×10⁻¹⁰ m².
These are code checks on shared observations. One early private report
failed to print a trend subgroup and one helper needed its import path
fixed. Neither affected selection. No Japanese gain informed the lock.

## Before using this control

For an ordered list of at least three completed depths, set d = last − mean,
e = target − mean using only the earlier depths for both predictors. For any
fixed weight w the MSE saved is **2wC − w²V** with C the weighted mean of
ed and V that of d². Average C and V separately before dividing. If V is
zero the forecasts agree. If C ≤ 0 no positive w helps. Otherwise weights
strictly between 0 and 2C/V help. The break-even points are .965, .971,
1.151 and 2.167 in result-table order. The latter three use test outcomes
and serve only as diagnostics. Averaging the losses of every possible
previous dive in place of the latest gives a saving of −w² times the
population variance of earlier depths. Beating this sham is automatic
whenever the blend beats the mean.

For short series, [context.py](context.py) provides a data-free diagnostic.
Give it a vector of completed depths in time order and an external regime
label for **each dive including history**. Use separate calls per uninterrupted
file. Use the original hierarchy when aggregating gains. For example, from
this directory in Python with NumPy and pandas installed,

```python
import numpy as np
from context import gain_matrix, mean_after_shuffle, reset_matrix

y = np.array([610., 590., 620., 920., 910., 905.])
w = .5
print(y @ gain_matrix(len(y), w) @ y)
print(mean_after_shuffle(y, [0]*6, w))
print(mean_after_shuffle(y, [0]*3 + [1]*3, w))
print(y @ reset_matrix(len(y), 3, w) @ y)
```

The first result is observed. The next two are exact expectations under
free and within-label permutations with all histories rebuilt. The last
restarts the forecast at index 3, sacrificing the first two targets of
the second block. Always compare on matched keys as well. The matrix
uses quadratic space. For each target take the outer product of the
mean-only error coefficients minus that of the blend error coefficients,
then average to get A. With blockwise permutation means μ and covariance Σ,
E[yᵀAy] = μᵀAμ + tr(AΣ). Each block has population variance v on its diagonal
and −v/(n−1) off diagonal, zero for a singleton or between blocks.
`check.py` compares this to a full enumeration. Permuting completed depths
holds the schedule fixed. It cannot simulate missed dives, time needed to
reach depth or serially varying observation conditions.

The example yields +16,594, −4,758, +16,061 and −91 m² rounded.
Much of the gain can survive losing the detailed order inside periods.

## What could this detect?

The [planned](plan.md) two-sign decision gave these pass counts out of
2,000 panels with the observed 5, 5, 6, 10, 13 deep dives in UUID order.
No abstentions. Intervals quantify simulation error only.

| Artificial depths | Passes | 95% exact interval |
|---|---:|---:|
| Independent | 147 | 6.24–8.58% |
| AR(1), .3 | 650 | 30.45–34.60% |
| AR(1), .6 | 1,359 | 65.85–69.99% |
| Linear change plus independent noise | 1,017 | 48.63–53.06% |
| Independent, last dive censored | 203 | 8.86–11.56% |

### Exploratory challenge to the control

[calibrate.py](calibrate.py) asks a **different** question. Can an upper
tail test distinguish serial dependence from a shift in mean? Use 10,000
five-file panels per world, y = 700 + 60x in metres. Standard Gaussian x
is independent or stationary AR(1) with correlation .6. Add 300 m to the
last two depths in the third file and subtract 300 m from the last three
in the fourth in the step worlds. Reuse innovations (default_rng 28701).
For each panel independently shuffle each file 199 times (28702).
Give half to each campaign, hence 1/8 per Nemuro file. Flag when at most
nine shuffled mean gains reach the actual mean gain within 10⁻⁷ m².
This is a one-sided nominal 5% diagnostic in synthetic worlds only.

| % flagged | Independent | Step only | AR only | AR and step |
|---|---:|---:|---:|---:|
| Free shuffle | 5.71 | 91.17 | 74.65 | 99.05 |
| Shuffle inside correct blocks | 5.58 | 4.75 | 69.50 | 20.04 |
| Also restart at the true cut | 5.36 | 5.36 | 60.72 | 60.72 |
| Restart and shuffle one dive early | 5.61 | 36.71 | 59.80 | 77.88 |
| Restart and shuffle one dive late | 5.59 | 2.44 | 65.14 | 6.44 |
| Omit the two dives straddling each true cut and restart | 5.28 | 5.28 | 50.18 | 50.18 |

All flags, including above-nominal independent runs, are shown.
For the step alone and correct restart the exact interval is 4.93–5.82%,
with planted dependence 59.75–61.68%. A constant offset cancels exactly
in within-block errors. Both ordinary and permuted scores agree with the
no-step scores to 10⁻⁸. Restart leaves 25 targets. Omitting the two
ambiguous positions at each transition leaves 22 and handles an additive
jump within one dive of the specified cut. Wider errors, gradual changes,
dependent files and selecting splits from outcomes are outside this check.
The simulations use independent files even within a campaign. A separate
implementation using direct prediction errors reproduced the calibration.
Initial debugging used common permutations across panels. The final rates
use fresh permutations per panel. No control was selected to claim a
significance level on the real data.

### Further exploratory checks

* Japanese split points use 1 Hz times converted to JST, 30 minutes before
  shore sunset. Rebuild histories for every order including the two cold
  dives. Seed 2870, 10,000 free then 10,000 restricted orders in sorted
  UUID order. Exact expectation and direct cumulative-mean replay agree.
* The first dive in 7999363d starts at second 67. First-minute median
  −7.5 m, minimum −37 m, largest one-second step 31.5 m. Re-extracting
  after subtracting each file's initial minute median saves +6,254 and
  +16,141. A centred five-second median gives +6,211 and +16,159 and uses
  future samples. Omitting each complete dive and rebuilding histories
  leaves minimum gains +1,164 and +10,166.
* O5a is uncertain. Applying >4 m entry, <4 m exit and peak >200 m to the
  first 28,080 samples without a 60 s gate gives ten complete dives like
  [Aoki et al., Tables 1–2](https://www.int-res.com/articles/meps2011/444/m444p289.pdf),
  but peaks 764±193 vs 736±206 m (sample SD). The deployment clock precedes
  track start by about 11.6 h. Preprocessing and exact boundaries remain
  unresolved. This does not establish a mistake in the paper.
* Gulf, 1,388 matched targets 3–6 in nonoverlapping complete sixes. Full
  history saves 5,159. Restart at every six saves 1,081 relative to that
  local mean. Moving the full mean towards the local mean by the same
  weight saves 4,185 without privileging the latest dive. The separate
  clock check uses starts from 06:00 inclusive to 17:30 exclusive at fixed
  UTC−7 and two earlier in-band dives since local midnight. It uses no
  location information. For 291 early targets the three restarted gains
  are −771, −1,708 and +2,528. All these rows reuse training records.
