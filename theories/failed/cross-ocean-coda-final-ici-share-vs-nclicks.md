# T-4126 · Length-normalized final interval share vs. click count across four ocean catalogues (NOT_SUPPORTED)

- **Status:** `NOT_SUPPORTED` (Stage 2; failed universal cross-ocean `p < 0.01` & `U >= 6` same-sign gate across `S02`, `S782M`, `S01`, `S03`; zero listener claim)
- **PR:** [#4126](https://github.com/DenisSergeevitch/whales2human/pull/4126)
- **Frozen plan:** [`experiments/cross-ocean-coda-final-ici-share-vs-nclicks/plan.md`](../../experiments/cross-ocean-coda-final-ici-share-vs-nclicks/plan.md) (committed in `84cc8483a` before scoring)
- **Scorer & stdlib verifier:** [`score.py`](../../experiments/cross-ocean-coda-final-ici-share-vs-nclicks/score.py) · [`check.py`](../../experiments/cross-ocean-coda-final-ici-share-vs-nclicks/check.py) (`CHECK_PASS max_diff=0.000e+00`)
- **Datasets & earlier looks:** Reuses `S02` (Pacific, Hersh et al. 2022), `S782M` (Mediterranean `clean`, excluding 33 `T-3340` duplicate `codanum`s, Hersh et al. 2026), `S01` (Dominica, Sharma et al. 2024), and `S03` (2023 Galápagos, Beguš 2026). Earlier looks: W01, W04, T-2631, T-3340, T-4080–T-4084.

## Plain-language summary

Within each recording date across four ocean catalogues (`S02` Pacific, `S782M` Mediterranean clean+deduped, `S01` Dominica, `S03` Galápagos), does coda click count (`nClicks >= 4`) predict the length-normalized final interval share `(ICI_last / sum(ICIs)) * (nClicks - 1)` (which equals `1.0` for uniform spacing regardless of `nClicks`)? Results by catalogue: `S02` `0.3317` (`U=218`, `p=0.0001`), `S782M` `-0.1873` (`U=62`, `p=0.0003`), `S01` `0.3651` (`U=83`, `p=0.0001`), `S03` `0.5117` (`U=23`, `p=0.0001`). Outcome: **`NOT_SUPPORTED`**.

## Observed results across ocean catalogues

| Catalogue | Dates | Codas | `mean_stat` | `p_val` | Pos dates | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`S02`** | 218 | 20012 | `0.3317` | `0.0001` | `187/218` | `[0.2913, 0.3701]` |
| **`S782M`** | 62 | 3944 | `-0.1873` | `0.0003` | `19/62` | `[-0.2771, -0.0976]` |
| **`S01`** | 83 | 8420 | `0.3651` | `0.0001` | `67/83` | `[0.2806, 0.4460]` |
| **`S03`** | 23 | 563 | `0.5117` | `0.0001` | `22/23` | `[0.4008, 0.6126]` |

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** Clan-specific coda repertoires (e.g., `1+1+3` vs. `5R` vs. longer regular codas) shifting across dates rather than a universal length-scaling law.
- **Next decisive test:** Test normalized final-interval scaling within fixed vocal clans across independent encounters.



**Interval stopping rule, `S01` date normalization, and one-copy sensitivity (`tools/coda-pairs.csv`):** Both `score.py` and `check.py` now stop at the first missing or nonpositive interval (aligning with `plan.md`, e.g., `DominicaCodas.csv` lines 5076 and 8424) and normalize `/` and `-` date separators in `S01` (`83` calendar dates, `8420` codas, `S01 = +0.36513`, `p = 0.0001`). Keeping one copy per linked call in `tools/coda-pairs.csv` (`445` later-listed duplicate rows dropped) gives `S01 = +0.36460` (`p = 0.0001`, `7978` codas across `83` dates).

## Reproduction

```bash
python3 -I experiments/cross-ocean-coda-final-ici-share-vs-nclicks/score.py --self-test
python3 -I experiments/cross-ocean-coda-final-ici-share-vs-nclicks/score.py --data-dir "$D" --json-out "$D/t4126.json"
python3 -I experiments/cross-ocean-coda-final-ici-share-vs-nclicks/check.py --data-dir "$D" --score-json "$D/t4126.json"
```
