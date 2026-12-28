# T-4089 · Within-segment click-pace spread IQR(ln ICI) vs. deepest listed click depth in S429C (Exploratory; `70` tags)

- **Status:** **Exploratory descriptive pattern on reused `S429C` data** (Stage 3; individual foraging click-segment dynamics; zero listener or social-call claim; met frozen `p < 0.01` gate across `P1` and `G1`–`G4`, but on reused recordings with earlier looks `T-2463`, `T-2465`, `T-2630`, `T-3524`, `T-3619`–`T-3630`, `#4086`–`#4088`)
- **PR:** [#4089](https://github.com/DenisSergeevitch/whales2human/pull/4089)
- **Frozen plan:** [`experiments/s429c-segment-ici-iqr-vs-max-depth/plan.md`](../../experiments/s429c-segment-ici-iqr-vs-max-depth/plan.md) (committed in `d6bed665f` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-segment-ici-iqr-vs-max-depth/score.py) · [`check.py`](../../experiments/s429c-segment-ici-iqr-vs-max-depth/check.py) (pure Python stdlib, max diff `5.551e-17`)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Within an individual tag's deep `> 120 s`-delimited click segments (`>= 6` segments/tag) in `S429C`, does within-segment click-pace spread (`IQR(ln ICI)` over `(0.20, 2.50] s` intervals) systematically widen or narrow with deepest listed click depth (`max_seg_z`)? Across `70` qualifying listed tags (`759` observations), `P1` is **`+0.2276`** (`46/70` positive tags, `p = 0.0001`, 95% CI `[+0.1246, +0.3320]`), with guards `G1` `+0.2360` (`p = 0.0001`), `G2` `+0.2069` (`p = 0.0012`), `G3` `+0.1997` (`p = 0.0006`), `G4` `+0.1230` (`p = 0.0005`), yielding **`SUPPORTED`** under the frozen `p < 0.01` rule across `P1` and `G1`–`G4`.

## Observed results vs. pre-registered guards

| Spec | Units | Observations | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All listed clicks (`max_seg_z >= 200 m`), by tag) | 70 | 759 | `+0.2276` | `0.0001` | `46/70` | `[+0.1246, +0.3320]` |
| **`G1`** (Rapid-click runs removed (`>= 5` consecutive ICIs `< 0.2 s` stripped before segmenting)) | 70 | 760 | `+0.2360` | `0.0001` | `46/70` | `[+0.1302, +0.3419]` |
| **`G2`** (Recording-day clustering (`tag[:-1]`)) | 55 | 759 | `+0.2069` | `0.0012` | `35/55` | `[+0.0833, +0.3277]` |
| **`G3`** (Deeper segments (`max_seg_z >= 400 m`)) | 67 | 717 | `+0.1997` | `0.0006` | `43/67` | `[+0.0896, +0.3028]` |
| **`G4`** (Partial OLS `IQR(ln ICI) ~ ln(max_seg_z) + ln(seg_dur)` controlling segment duration) | 70 | 759 | `+0.1230` | `0.0005` | `49/70` | `[+0.0589, +0.1902]` |

## Independent post-hoc checks (by `@sergey-nechaev`, exploratory on same recordings)

Independent review reproduced all five rows above to the digit and tested three follow-up explanations on the same `S429C` click depths:

- **Descent/ascent legs are not the main driver:** Restricting `evaluate_spec` to the bottom span alone (between the first and last click with `z >= 0.85 * max_seg_z`, leaving all other rules and seeds unchanged) still passes all five checks: `P1` `+0.2246` (`45/70`, `p = 0.0001`), `G1` `+0.2200` (`45/70`, `p = 0.0001`), `G2` `+0.2152` (`35/55`, `p = 0.0012`), `G3` `+0.2067` (`42/67`, `p = 0.0005`), `G4` `+0.1357` (`47/70`, `p = 0.0036`). The descent leg alone gives `+0.10` (`[+0.01, +0.19]`, `37/70`).
- **Much weaker in lists with few rapid/buzz clicks (and differs by region/sea):** Stratifying by rapid-run share ([`experiments/buzz-marks`](../../experiments/buzz-marks/README.md#how-much-of-each-list-stands-in-rapid-runs)):
  - `>= 10%` rapid clicks (`22` tags): whole segment `+0.40` (`[+0.22, +0.56]`), bottom alone excluding rapid runs and `15 s` around them `+0.37` (`[+0.21, +0.53]`).
  - `< 5%` rapid clicks (`47` tags): whole segment `+0.17` (`[+0.05, +0.29]`), bottom alone excluding rapid runs and `15 s` around them `+0.13` (`[+0.00, +0.26]`).
  - Because the two groups come from different seas, this reflects regional differences as well as list annotation rules. (In sibling `T-4122`, stripping all `<= 0.50 s` buzz-approach intervals inside the bottom zone also weakened the correlation.)
- **Fixed vertical thickness remains unsettled:** Restricting to clicks within a fixed `60 m` layer above the deepest click drops the correlation to `+0.06` (`[-0.04, +0.17]`), whereas a matched-count contiguous sample from the bottom gives `+0.11`, so smaller sample size explains part of the drop.

## Strongest limitation & next decisive test

- **Strongest limitation:** Even within the bottom phase, the effect is much stronger in rapid-click-rich regional lists (`+0.37` vs. `+0.13` in `< 5%` rapid-click lists), and a deeper dive's proportional bottom zone (`>= 85%` of `max_seg_z`) spans more vertical metres than a shallower dive's.
- **Next decisive test:** On new, uniformly annotated DTAG deployments (explicit buzz & buzz-approach removal), test bottom-phase `IQR(ln ICI)` vs. maximum dive depth within a **fixed-thickness depth band** (e.g., `60 m` above deepest click) matched for click count, stratified by sea/region.

## Reproduction

```bash
python3 -I experiments/s429c-segment-ici-iqr-vs-max-depth/score.py --self-test
python3 -I experiments/s429c-segment-ici-iqr-vs-max-depth/score.py --data-dir "$D" --json-out "$D/t4089.json"
python3 -I experiments/s429c-segment-ici-iqr-vs-max-depth/check.py --data-dir "$D" --score-json "$D/t4089.json"
```
