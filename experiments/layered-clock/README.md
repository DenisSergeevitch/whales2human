# Four receivers and a possible acoustic response

[Study](../../theories/current/layered-clock.md) · [Mathematics](proof.md) · [Data and credit](sources.md) · [First plan](plan.md) · [Expected outputs](expected/)

T-4581 · [#4581](https://github.com/DenisSergeevitch/whales2human/pull/4581) · @astandrik with OpenAI Codex · [S09 and S4581](../../SOURCES.md#s4581-four-buoy-timing-and-sensor-checks)

Exploratory. All plans and outcomes were recorded locally before the draft. No independent human review of this calculation is implied. Counterexamples, controls and known failures are part of the result. This checks whether one pulse could have reached the source of a second pulse in time. It cannot identify an animal or predict its next action.

### Three different checks

- [Timing](expected/timing.json) leaves 44 of the original 47 exclusions under horizontal layers. The direct examples and the earlier common-order gate fix the panel.
- [Local acoustic coverage](expected/outside.json) fails its prediction. At all eight marks the side channels support 8/47 pairs versus 46/111 others. These two groups are defined by T-4242, before applying our layer test.
- [Angles](expected/angles.json) leave five examples worth checking after intersecting timing with local detections. [None](expected/intersection.json) survives the combined errors plus every one-buoy omission. Do not remove unconfirmed clicks from the activity history.

## Recount the side microphones offline

From the repository root run

```sh
python3 -ISB experiments/layered-clock/recount.py
```

Only [recount.py](recount.py) and [side-marks.tsv](side-marks.tsv) need to be together. The script uses the Python 3.12 standard library. It reads no summary, flags or audio. The table has 3,792 data rows and 261,405 bytes with LF line endings. Its SHA-256 is `d58b066cc47fc84fb041f7e603577257af29abed5170046691de85c8f814bdd7`.

| Column | Meaning |
|---|---|
| `day` | D1–D6 in UTC order, 7, 24 and 29 Dec 2023, then 2, 4 and 11 Jan 2024. |
| `arm` | `original` for the 47 T-4242 direct exclusions and `other` for the remaining 111 common-order pairs. The 44 layer exclusions are a later subset of the 47. |
| `pair`, `mark` | A table-local pair key P001–P158 and eight slots per pair, two pulses at four buoys. |
| `shift_ms` | 0 at the nomination, −137 and +137 for the two controls on that same slot. |
| `r_a`, `r_b`, `r_c` | Peak block RMS divided by local median background RMS for Tetra-A, B and C on the same buoy. |
| `rho_ab`, `rho_ac`, `rho_bc` | Maximum signed correlation for each local sensor pair over lags from −45 through +45 samples at 100 kHz. |

For each row, try AB, AC and BC separately. **Both** ratios must be ≥3 and the correlation on **that same sensor pair** must be ≥0.55. One qualifying sensor pair suffices. Count a complete pulse pair only if all eight slots pass at one common shift. Keep failures in the denominators. See the [filter and window definitions](wave-plan.md#fixed-screen).

| Shift | Original pairs | Other pairs | Original marks | Other marks |
|---|---:|---:|---:|---:|
| 0 ms | 8/47 | 46/111 | 277/376 | 757/888 |
| −137 ms | 0/47 | 0/111 | 28/376 | 28/888 |
| +137 ms | 0/47 | 1/111 | 18/376 | 38/888 |

At zero shift, subtract the other fraction from the original within each shared day. The three comparisons are 3/25 vs 18/50, 5/14 vs 4/8 and 0/7 vs 22/44. Their unweighted mean is −206/7 percentage points (−29.43). Days with just one group contribute to the pooled counts only.

The table keeps all 1,264 mark occurrences from 1,248 distinct centres. Repeated nominations can have identical readings. Within a pair, slots are sorted by their three tuples of published decimal strings. Pairs are sorted by day, group and the eight sorted slots. Within a day, the keys carry no time order. The table omits timestamps, buoy labels, locations and track IDs. We use five decimal places because four would move one correlation across 0.55. The [exporter](export_sides.py) stops if rounding changes any comparison at 3×, 13 dB or 0.55.

This checks scoring from measured features. To check extraction too, use the full replay below. It rebuilds the table from S09 pressure windows and checks its bytes. With `--detail`, [a second calculation](check_sides.py) compares the complete groups of readings using a different filter implementation. [Data and credit](sources.md#field-sources).

## Try the rule offline

Use Python 3.12 from the repository root. No third-party packages or audio are required.

```sh
D=experiments/layered-clock
python3 -ISB "$D/quick.py"
python3 -ISB "$D/test_layer.py"
```

The example uses artificial coordinates. The first pulse reaches every recording station first. Under the specified horizontal layers the test rules out either pulse as the trigger of the other, but leaves one direction unresolved in the combined stress. The two tests differ in the allowed errors and exposure horizon.

To use your own one-pair JSON pass its path to `quick.py`. Supply four `stations_mm` triples (local east, north, nonnegative depth in millimetres), four nonnegative `drift_mm` allowances (extra position error due to movement, rounded up in mm), and `times_us`, two rows of four integer times on a **common** clock, in microseconds. Columns must correspond across arrays. [Example input](example.json). The command prints zero-based pivot indices. `order` means a negative upper lag. `layers-j` means all tested inverse-time bins failed at receiver j. `open` leaves the direction undecided. `skip` and `inconsistent` also abstain. Never treat an empty model as evidence of a particular interaction. Establish a fit, verify the marks and compare rival source assignments separately. Keep the clicks even when ruling out a proposed exposure.

## Reproduce from source

Use the same versions as the local replay, CPython 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and h5py 3.14.0. A fresh external directory prevents private observations entering Git. The two stages below share that cache. The first needs no pressure recordings. For the full run allow roughly 3 GB free plus the Python environment. The archive serves byte ranges, and network time can dominate. No credentials are needed. No location or time for a particular animal is printed.

This checkout includes [T-4242](../buoy-order/README.md). The driver checks its four required files against [the tested revision](https://github.com/weals-theater/whales2human/tree/75e5dfc90d81b6072dec8237254e36bd0c89689a/experiments/buoy-order) and the original track selection against [inputs.sha256](inputs.sha256). Run these commands from the repository root in the same shell. Keep the temporary folder outside the repository.

```sh
set -eu
D=experiments/layered-clock
W=$(mktemp -d)
python3.12 -m venv "$W/venv"
PY="$W/venv/bin/python"
"$PY" -m pip install --only-binary=:all: numpy==2.3.5 scipy==1.16.3 h5py==3.14.0
PARENT="$PWD/experiments/buoy-order"
"$PY" -IB -m unittest discover -s "$D" -p 'test_*.py'
"$PY" -IB "$D/replay.py" "$PARENT" "$W/cache" "$W/first" --timing-only --fetch
```

The timing replay checks the navigation and the profile summaries and requires the original 336 candidates, 267 direct fits, 158 common orders, 47 parent vetoes and 48 feasible response controls. It should recover 44 of the 47 under arbitrary depth-dependent speed, including 21 after deleting the largest contributing date. A separate full run also downloads the side channels and the transmitter controls.

```sh
"$PY" -IB "$D/replay.py" "$PARENT" "$W/cache" "$W/full" --fetch --detail
```

For any repeat, omit `--fetch` and specify a new output directory. Each full replay checks the JSON summaries against the committed values. A changed input digest, missing coverage or output mismatch stops verification. The optional `--detail` uses separate numerical paths. These include a new TSV reader, exact rational envelopes, different filters, Cartesian reconstruction of local angles, independent interval tests and separate FFTs. The original four-way nominations and direct fit search are inherited. Repeating arithmetic does not create new field data.

For an optional kernel check use the bin folder of Lean 4.33.1, commit `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`. Only Std is needed. The verifier builds both modules outside the checkout, checks seven signatures and their axiom sets, replays them with `leanchecker`, and requires a reversed inequality to fail.

```sh
"$PY" -ISB "$D/lean_check.py" "$LEAN_BIN"
```

## Reading the attempts in order

| Design frozen before that step | New quantity | Result file |
|---|---|---|
| [Layer plan](plan.md) | Physical timing, known eligible controls and drop-one checks | [timing](expected/timing.json), [profile coverage](expected/ctd.json) |
| [Side microphones](wave-plan.md) | Other hydrophones at the nominations and ±137 ms | [waves](expected/waves.json) |
| [Angle test](direction-plan.md) | Agreement with a particular direct location and with all allowable direct bins | [angles](expected/angles.json) |
| [Rivals](rival-plan.md) | Additional local delays and refraction | [rivals](expected/rivals.json) |
| [Combined errors](intersection-plan.md) | Same events under simultaneous uncertainty | [intersections](expected/intersection.json) |
| [Speaker control](speaker-plan.md) | Controlled transmissions on 12 January and wrong keys | [speaker](expected/calibration.json) |
| [First arrival](front-plan.md) | Alternative peak choice after a failed control | [front](expected/front.json) |
| [Other dates](transfer-plan.md) | Out-of-date test and 180-key search | [other dates](expected/transfer.json) |
| [Unmatched records](labels-plan.md) | Direct pressure comparison and repeated sweep | [shared signals](expected/shared.json) |
| [Other common-order cases](outside-plan.md) | Same tests on the other 111 pairs | [coverage](expected/outside.json) |
| [Selection challenge](selection-plan.md) | Comparison within segments, by level and by nearby time | [selection](expected/selection.json) |

For the direct comparison and its limits see [T-4242](https://github.com/DenisSergeevitch/whales2human/pull/4242) and [T-4276](https://github.com/DenisSergeevitch/whales2human/pull/4276). The authors of both provide replay instructions. We matched `results.txt` at 75e5dfc90d and `checks.txt` and `run.txt` at 25ee040ebc using the parent versions they specify. Only T-4242 modules are required by this study. The full command here reproduces the new comparisons. The 46 tests include synthetic signals, error cases and a comparison of the offline counts with the original daily totals and both controls. The `expected` files contain aggregates and calibration indices only. Read the failure, skip and coverage counts with each denominator. Tests on the 158 direct examples are conditional on the parent selection.

The first version missed a simulated nonresponse. An initial control also incorrectly demanded that relabelling a noncausal example leave the old fit feasible. [The record](plan.md#audit-of-the-first-run) explains the correction. In the other-date acquisition the initial inventory missed two absent channels and then mistook a present Top for a missing one. [The explicit check](transfer-plan.md#corrected-inventory-still-before-transfer-scores) fixed this before those scores. All site groupings and shortfalls remain visible.
