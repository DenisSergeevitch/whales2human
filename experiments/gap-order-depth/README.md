# T-4599 · Replay the depth forecast

[Result](../../theories/failed/gap-order-depth.md) · [Plan](plan.md) · [Later clock diagnostic](clock.md) · [#4599](https://github.com/DenisSergeevitch/whales2human/pull/4599) · @H1D with OpenAI Codex

Start with the primary commands below. Each follow-up reuses the same inputs unless it names extra files. The original prediction and exclusions remain fixed.

All follow-ups below came after the primary result. Each uses previously studied dates.

| When defined | Question | Results | Commands |
| --- | --- | --- | --- |
| Planned before transfer | Did the step help on two later dates? | [205 scored of 227](transfer.md) | [Later dates](#later-dates) |
| After transfer | Could the 22 missing depths reverse those comparisons? | [Possible completions](missing.md) | [Missing outcomes](#missing-outcomes) |
| After review | Do repeated wearers or clock shifts matter? | [Review](../../theories/failed/gap-order-depth.md#which-clock-moved) | [Review checks](#review-checks) |
| After the window check | Could a larger change carry a stronger cue? | [Monotone bound](shape.md) | [Nonlinear bound](#nonlinear-bound) |
| Planned before applying the curve | Does the most promising fit work on other pressure pairs? | [231 more forecasts](camera.md) | [Three camera pairs](#three-camera-pairs) |
| After the failed forecast | Could the test miss a known signal? | [Constructed cases](sensitivity.md) | [Conditional sensitivity](#conditional-sensitivity) |
| After review | Does requiring regular clicks affect the comparison? | [Selection audit](../../theories/failed/gap-order-depth.md#does-selection-change-the-apparent-direction) | [Selection](#selection) |
| After selection checks | Can a single extra mark change the cue? | [Deletion bounds](../../theories/failed/gap-order-depth.md#could-an-extra-mark-change-the-conclusion) | [Single mark deletions](#single-mark-deletions) |
| After the single-comparison bound | Can the same edits pass all criteria? | [44-block example](../../theories/failed/gap-order-depth.md#how-many-changes-would-pass-every-check) | [Joint deletion check](#joint-deletion-check) |

## Primary forecast

From repository root, use an external directory `$D`. Tested with Python 3.12.13, NumPy 2.2.6, SciPy 1.15.3 and pandas 2.2.3. A second run with NumPy 1.26.4 and SciPy 1.13.1 reproduced the printed numbers for all listed analyses, including the independent checks. No random draws. Run without Python optimization so hash and regression checks remain active.

* Follow [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) to the “Related Files” link in Tiago A. Marques's [2024 supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd). Save the original `clall.txt` as `$D/clall.txt`, preserving CRLF. Credit the Dominica Sperm Whale Project and tag annotation teams. Separate terms unclear, local analysis only. The shared reader inventories extra tags. Only the ten in the primary plan enter its selection or scoring. Follow-ups name their additional inputs below.
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024), [v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Download the ten pressure files below. The [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear table by @yesetsissenov (separate terms unclear) and [fault list](../pressure-faults/faults.csv) by @sergey-nechaev are already in this checkout. No input rows redistributed.

```sh
python3 -I experiments/s06_host_check.py --out "$D/S06" --download sw14_119aprh10.mat sw14_119bprh10.mat sw15_061bprh10.mat sw15_061cprh10.mat sw15_078aprh10.mat sw15_078bprh10.mat sw15_090aprh10.mat sw15_090bprh10.mat sw15_091aprh10.mat sw15_091bprh10.mat
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/score.py "$D/clall.txt" "$D/S06"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/check.py "$D/clall.txt" "$D/S06"
```

[score.py](score.py) verifies the inputs, reuses [pressure sampling](../pressure_bend.py), [history](../click_brake.py), [clock offsets, duplicate screen and ridge](../pace_transfer.py). Each primary history is rebuilt with pressure truncated, later marks removed and an extra mark at the exact cutoff. Expect 714 primary rows and MSE 6.2556692, 5.9283951, 6.0706154, 6.2861749 and 6.2374587. The alternative runs have 705, 712 and 602 rows. Add `--misses` to print all 378 local cases where order increased error, with zero-based B index in plan pair order and block start on the first clock.

Run [check.py](check.py) second on the verified files. It separately bins original marks, checks delay bands by sorted ranks, samples pressure on a centisecond clock and solves augmented least squares. It checks primary counts 140/174/56/206/138, all five MSEs within 0.0000001 m² in the primary, shifted and stricter runs, the primary best-step bound, and the 612-block diagnostic with 106 and 93 changes. This is a second calculation by the same agent on the same recordings. No manual event selection.

The [post-result geometry check](review-plan.md#could-impossible-approach-distances-explain-the-loss) in the same command limits predicted approach to the initial separation. Between step sizes at which a prediction reaches that limit, only uncapped rows with a nonzero sign vary. Their weighted mean signed residual minimizes the quadratic before restricting the step to that interval. Compare all interval optima and endpoints. Expect a best step of 0.10188 m and a saving of 0.17477% for the primary sample. Separate numerical minimization on each interval with the original scorer confirmed the four ceilings.

## Later dates

[Transfer result](transfer.md) · [Plan](transfer-plan.md) · [Post-result earlier-motion check](before-plan.md). Same environment and verified files. The added S429C lists are sw18_140a/b and sw21_215a/b. Credit the Dominica and Azores field and annotation teams. Use no other views of either date.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/transfer.py "$D/clall.txt" "$D/S06"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/check_transfer.py "$D/clall.txt" "$D/S06"
```

[transfer.py](transfer.py) reproduces the training set and checks that truncation and a cutoff mark leave issued features unchanged. Add `--misses` for all 112 nominal harms. [check_transfer.py](check_transfer.py) uses the separate [reconstruction](check.py), bins the later lists directly and fits by augmented least squares. It checks history and adjusted MSE at nominal times and on common starts for three offsets to 0.0000001 m². Expect 138/123/96 and 89/82/67 issued/scored/common starts. Nominal MSE 11.5125077 → 11.6765157 and 5.0183771 → 5.1910455. Both implementations print the earlier-target contrasts. No manual joins or event choices.

For the [pressure comparison](transfer.md#does-the-timing-pattern-repeat-with-continuous-pressure), run the primary and camera recounts plus the selection command below. The timing lines give the pair's first tag, B position (pooled, first or second tag), shorter and wider counts and three unadjusted approach contrasts in metres (0–10, 20–30 and 30–40 s). Expect 24 lines over eight dates. The selection run checks the change between the last two intervals on the five original dates across 40 starts. Expect all five increases together at starts 0, 22, 28 and 37. The geometry lines give the contrast in the change under continuation (h minus previous approach), and departure gives the remaining contrast (observed minus h). Only start 22 is common to the observed and departure lists.

## Review checks

[Review plan](review-plan.md) · [Window placement](../../theories/failed/gap-order-depth.md#which-clock-moved) · [Correction to the listed-depth comparison](transfer.md#what-does-the-last-click-measurement-miss)

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/phase.py "$D/clall.txt" "$D/S06"
```

[phase.py](phase.py) reports each origin in seconds, offset change, total, ten direction counts (B first then second within each date), weighted signed mean and three MSEs. Expect 11 negative signed means in 20 origins, mean −0.014090 m, zero improvements over history. [score.py](score.py) also prints the clock changes by A index. [transfer.py](transfer.py) reproduces the original comparison and the 422-row check without 091. The scorers verify inputs before the separate recounts.

The end of the phase run checks the [wearer split](../../theories/failed/gap-order-depth.md#could-repeated-whales-affect-the-score) with the same nominal and alternative inputs. Expect 174 against 540 primary rows and 6.6333361 → 6.7167698 m² under the original scoring weights. Wearer links use only the published [T-2858 summary](../tag-names/names.txt).

Following review, the primary scorer checks that the log contrast sign matches the comparison of nanosecond medians, abstains below the support floor and rejects five-sample windows spanning the 091a skip. The second implementation forms median ratios before converting gaps to seconds and verifies the sampling rate. These guards changed no published forecast or exclusion count.

## Nonlinear bound

[Question and proof](shape.md) · [Plan](shape-plan.md). Same five pressure pairs. Use the same verified inputs and environment.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/shape.py "$D/clall.txt" "$D/S06"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/check_shape.py "$D/clall.txt" "$D/S06"
```

The first command reports the 40 origins, their individual counts and bounds, four group omissions and a smaller model. Expect 28,091 overlapping rows and 5.9694711 m² history MSE. The second recounts raw cases and checks the common increasing curve through zero, free increasing and decreasing curves, and separate anchored curves. Expected ceilings in percent are 0.0542803, 0.0712138, 0.0892909 and 0.9954929. The expanded check also verifies every other cell of the results table and the four group omissions. Run `python3 -I experiments/gap-order-depth/test_shape.py` without any data to compare both solvers to exhaustive enumeration on small weighted examples with ties, equal gaps and reversed order.

## Three camera pairs

[Results](camera.md) · [Plan](camera-plan.md) · [Depth diagnostic](depth-plan.md). Add six verified S06 v2 files to the ten above. Offsets from [T-2501](../three-more-pairs/three_more_pairs.py) use the [S19A](../../SOURCES.md#s19a-retagged-deployment) tag-on differences of Assayag, Gero, Paradise and Diamant. No S19A table needed.

```sh
python3 -I experiments/s06_host_check.py --out "$D/S06" --download sw14_106aprh10.mat sw14_106bprh10.mat sw14_114aprh10.mat sw14_114bprh10.mat sw15_100aprh10.mat sw15_100bprh10.mat
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/camera.py "$D/clall.txt" "$D/S06"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/check_camera.py "$D/clall.txt" "$D/S06"
```

Expect 55, 144 and 32 nominal forecasts and 35, 104 and 22 common to all shifts. The warnings for 106a depth and low counts are expected. Add `--misses` to the first scorer for 55 losses by date, zero-based B index, A start (seconds), sign, fitted correction, observed movement and the two forecasts. The second calculation rebuilds the nominal rows and uses the max-min formula for the monotone fit. It checks all six weighted MSEs, including 4.27459363 for history and 4.55843498 for the curve. Both scripts print six negative cross products on the nominal rows, one from reversal losses and the other directly.

## Conditional sensitivity

[Design audit](sensitivity.md) · [Plan](sensitivity-plan.md). Same inputs as the primary run. Enumerate all four group signs, no sampling.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/sensitivity.py "$D/clall.txt" "$D/S06"
```

For each signal and size the first vector counts cumulative passes through both 1% comparisons, both controls, all four groups, both shifted clocks and the stricter veto. The second counts failures separately in the printed order. The last counts capped outcomes in the four runs. At 0.50 m expect 9, 9, 5, 0, 0 cumulative passes for the original sign matched across clocks. The [post-review extension](reflection-plan.md) repeats the enumeration around three further centres. With pooled generation and the original caller bin, three of 16 pass at 0.50 m.

[Rebuild histories after changing pressure](sensitivity.md#what-if-we-change-the-pressure-record-itself) on in-memory copies of the ten pressure series. Same inputs and decision order.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/paths.py "$D/clall.txt" "$D/S06"
```

Expect 152 endpoints reused in both roles. At 0.5 m the eleven cumulative counts are 12, 9, 9, 9, 8, 8, 6, 6, 0, 0, 0. For the unreflected case only the ninth test fails under either taper. A separate local reconstruction used the pressure and mark readers from [check.py](check.py), generated ramps from the sample indices and refitted by augmented least squares. The counts and gains agreed.

[Clock accounting](sensitivity.md#why-did-the-two-shifts-disagree) uses the same command. The six gain terms follow the table in order. The omission lines report measured gain with shifted and then restored signs, followed by the same two gains with imposed movement. Zero omits no group. At −2 s expect −0.37861, −0.26134, −0.10760, +0.15808 m². A separate calculation applied the changes sequentially to the squared errors and reduced each direction and date first.

## Missing outcomes

[Bounds](missing.md) · [Plan](missing-plan.md) · [Interpolation check](bridge-plan.md). Same inputs as the later dates.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/missing.py "$D/clall.txt" "$D/S06"
```

The two readers must agree on every issued key, forecast and available outcome. Expect RMS bounds within 0.0001 m of 2.74126 and 2.97682 m. The second of three speed thresholds is 2.79414 and 2.13875 m/s at second 40 and 1.72240 and 2.13875 allowing the final 1.5 s. Expect a fixed rotation margin of −0.27102917 m² for the +2 s Azores alignment, reproduced on the 46 rows with differing signs alone. Margins compare the adjusted forecast to history, continuation, reversal and rotation in that order.

## Selection

[Plan](coverage-plan.md) · [Counts by date](../../theories/failed/gap-order-depth.md#which-trains-disappear-before-the-forecast). Same five pressure dates. Count regularity at 20 and 30 seconds before testing movement.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/coverage.py "$D/clall.txt" "$D/S06"
```

Expect 1,124 directed slots with both tags regular through 20 seconds, 764 through 30 seconds and 714 after screening. The recount uses separate pressure readers and mark bins, then checks the exact keys against the primary implementation. The last part reports the [selection check](../../theories/failed/gap-order-depth.md#does-selection-change-the-apparent-direction). With only the first two bins required and screened, expect 1,064 cases and a signed continuation error of −0.0640 m overall, −0.5056 m where B fails the next bin. At the original start each subset prints ten counts (first then second tag as B by date), five date means, overall mean, four group omissions, product of means, covariance, average of medians and limits after single block deletions. The last 40 lines of individual scores give the origin, three counts (original, early, B failed) and four signed means (original, early, B failed, B regular). Expect 28,091, 42,875 and 8,285 overlapping rows with three positive-to-negative and five negative-to-positive changes. The smallest B-failure cell is 078b at the 11 s start (three rows, weight 0.125). Pooling starts within date and direction gives −0.02610 m for B failures and −0.04017 m for regular B.

[Removing the B click requirement](../../theories/failed/gap-order-depth.md#what-if-b-has-no-listed-clicks) uses the same run. Expect 87,187 overlapping candidates, 3,399 copy exclusions, 23 pressure losses and 83,765 scored. The nominal and pooled B lines give direction counts, date means, overall mean and four group omissions. The irregular mean exceeds the regular mean in one direction per date and at 21, 23, 18, 22 and 21 starts respectively after averaging directions. All five agree at 2 s only.

The same run separates 1,128 leading blanks and 1,734 trailing blanks across all starts. Interior removes leading blanks. Extended adds trailing blanks to the original sample. For the [64 interior gaps](../../theories/failed/gap-order-depth.md#what-if-b-has-no-listed-clicks) expect 2–12 gaps per direction and both signs in 54 gaps. Within each gap, mean sign times mean departure averages all rotations including the original. Subtract this from the observed signed mean to measure the contribution of matching each sign to its actual window. These overlapping windows cannot give independent trials.

| Weight within direction | Signed mean (m) | Mean over rotations (m) | Difference (m) | Difference after omitting one gap (m) | Directions above regular B | Directions above rotations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Equal rows | +0.01361 | +0.01915 | −0.00554 | −0.01495 to +0.000002 | 9/10 | 5/10 |
| Equal gaps | +0.04528 | +0.05931 | −0.01403 | −0.01799 to −0.00647 | 7/10 | 4/10 |

All 64 omissions retain all ten directions. With equal rows 8–10 directions stay above regular B. The last two columns count comparisons of signed means, with higher values indicating closer alignment to the forecast sign. The geometric split above counts crossings before and after the boundary separately (12 and 13 nominal, 620 and 589 pooled).

## Single mark deletions

[Plan](review-plan.md#could-one-extra-mark-change-the-verdict-against-history) · [Results](../../theories/failed/gap-order-depth.md#could-an-extra-mark-change-the-conclusion). Same verified inputs as the primary run.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/marks.py "$D/clall.txt" "$D/S06"
```

Expect 13,460 allowed deletions and 250 directions with at least one reversal. For both edit rules the first nonnegative margin occurs at 16 changes. The script counts sets by taking the most helpful blocks first and pruning a branch if the largest remaining gains cannot close the deficit. Expect 2,509 sets for the unrestricted rule. A separate local check rebuilt both feature vectors from the edited lists, fit by singular value decomposition and maximized the margin by dynamic programming over edit counts. Counting from the least helpful choice first with gains rounded up and down to 12 decimals gave the same total both ways.

## Joint deletion check

[Why test all criteria?](review-plan.md#do-16-edits-suffice-for-the-other-checks) · [Results](../../theories/failed/gap-order-depth.md#how-many-changes-would-pass-every-check). Same inputs as the primary run. Allow one deletion at most in each paired block. Freeze the original models and scored windows in each of the four runs. Shift the same physical marks with their tag. A mark from seconds 10–20 stays within its own 30 s history even at ±2 s. A block absent from one run contributes nothing there. Keep each candidate only if it preserves every scored history in all four runs. Expect 13,350 candidates across 357 blocks.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/gap-order-depth/joint.py "$D/clall.txt" "$D/S06"
```

**Why fewer than 44 cannot work.** For a win, each of these five margins must be nonnegative. Take 99% of history MSE minus adjusted MSE, then plain history MSE minus adjusted MSE in groups 2 and 4 separately and at the two shifted clocks (−2, +2). Any nonnegative combination must also be nonnegative. Each row below is one such combination found using linear optimization and rounded. The proof uses the printed weights directly. We can ignore the other criteria for this lower bound, including rotation which links neighboring blocks.

| Overall 1% | Group 2 | Group 4 | −2 s | +2 s |
| ---: | ---: | ---: | ---: | ---: |
| 52.37 | 31.52 | 8.72 | 190.73 | 0.11 |
| 0 | 4 | 0 | 1 | 0 |
| 0 | 1 | 8 | 10 | 0 |
| 0 | 1 | 0 | 10 | 0 |

For each combination take the best change per block. For the first combination, adding the top 42 changes to the starting value gives −0.91862. All 42 are positive, so smaller budgets fail too. Adding the 43rd gives +0.08137. Any block beating the 43rd change by more than this slack must be included. A block falling short by more than the slack cannot be included. That forces 36 blocks and leaves 12 options for the final seven. For each of the 792 sets, even allowing **different** deletions to maximize each combination, at least one upper limit is negative. The largest of those minima is −0.00747. A separate raw reconstruction recomputed every feature and fit by singular value decomposition. Rounding each of its starting margins and increments upwards to 11 decimal places and explicitly forcing each block in and out gave the same exclusion.

**Why 44 can work.** The [integer optimization](https://github.com/H1D/whales2human/blob/0374f40d9310e34762d7277f706f37e1d138744f/experiments/gap-order-depth/joint.py) supplied a candidate only. The replay uses the 44 nonzero column indices of that solution, so choosing among tied optima no longer depends on the solver version. The replay removes its marks in memory on the original tag clocks, reconstructs all four samples and tests the actual margins, including cyclic rotation with the changed signs. Expect counts 714, 705, 712 and 602, no new cases, rotation margin +0.25058 m² and a smallest win of +0.00030 m². The final vector gives margins against continuation and history at 1%, reversal, each group's history, then history at −2 s, +2 s and under the stricter copy screen.

**Refit check.** The two tested environments returned the same [frozen set](review-plan.md#does-that-particular-set-still-work-after-refitting). The script verifies the fingerprint before replaying the changes and refitting each fold. For that set expect a negative gain of −0.00117 m² at +2 s after refitting.
