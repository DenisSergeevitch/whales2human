# How much can identifying the caller improve a stroke forecast?

T-4855 · [#4855](https://github.com/DenisSergeevitch/whales2human/pull/4855) · Exploratory study · @astandrik with OpenAI Codex · 29 December 2026

[Article](../../theories/current/clock-roles.md) · [Detailed results](results.md) · [Derivation](bounds.md) · [Sources, reuse and credits](sources.md) · [First protocol](plan.md) · [Replays](expected/)

On two Norwegian tags we tried to predict whether the next minute would contain fewer fluke strokes than the median of the last three. In 13 minutes with an inferred recipient, a rule based on shared clicks reduced Brier error by 0.02093. It saved **0.000109 over 2,503 eligible wearer-minutes**. Two earlier time shifts did better locally. One switched role can remove the local gain.

Could better identification alone rescue it? Hold the baseline and windows fixed. Give a forecaster every outcome and allow it to correct **one recipient per matched stretch**. Even before using depth or swimming speed, a common clock with rate error ≤50 ppm and a 20 ms order allowance caps the overall gain at **0.004880** for the chosen 10 s wait. This result uses one reused encounter. It is conditional on the matches and the timing assumptions. It is not evidence of reception by a whale.

## Where to start

- To check the main claim without the two datasets, use the two commands below. The first checks the cost of 25 conflicts. The second ties the finite data to the Lean proof.
- To trace the 44 opportunities and the 13 alarms to the original records, follow [the forecast](forecast.py), [the independent reconstruction](independent.py) and [the comparison](compare.py). The [deadline sweep](deadlines.py) checks all target changes from 5 to 70 s.
- To check what is new, see the [comparison with seven related studies](../../theories/current/clock-roles.md#what-this-shares-with-other-studies), [T-1573 transfer](expected/transfer.json) and [42-link crosswalk](expected/leverage.json). All use previously examined observations.

## Two ways to verify

**No source files needed for the finite bound.** From the repository root with Python 3.12 run

```sh
D=experiments/clock-roles
python3 -ISB "$D/offline.py"
python3 -ISB "$D/lean_data.py"
```

The [anonymous certificate](order-certificate.json) lists 44 pairs of rounded upper savings and 25 incompatible choices. Its two-file check needs only the JSON and `offline.py`. Expect **14,433,071,129 − 2,219,169,664 = 12,213,901,465** in billionths. Divide by 2,503 and by a billion. The fractions are conditional on the supplied losses and conflicts. The second command checks the translation to the data block in [Order.lean](Order.lean).

The optional machine proof uses the `bin` directory of Lean 4.33.1, commit `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`. Only Std is required. [CheckOrder.lean](CheckOrder.lean) checks the six declarations. The verifier builds in a temporary directory, checks the data, source digest, exact signatures and axioms, replays both modules with `leanchecker`, and rejects a version with an extra hypothesis despite its unchanged axiom list.

```sh
python3 -ISB "$D/lean_check.py" "$LEAN_BIN"
```

**From the two public data sources.** Allow about 2 GB outside the repository. Use a fresh environment without credentials. No R code is run. The optional [downloader](fetch_inputs.py) reads the public file link as text from a pinned supplement and checks both input hashes. If the files are already available, skip the download command and set `DATA` to their common parent. See [access and terms](sources.md#inputs) before downloading. The study itself never sends recordings or observations to a service.

```sh
set -eu
D=experiments/clock-roles
W=$(mktemp -d)
python3.12 -m venv "$W/venv"
P="$W/venv/bin/python"
"$P" -m pip install --only-binary=:all: -r "$D/requirements.txt"
DATA="$W/data"
"$P" -ISB "$D/fetch_inputs.py" "$DATA"
"$P" -IB -m unittest discover -s "$D" -p 'test_*.py'
"$P" -IB "$D/replay.py" "$DATA"
```

Append `"$LEAN_BIN"` to the last command to include kernel replay. The checks take several minutes. The input directory must contain `S429C/clall.txt` and `S160W/Supplementary_data.Rdata`. The checkout needs [the pins](../pressure-time.sha256) and [the T-2612 cases](../shared-effort/cases.csv) and [selection](../shared-effort/selection.csv). No other study code is imported. The release was run on ARM64, CPython 3.12.14 and the [pinned environment](requirements.txt). Warnings about the unconverted POSIXct/POSIXt classes are expected. We require numeric UTC seconds and independently read the native R vectors.

Expect 24 tests, 19 matching summaries, regeneration of the certificate, 2,503 identical rows in the independent reconstruction and probability differences below 10⁻⁷. Integer entries are exact. The driver allows 2 × 10⁻⁹ absolute differences only on floating output. `compare.py` includes the independent replay. The largest observed probability difference was 2.09 × 10⁻¹¹ or less. No manual choice of tags, pulses or labels is needed.

## Reading the work in order

The references below name the plan commits in this branch. They were recorded locally before each corresponding score and first published together. Later questions were informed by earlier answers. The study is exploratory.

| Protocol | First plan commit | Main implementation and result |
|---|---|---|
| [Initial role prediction](plan.md) | `1b510d0cb6` | [run.py](run.py) · [role counts](expected/initial.json) |
| [Switch both outcomes](challenge.md) | `6552451341` | [movement.py](movement.py) · [kinematic.py](kinematic.py) · [joint motion](expected/kinematic.json) |
| [Lose measurements and change timing](stress-plan.md) | `6df4fb6cc3` | [independent propagation](bands.py) · [omissions](expected/stress.json) · [parameters](expected/parameters.json) |
| [Pivotal detections](leverage-plan.md) | `b5106def69` | [leverage.py](leverage.py) · [second detection rule](expected/leverage.json) |
| [Verify movement examples and add clicks](geometry-plan.md) | `e90cbe8d16` | [certificate.py](certificate.py) · [dense.py](dense.py) · [all 2,050 points](expected/dense.json) |
| [Forecast every eligible minute](prospective-plan.md) | `8e632890d1` | [forecast.py](forecast.py) · [forecasts](expected/forecast.json) · [removals](expected/deletions.json) |
| [Challenge the association](falsification-plan.md) | `47b9d4f3fb` | [rivals](expected/rivals.json) · [independent.py](independent.py) · [compare.py](compare.py) |
| [Best possible savings](budget-plan.md) | `abcb32835a` | [budget.py](budget.py) · [bounds](expected/budget.json) · [independent check](expected/oracle-check.json) |
| [Order alone](order-plan.md) | `3dd42539e4` | [order.py](order.py) · [rate limits](expected/order.json) · [public witness](public.py) |
| [All delays and field clocks](deadline-plan.md) | `082469d4a8` | [sweep](expected/deadlines.json) · [second method](verify_sweep.py) |
| [Earlier depth study](prior-plan.md) | `761d4e2726` | [transfer](expected/transfer.json) · [explicit deletion sets](expected/enumeration.json) |
