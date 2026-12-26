# Norwegian 3S `dc`-as-blackfish & `-7.5 min` look-ahead audit

[Discovery report](../../discoveries/double-clicks-as-blackfish.md) · [Frozen plan (`aa8daf4db`)](plan.md) · [Credited CC BY 4.0 `S2648R` extract](extract/README.md) · [Pinned inputs](inputs.sha256) · [Primary scorer](score.py) · [Independent pure-stdlib verifier](check.py) · [Derived summary](results.json)

## Inputs & credited CC BY 4.0 `S2648R` extract

Place the three non-OSF upstream files under a local folder `$DATA` (in `S160W/`, `S429C/`, `S148M/` or flat inside `$DATA`):

- `S160W/Supplementary_data.Rdata` ([S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), SHA-256 `aba021b7…`)
- `S429C/clall.txt` ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), SHA-256 `26606776…`)
- `S148M/Manuscript_mtab_etab.Rd` ([S148M](../../SOURCES.md#s148m-norwegian-minute-records), CC BY 4.0, SHA-256 `966fe648…`)

For **[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)** (`experiment_clean.RData`, `mtabs.rd`, `dtabs.rd`; Burslem, Miller & Isojunno 2026, OSF `g698z`, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), both `score.py` and `check.py` support **two identical modes**:
1. **Default (no OSF download required):** If all three raw `S2648R` `.RData`/`.rd` files are absent from `$DATA`, both scripts automatically load and SHA-256-verify the credited CC BY 4.0 extract committed in [`extract/`](extract/README.md) (`DW`/`DW?` rows, `RC`/`BUZZ` rows, and C2b columns of `mtabs.rd`/`dtabs.rd`; no `Lat`/`Lon` columns, derived `Bathy`/`ts_solno` covariates retained). Providing a partial subset of raw `S2648R` files raises an explicit error.
2. **Full raw OSF mode:** If all three raw files (`S2648R/experiment_clean.RData`, `mtabs.rd`, `dtabs.rd`) are placed in `$DATA`, both scripts verify their pinned SHA-256 digests in [`inputs.sha256`](inputs.sha256) and read them directly, and `check.py` additionally verifies exact cell-by-cell parity between the raw OSF tables and the five committed extract files. Both modes produce byte-identical `results.json`.

## Offline self-tests (no external data required)

```sh
python3 -I experiments/dc-blackfish-audit/check.py --self-test
```

## Full reproduction & independent pure-stdlib verification

```sh
export OPENBLAS_NUM_THREADS=1
uv run --no-project --with rdata --with numpy --with pandas --with scipy --with xarray \
  python experiments/dc-blackfish-audit/score.py \
  --inputs "$DATA" --repo-root . --out experiments/dc-blackfish-audit/results.json

python3 -I experiments/dc-blackfish-audit/check.py \
  --inputs "$DATA" --results experiments/dc-blackfish-audit/results.json
```

Expected headline verification outputs:
- Exploratory 2019: `186` `dc` rows (`0` pre-2019, `1,133` pre-2019 `label == "DW"`), `29` unique notes (`0` mentioning blackfish/dolphins; `76` bare `'dc'`, `1` stranger, `1` tag noise), `15,941/15,943` (`99.9875%`, `FP=0`, `FN=2`) exact `[-510 s, +7590 s]` reconstruction of `S160W` `DW_2h`, `7,023/8,474` (`82.88%`) `dc`-only vs `954/8,474` (`11.26%`) `pkw`+`pkw/dw?` (`684/8,474` = `8.07%` strict `pkw`: `243a` `7/202`, `244a` `9/347`, `255c` `1/135`), `11/15` tags with zero `pkw`/`pkw/dw?` (`12/15` zero strict `pkw`).
- `C1` (`S429C` `clall.txt`, `1,664,087` clicks on `12` clean tags; corrupted duplicate `sw19_243a` [`90.67%` `sw19_241a` clicks within `2 ms`] excluded and kept as negative control): `CONFIRMED` on **`12/12`** clean tags (`n = 95` paired buzz-free `dc`, median `min ICI = 0.0645 s` vs `0.4826 s`, `Δ_ici = +0.4086 s`, `p = 0.000488`; **`12/12`** positive on `Δ_short = +87.55 pp`, `p = 0.000488`; strict same-`RC` `n = 67`, `p = 0.000488`; date-clustered `8/8`, `p = 0.007812`; overlapping-recording `7/7`, `p = 0.015625`).
- `C2a` (`S160W` Wensveen): `NF_prob` `INCONCLUSIVE` on both `exposures` and `baseline` under CR2 (`baseline nodc_causal` `-0.8918, p_CR2 = 0.0680`, `14` physical whales `p_CR2 = 0.0697`) versus `DISCONFIRMED` under CR1 (`p_CR1 = 0.0292`, OLS `p = 0.1532`; `plan.md:70` named both); `2×2` factorial points to `dc` rather than look-ahead on `fluken` (`+0.0534` pub / `+0.0510` nopre / `+0.0520` all-causal → `-0.0335` nodc-pubwin / `-0.0320` nodc-causal / `-0.0422` truebf-causal).
- `C2b` (`S2648R` Burslem): `INCONCLUSIVE` (`mtabs R^2 = 0.9633`, `13/14` non-edge transitions matched, unbiased look-ahead `-7.87 min` pre-2019 `n=4` / `-8.02 min` 2019 `n=9`; unified `dtab` `R^2 = 0.6088` raw / `0.7168` zeroed `< 20 m` / `0.6250` mean / `0.5742` max on `662` clean dives; `< 20 m` zeroing `0/52` in `dtab` [`28/52` on `sw19_244a`; `12/12` post-sonar `< 20 m` dives also wipe `SEL_cum_prev == 0` & `ts_prev == 54000` vs `1/272` & `0/272` deeper] and `0/37` in `base` [`28/37` on `sw19_244a`] confounds `p_deepgi`, and published `Max_depth p = 0.0613`; `10/6` clean baseline onsets `INCONCLUSIVE`, placebo `79/140` vs `0/140` at `== 900` and `115/140` vs `70/140` at `> 0`).
- `C3` (`S148M` `GMOO_tsince`): `leaked_pre2019` (`0` `dc`, `63/64` resets median `-8.03 min`, `57/63` in `[-8.5, -7.5] min`, `9/10` strict `NaN → 0` resets median `-7.63 min`, plateau `17.0 min`).
- `C4` (`whales2human` replays & `T-2611`): exact `450 s` `S160W` bound yields `238` future-leaked rows (max `449.84 s`), `15`–`50` recipient leaks per predictive script (`4`, `4`, `1` in `T-2611`'s 200-row tested samples on its `3` covered scripts); all `11` `T-401` `PAIRS_2019` agreements recomputed; `T01/#1038 --strict-coverage` jumps `229` (`1` pair) → `1,323` (`4` pairs, full-rule diagnostic scoring `FAILED`); all `7` negative listener verdicts stand.
