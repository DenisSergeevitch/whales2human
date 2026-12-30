# T-4088 · Post-peak vs. pre-peak listed click count per deep >120 s segment in S429C (`94` tags)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging click-segment dynamics; zero listener or social-call claim; reused recordings)
- **PR:** [#4088](https://github.com/DenisSergeevitch/whales2human/pull/4088)
- **Frozen plan:** [`experiments/s429c-ascent-vs-descent-click-count/plan.md`](../../experiments/s429c-ascent-vs-descent-click-count/plan.md) (committed in `8ed1567e7` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-ascent-vs-descent-click-count/score.py) · [`check.py`](../../experiments/s429c-ascent-vs-descent-click-count/check.py) (pure Python stdlib, max diff `5.551e-17`)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Within deep `> 120 s`-delimited click segments (`max_seg_z >= 200 m`, `dur >= 300 s`, `>= 30` listed clicks, `>= 3` segments/tag) in `S429C`, is the number of listed clicks *after* the deepest listed click systematically lower or higher (`ln(n_post / n_pre)`) than *before* it — and does any asymmetry survive the pre-registered threshold-depth cut (`G1`: clicks with `z >= max(z_first, z_last)`)? Across `94` qualifying listed tags (`851` observations), `P1` is **`-0.2544`** (`31/94` positive tags, `p = 0.0001`, 95% CI `[-0.3467, -0.1654]`), with guards `G1` `+0.1066` (`p = 0.0369`), `G2` `-0.2751` (`p = 0.0001`), `G3` `-0.2650` (`p = 0.0001`), `G4` `-0.2134` (`p = 0.0002`), yielding **`NOT_SUPPORTED`** under the frozen `p < 0.01` rule across `P1` and `G1`–`G4`.

## Observed results vs. pre-registered guards

| Spec | Units | Observations | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1`** (All listed clicks in deep segments (`max_seg_z >= 200 m`), by tag) | 94 | 851 | `-0.2544` | `0.0001` | `31/94` | `[-0.3467, -0.1654]` |
| **`G1`** (Threshold-depth cut (`z >= max(z_first, z_last)`, first and last marked click at or deeper than the deeper endpoint)) | 94 | 851 | `+0.1066` | `0.0369` | `52/94` | `[+0.0121, +0.2101]` |
| **`G2`** (Rapid-click runs removed (`>= 5` consecutive ICIs `< 0.2 s` stripped before segmenting)) | 94 | 852 | `-0.2751` | `0.0001` | `28/94` | `[-0.3641, -0.1879]` |
| **`G3`** (Recording-day clustering (`tag[:-1]`)) | 69 | 851 | `-0.2650` | `0.0001` | `22/69` | `[-0.3574, -0.1712]` |
| **`G4`** (Drop each tag's final segment) | 88 | 748 | `-0.2134` | `0.0002` | `33/88` | `[-0.3132, -0.1164]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Click depths alone cannot establish the true physical dive peak or tag detachment (`T-3521`), and `G1` directly tests whether any click-count shortfall persists once both legs are cut at the same depth threshold.
- **Next decisive test:** Compare pre-peak and post-peak click counts using continuous pressure-sensor dive peaks and verified surface crossings.



**Clarification on `G1` endpoint rule:** In `score.py:152–157`, `G1` locates the first and last click positions meeting the depth threshold and counts every click between those endpoints (which includes `105,615` shallower intermediate clicks across `191` of `851` segments, e.g., one `pm10_211b` segment spanning `3,445` clicks of which `3,363` meet the threshold). Filtering individual clicks strictly at the depth threshold yields `+0.0745` (`p = 0.1133`) vs. `+0.1066` (`p = 0.0369`) for the coded endpoint rule; both fail the frozen `p < 0.01` gate.

## Reproduction

```bash
python3 -I experiments/s429c-ascent-vs-descent-click-count/score.py --self-test
python3 -I experiments/s429c-ascent-vs-descent-click-count/score.py --data-dir "$D" --json-out "$D/t4088.json"
python3 -I experiments/s429c-ascent-vs-descent-click-count/check.py --data-dir "$D" --score-json "$D/t4088.json"
```
