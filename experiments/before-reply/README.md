# Checking a possible reply from one bottom recorder

[T-4400](../../theories/current/before-reply.md) · [#4400](https://github.com/DenisSergeevitch/whales2human/pull/4400) · [Plan](plan.md) · [Selection and measurement](rules.md) · [Proof](proof.md) · [Nonempty geometry test](witness-plan.md)

The question is about one proposed cue and one emission. If B could respond, sound must have time to reach B and get back to the recorder. Earlier pairs of direct and surface arrivals can constrain B's distance even when the present echo has two plausible matches. The caller's range is unknown. No animal is identified.

## Start without audio or third-party packages

Run from the repository root with Python 3.12. Leave assertions enabled. The quick check writes nothing.

```sh
D=experiments/before-reply
python3 -ISB "$D/test_guard.py"
python3 -ISB "$D/arrival.py" "$D/example.txt"
python3 -ISB "$D/arrival.py" "$D/direct-example.txt"
python3 -ISB "$D/check.py"
```

Expect nine tests. The two examples use the same click in `test 146`. At most 273 ms were available. The eight earlier pairs give a weakest floor of **1,031 ms** assuming at least one valid pair. The current echo gives **1,642 ms** under a separate attribution. The check recalculates 1,272 earlier-pair bounds for 78 windows and a separate 38 current-echo checks. It finds 13, then 12 after the path audit, ten with stable order and seven with a separate catalogue A as well. There are nine after removing 26 June 2020. Seven of the 12 have a separate A, and the current and earlier echo checks overlap in three of the 12.

[check.py](check.py) repeats the motion bound by fixed-point iteration and the angular calculation with ordinary trigonometry, checking the direction of rounding and all individual main decisions. It enumerates 21,324 short lists and error budgets including tied values. The compact inputs include the outcomes of waveform checks. The quick run cannot verify those measurements by itself.

### Use on another example

Both input files contain JSON with integer fields. Times are in ms. Angles are in hundredths of a degree. Take the largest absolute measured elevation of each ray, round up, and take the smallest separation of the horizontal bearings on the shorter arc, rounded down. Correct instrument tilt first.

| Field | Meaning |
|---|---|
| `depth_min_m` | Defensible lower depth of X in metres |
| `delay_ceiling_ms` | Largest observed B-minus-A arrival gap, rounded up before the timing allowance |
| `A100`, `B100`, `Z100` | A and B elevations as absolute upper bounds, then minimum azimuth separation |
| `E100` | Absolute elevation of B's current return, for the current-echo model only |
| `speed_m_s`, `min_valid` | In the earlier-pairs model, upper source speed between emissions and minimum number of the listed pairs guaranteed correct |
| `anchors` | Earlier pairs, each with upper elevations `direct100` and `image100`, and `gap_ms` from the earlier direct to the tested B. Round that gap up and add 1 ms for sampling. Both earlier marks must precede A by at least 1 s. |

Use either `E100` or the three earlier-pair fields. Include every candidate that passed the fixed quality rule, even when it yields zero usable bound. Set `min_valid` to zero if none can be defended. The program adds 5° per direction, 52 ms timing allowance and separate 20 m allowances for the ear and for movement between B emissions. The stated maximum displacement and speed are inputs to a conditional argument. `--stress` uses 8° and 100 ms with the user-supplied speed and depth. `--late` removes the central vertical constraint in the earlier-pairs model. A reliable B azimuth and a correctly timed early direct are still needed. The program does not check those assumptions.

`excluded_under_assumptions` means that the tested B emission could not be a response to that specific A pulse if the premises hold. `undetermined` covers a possible order, a tie, unusable geometry and insufficient association evidence. It never certifies an actual reply. When no bound is usable the calculator displays zero for the positive-gap check.

## Rebuild the observations

Use an isolated environment and external directories. Tested on Python 3.12.14 with libsndfile 1.2.2. The network step uses `curl` without credentials. It obtains 74 verified inputs, about 1.47 GB, including 56 four-channel FLAC files. The full working investigation used additional files for separate two-station checks and later clicks. The present test only needs files supporting its first-click and earlier-pair comparisons.

```sh
D=experiments/before-reply
WORK=$(mktemp -d)
python3.12 -m venv "$WORK/venv"
PY="$WORK/venv/bin/python"
"$PY" -m pip install --only-binary=:all: numpy==2.3.5 scipy==1.16.3 soundfile==0.13.1 duckdb==2.0.1
"$PY" -ISB "$D/inputs.py" "$WORK/data" --fetch
"$PY" -ISB "$D/inputs.py" "$WORK/data"
"$PY" -IB "$D/test_field.py"
"$PY" -IB "$D/rebuild.py" "$WORK/data" "$WORK/run" --forecast
"$PY" -ISB "$D/check.py" --compare "$WORK/run"
```

Use a fresh output directory on each run. `--fetch` skips files already present and verifies them. With a previously verified input folder start at `inputs.py` without `--fetch`. The two releases of #4066 and the exclusion keys are external inputs. A changed digest stops the run. The optional `--forecast` adds the older failed prediction. Without it, only the propagation results are compared.

Expect four synthetic field tests. Rebuild starts from the detection tables, reconstructs the directions and controls, then remeasures the selected raw peaks. It does not rerun the original detector on entire deployments or ask the models to label pictures again. `--compare` checks byte equality of three compact tables and, if computed, the [forecast](forecast.csv) counts and numerical gains to 10⁻⁸. Exact floating-point ties may be platform dependent. Report differences instead of changing expected outputs. Keep all files in `$WORK` local.

For the optional forecast an independent base-R fit uses the same feature matrix. Expected on R 4.6.2 are 80,811 rows, 323,244 probabilities, maximum difference below 10⁻⁸, gain by date +0.0001857099 and pooled gain −0.0003200121.

```sh
Rscript --vanilla "$D/refit.R" "$WORK/run"
```

The prefix test checks 321 cutoffs, 882 decisions and 180 rapid flags. It rebuilds features after truncating the exported marks, then inserts a mark exactly at the cutoff and changes the future. The detector's within-second background and upstream file selection are offline. This does not test a live instrument. Whole-day labels enter only the two retrospective sensitivity refits.

### Blinded waveform review

After reconstruction this local optional step randomizes 102 distinct references from all 152 windows with enough earlier pairs, including later failures. It verifies lossless extraction of every channel, strips original FLAC metadata and leaves `organizer/key.csv` separate from `reviewer/`. No audio or key is part of the PR. Allow about 673 MiB for the local WAV files.

```sh
"$PY" -IB "$D/blind.py" "$WORK/data" "$WORK/run" "$WORK/local-review"
```

Reviewers should work independently before reading the article or opening the key. For each 36 s clip inspect the reference at second 31, classify it as direct, possible copy, unclear or absent, and identify any other direction already active before it. Enter the first plausible direct peak in (31,35.25] s and the direct and image times of earlier pairs in [1,30] s. Use one row per pair, mark uncertainty and missing times explicitly, keep ties and competing paths. Channel 3 is the corner, 2, 4 and 1 the local x, y and z arms. Times are relative to the file. The geometry columns are for tilt correction. Lock both sets of observations before matching. Different references can overlap. The set is selected and no independent human ratings have been obtained.

### Lean

Use the `bin` directory of Lean 4.33.1 (commit `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`), including `leanchecker`. No Mathlib or project build is needed.

```sh
python3 -ISB "$D/lean/check.py" "$LEAN_BIN" --fresh
```

Expect four signatures per module and both negative control suites. [SweepGuard](lean/SweepGuard.lean) handles the caller-range elimination and [TransferGuard](lean/TransferGuard.lean) the transfer, ordering and wrong-pair budget. Each is built with its separate expected-type file in an isolated directory. The checker compares the full transcript and the exact set of names and axiom reports, replays both modules and rejects an extra assumption and damaged transcripts. The dependencies are `propext`, `Classical.choice` and `Quot.sound`. No theorem certifies an observed animal, timing tolerance or echo.

## Results and reconstruction notes

* [dates.csv](dates.csv) lists all 29 UTC dates and devices. `enough` counts preselected pairs before the waveform test. `empty`, `past`, `sparse`, `target` and `scored` partition the 427 windows. `flagged` means a first B already flagged as an echo. `same_` counts are for a separate current-echo test. `high_` refers to both later audio votes plus evenness ≥0.95.
* [boxes.csv](boxes.csv) contains the union of scorable windows, 82 rows. `phase,index` is the original zero-based directed window within its period. `file` is a local group number. `triplets` lists `direct100/image100/gap_ms` for each accepted earlier pair. `min_ms` and `ceiling` are outward endpoints before adding timing errors. `main`, `majority`, `central` and the challenges are **signed ms left after subtracting the upper gap from the calculated floor**. Positive excludes. Blanks are unmeasured. `wins` counts individual exclusions. `padded` uses the larger pre-cue guard. `passed` combines that minimum with the independent re-picks and alias screens. `ordered` additionally needs `min_ms>52`. `listed_order` further needs a separate A detection in the table. The acoustic screens use [the stated thresholds](rules.md#challenges-and-comparison).
* [positions.csv](positions.csv) gives a separate witness per depth and the waiting time in an alternative assignment. `fits868` and `fits900` count earlier pairs compatible **one at a time**. `mean_alt` is the original A mean, `worst_angle` the largest departure from the constructed A. `range` and `depth` are metres, `cost` and `spare` are ms for a particular possible geometry. They are not the uniform floors in `boxes.csv`.
* [forecast.csv](forecast.csv) is the separate negative comparison. The equal-day improvement is positive on 5/21 exposed dates. Omitting any one week gives −0.000939 to +0.000584. The 95% interval is descriptive, from resampling the observed weeks with the model fixed. There is no confidence interval for a deterministic impossibility conditional on assumed errors.

The original [plan](plan.md) was written after inspecting the recordings. We first looked only after +1.25 s and found that a click at +1.808 s on 4 July was already the fourth B mark. A simple geometric screen was sensitive to the assumed speed profile. We retained the failed prediction and moved the audit to the first recorded pulse. The current-echo method found ten conditional exclusions. The earlier-pair method, waveform challenges and combined stresses were developed on these same recordings. The [additional position test](witness-plan.md) preserves the failed mean-elevation case. The precision of a matched peak does not resolve when behavior began.

## Joint path check

Post-review extension. @abarsegov with Codex defined the [test](https://github.com/abarsegov/whales2human/blob/ee4baa2752e57b35dc6320c9bce416b8a584bac8/experiments/joint-echoes-plan.md), [replayed the original study and reported joint fits](https://github.com/abarsegov/whales2human/blob/842d84852f4d52e1dd193e1a145eff2d34bba7e4/experiments/joint-echoes.md) on the same recordings. Our [second implementation](joint.py) reuses the T-4400 measurement functions. It needs only the pinned T-4400 inputs and environment above. No code or outputs from the other fork are runtime inputs.

```sh
"$PY" -IB "$D/test_joint.py"
"$PY" -IB "$D/joint.py" "$WORK/data"
```

Expect four synthetic tests and a printed table. Compare the first 15 columns with the [reference rows](https://github.com/abarsegov/whales2human/blob/842d84852f4d52e1dd193e1a145eff2d34bba7e4/experiments/brg-counts.csv) and the summaries with the [dated controls](https://github.com/abarsegov/whales2human/blob/842d84852f4d52e1dd193e1a145eff2d34bba7e4/experiments/brg-outcome.txt). Leave assertions on. The replay checks the directions, time bounds, ordered triplets and individual position counts for all 218 earlier pairs in 12 windows, nine files and six dates. A uses the original 500 m convention including the declared alternative for 10 April.

* **One path per window and receiver depth.** Assume a flat surface and a uniform sound speed of 1,500 m/s. Hold B at one radius (5 to 10,000 m by 5 m) and one azimuth. Bisect height above the recorder to match each delay. Require both rays to be within 5° of all three respective readings, contracting the caps by 10⁻⁸ degrees for rounding. Hold the last chosen position through the later B pulse and check its three directions too. Join successive heights at positive emission intervals with the stated speed limit. There is no extra movement allowance and no bound on acceleration.
* **Allowing omissions.** A longest path ignoring the shared azimuth gives an upper bound on every prefix. Search backwards from eligible final pairs, intersecting angular intervals and dropping prefixes that cannot improve the current length. Check each of the 48 resulting paths again with closed-form heights, scalar dot products and corrected emission times. A strict majority at each depth may use different pairs.
* **Order control.** Keep the first and last pairs fixed. At the original direct times, permute each interior delay together with its six direction readings. Use NumPy `default_rng(440028)` once, 199 draws per window in (phase, integer index) order, reusing them across speeds and depths. Check all geometrically admissible radii.

| Speed limit | Full windows at both depths | Dates | Majority | Pairs retained at 868 / 900 m | Draws at least as high as observed |
|---|---:|---:|---:|---:|---:|
| 20 m/s | 6/12 | 4 | 12/12 | 198 / 198 | 88/199 |
| 5 m/s | 2/12 | 2 | 12/12 | 179 / 178 | 21/199 |

**Additional count after seeing the review.** For the six complete fits at 20 m/s only, count all labelled interior orders that fit at both depths. Include the observed order in the denominator. At 5 m/s only the first two rows admit the observed order. A large count can coexist with failure of that particular order.

| Window | All orders | Pass at 20 m/s | Pass at 5 m/s |
|---|---:|---:|---:|
| test 6 | 362,880 | 362,880 | 8,902 |
| test 146 | 720 | 720 | 280 |
| test 157 | 39,916,800 | 27,336,960 | 77,312 |
| test 163 | 5,040 | 5,040 | 432 |
| test 176 | 6,227,020,800 | 6,227,020,800 | 1,079,707,584 |
| train 60 | 6,227,020,800 | 4,782,889,440 | 137,869 |

For a complete set the angular intersection is unchanged by these permutations. At speed `V`, the required direct arrival gap for a transition is `|Δheight|/V + Δslant/1500`, with the slant change taken in travel order. For each depth the code verifies on the grid that the smallest **geometrically feasible** radius minimizes this gap for every ordered pair. Thus one radius per depth suffices for all transitions of any complete order. Use the larger requirement across depths. Count continuations by the last package and the set still unused, with the next gap determined by the set size. For `test 146` and `test 163` the code also checks every permutation directly over the full feasible grid.

These counts are exact for the computed grid and fixed endpoints. They measure how strongly this construction constrains order in already selected trains. They give no probability of shared identity. No window is added to or removed from the original audit or forecast.

## Related work

| Earlier work | Difference here |
|---|---|
| [W03](../../discoveries/paired-starts.md) and [#57](https://github.com/DenisSergeevitch/whales2human/pull/57) by @Darknesslog | Direct-path waiting for click two and the extra path needed to restore it. Here even positive arrival intervals are tested with a transferred range constraint. |
| [#608](../../theories/current/arrival-rebound.md) by @SergeyRolich and [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242) by @weals-theater | Strongest conceptual overlap. Multiple synchronized receivers already excluded replies despite common arrival order. The present input is one fixed array, earlier reflections and a speed bound. |
| [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) by @lemonleks, building on @abarsegov | Supplies detections and corrected verticals. We select sectors from past clicks and check arrival directions in the pressure record. |
| [#3512](../../discoveries/two-landers.md) by @abarsegov | Checks the range scale on simultaneous landers. Our two Blake installations are used separately outside their overlap. Scale agreement does not assign any individual echo. |
| [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066) by @lemonleks | Supplies where to look. Its initial readers shared the same pictures. The updated representative rule replaces three directed matches. Scorable earlier windows change from 78 to 79, current-echo windows from 38 to 39. The same 12 remain. The [stricter audio and regularity screen](https://github.com/lemonleks/whales2human/blob/44b7b30d7ac3db26bac46beec5f5adcc5cdc6f91/tools/whale-buzzes.md) gives one retained example among 17 scorable windows, from 90 original or 88 revised opportunities. |
| [#4103](https://github.com/DenisSergeevitch/whales2human/pull/4103) by @weals-theater | Tests a common moving source using four buoys. We permit arbitrarily wrong earlier associations up to an explicit budget and construct both timing outcomes when its premise changes. No inference of two whales from two bearings. |
| [#4105](https://github.com/DenisSergeevitch/whales2human/pull/4105) by @lemonleks | Measures losses under attenuation. We repeat peak picking at different levels and retain empty windows. We cannot estimate how many faint sounds were missed. |

Also relevant are [#4353](https://github.com/DenisSergeevitch/whales2human/pull/4353) on track swaps at Blake, [#4355](https://github.com/DenisSergeevitch/whales2human/pull/4355) on continuous paths, [#4384](https://github.com/DenisSergeevitch/whales2human/pull/4384) on echo direction, [#4311](https://github.com/DenisSergeevitch/whales2human/pull/4311) on early warnings, [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) on a response to a coda and [#4223](https://github.com/DenisSergeevitch/whales2human/pull/4223) on a caller's own hunt. We test none of their behavioral outcomes here.

## Credits and terms

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire and JASCO Applied Sciences, ADEON team, 2020. [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), NOAA NCEI. Follow the original archive's access and citation terms. [T-2986](../../tools/whale-minutes.md) supplies the [whale-minutes release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) and the inventory from [bb56b4a](https://github.com/DenisSergeevitch/whales2human/tree/bb56b4a61e8d980ad4442bc2e46e80929b56fbca/experiments/whale-minutes). [S4400](../../SOURCES.md#s4400-earlier-echo-audit) identifies the two versions of #4066 and the exclusion-only use of #3198. [Pinned digests](inputs.sha256) cover all inputs. Separate derivative terms unclear, originals linked only. No source data or individual tracks redistributed.

Direct and surface delays have long been used in [sperm whale tracking](https://doi.org/10.1016/j.apacoust.2006.05.005) and [localization with refraction](https://doi.org/10.1016/j.apacoust.2006.05.009). The specific contribution here is the bound with unknown caller distance, earlier pair transfer and deterministic association budget. This is a claim about the comparison above, without a claim of priority over the literature.

@astandrik owns this submission and directed the work. OpenAI Codex selected and implemented the tests, wrote the proofs and text, and checked the results. OpenResearch was used for a separate mathematical critique, including the late-B argument. The second numerical route, R refit and Lean checks use the same inputs. Independent human verification and biological replication remain open.
