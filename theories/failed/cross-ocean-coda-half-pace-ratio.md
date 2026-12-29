# T-4129 · Second-half vs. first-half coda interval pace ln(mean_2nd / mean_1st) across four ocean catalogues (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed universal cross-ocean `p < 0.01` & `U >= 6` same-sign gate across `S02`, `S782M`, `S01`, `S03`; zero listener claim)
- **PR:** [#4129](https://github.com/DenisSergeevitch/whales2human/pull/4129)
- **Frozen plan:** [`experiments/cross-ocean-coda-half-pace-ratio/plan.md`](../../experiments/cross-ocean-coda-half-pace-ratio/plan.md) (committed in `8fe917801` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/cross-ocean-coda-half-pace-ratio/score.py) · [`check.py`](../../experiments/cross-ocean-coda-half-pace-ratio/check.py) (`CHECK_PASS max_diff=5.551e-17`)
- **Datasets & earlier looks:** Reuses `S02` (Pacific, Hersh et al. 2022), `S782M` (Mediterranean `clean`, excluding 33 `T-3340` duplicate `codanum`s, Hersh et al. 2026), `S01` (Dominica, Sharma et al. 2024), and `S03` (2023 Galápagos, Beguš 2026). Earlier looks: W01, W04, T-2631, T-3340, T-4080–T-4084.

## Plain-language summary

Within each recording date across four ocean catalogues (`S02`, `S782M`, `S01`, `S03`) for codas with `>= 5` clicks (`m >= 4` intervals, `h = m // 2`), does `ln(mean(icis[-h:]) / mean(icis[:h]))` differ systematically from zero? Results by catalogue: `S02` `0.4023` (`U=213`, `p=0.0001`), `S782M` `0.6543` (`U=43`, `p=0.0001`), `S01` `-0.3098` (`U=89`, `p=0.0001`), `S03` `0.7430` (`U=22`, `p=0.0001`). Outcome: **`NOT_SUPPORTED`**.

## Observed results across ocean catalogues

| Catalogue | Dates | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | 213 | 16597 | `0.4023` | `0.0001` | `196/213` | `[0.3507, 0.4560]` |
| **`S782M`** | 43 | 1107 | `0.6543` | `0.0001` | `41/43` | `[0.5559, 0.7494]` |
| **`S01`** | 89 | 7762 | `-0.3098` | `0.0001` | `9/89` | `[-0.3598, -0.2576]` |
| **`S03`** | 22 | 381 | `0.7430` | `0.0001` | `21/22` | `[0.6027, 0.8794]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Dominant asymmetric coda types (e.g., `1+1+3` opening slow then accelerating, vs. `3+1` / rubato endings slowing down) differing by clan and ocean.
- **Next decisive test:** Decompose half-pace asymmetry by vocal clan and coda type on new encounters.



**Interval stopping rule, `S01` date normalization, and one-copy sensitivity (`tools/coda-pairs.csv`):** Both `score.py` and `check.py` now stop at the first missing or nonpositive interval (aligning with `plan.md`, e.g., `DominicaCodas.csv` lines 5076 and 8424) and normalize `/` and `-` date separators in `S01` (`89` calendar dates, `7762` codas, `S01 = -0.30977`, `p = 0.0001`). Keeping one copy per linked call in `tools/coda-pairs.csv` (`445` later-listed duplicate rows dropped) gives `S01 = -0.31025` (`p = 0.0001`, `7322` codas across `89` dates).

## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-half-pace-ratio/score.py --self-test
python3 -I experiments/cross-ocean-coda-half-pace-ratio/score.py --data-dir "$D" --json-out "$D/t4129.json"
python3 -I experiments/cross-ocean-coda-half-pace-ratio/check.py --data-dir "$D" --score-json "$D/t4129.json"
```
