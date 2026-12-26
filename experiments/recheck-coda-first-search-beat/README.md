# T-2415 · First search clicks after a marked companion coda

**29 of 29 eligible opportunities had a search click listed by the deadline set from the earlier rhythm. The frozen comparison had zero matched controls.** That makes this a coverage result on seven reused Dominica dates. A correctly assigned positive click by the deadline contradicts a delay beyond the deadline for that specific example.

[PR #3191](https://github.com/DenisSergeevitch/whales2human/pull/3191) · @SeiOkami with OpenAI Codex · 2026-12-26 · [Frozen plan](plan.md) in `cdcd7ad1c409d3b2c979512e6906bb8b6f859fe0` · [Parent T-2415](../../theories/failed/coda-echolocation-pause.md)

The parent counted long gaps and measured average click pace over ten seconds. Here the last five search marks before the first listed coda click fix the predicted search beat. The second listed coda click sets the forecast time. The deadline allows a quarter of the wearer's previous median interval beyond that beat. The coda catalogue and the putative speaker labels were assigned retrospectively.

| Date | T-2415 rows | Eligible | Listed by deadline | Source, collision and clock guards together |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 1 | 1 | 0 |
| 2015-03-02 | 9 | 9 | 9 | 6 |
| 2015-03-19 | 1 | 1 | 1 | 0 |
| 2015-03-31 | 6 | 4 | 4 | 2 |
| 2015-04-01 | 14 | 12 | 12 | 6 |
| 2015-04-07 | 2 | 1 | 1 | 0 |
| 2016-05-12 | 2 | 1 | 1 | 0 |
| **Total** | **36** | **29** | **29** | **14** |

Two rows were copies flagged by the parent, three histories were irregular, one had fewer than five usable prior marks, and one beat was already due at issue. No eligible opportunity lacked follow-up. Requiring the stricter attribution screen left 26 of 26 witnesses on five dates. The clock stress left 22 of 22. There were 23 witnesses outside the 25 ms collision screen and 21 outside the 50 ms screen. All three guards together retained 14 witnesses on three dates. Dropping the most represented day leaves 17 of 17 on six dates, or 8 of 8 on two dates with the combined guards. Pooling these marks as independent trials would overstate the evidence.

**Control coverage.** Zero of 29 opportunities met the matching rule, and none had an earlier lead match. The independent recount traced the zero to the allowed windows. Of 109 candidate mark windows examined for the main control, 78 passed regularity and finite-depth checks and 76 passed placement and prefix checks. All 76 had another listed coda onset in the frozen ten-second screen, so no candidate reached motion and pace matching. These are candidate windows counted per opportunity. The earlier lead window contained zero candidate marks in the allowed search-time range. There is no matched difference, sign-flip p-value or physical-effect bound from this panel. No gate was relaxed after scoring.

The result does not establish inter-whale arrival order, independent acoustic source identity or the coverage needed to interpret silence. Even the collision-free marks could be assigned to the wrong source. Smaller delays before the deadline remain possible. New paired tags with continuous, independently source-assigned audio and comparable coda-free activity could supply both the cue and the baseline.

## Replay

Python 3.11 or later. Supply the three exact local releases in the [plan](plan.md), without copying them into the repository. The scorer verifies their SHA-256 digests. Assayag, Gero, Paradise and Diamant with DSWP published [S19A](../../SOURCES.md#s19a-retagged-deployment), Marques and the original tag teams produced [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), and Sharma et al., CETI and DSWP supplied the date map through [S01](../../SOURCES.md#s01-dominica-dialogues). These are the same recordings and releases used by the parent. Only aggregate numbers and original code are public.

```sh
python -I experiments/recheck-coda-first-search-beat/score.py --test
python -I experiments/recheck-coda-first-search-beat/score.py ../private/retag.csv ../private/clall.txt ../private/DominicaCodas.csv --cases ../private/first-beat-cases.json
python -I experiments/recheck-coda-first-search-beat/check.py ../private/retag.csv ../private/clall.txt ../private/DominicaCodas.csv ../private/first-beat-cases.json
```

The case file contains every parent-eligible source locator, its gates and the result of each available comparison. An absent control or lead key means no candidate qualified. Keep the file private. The second program reads all three original files, uses Decimal times, and independently checks parent cases, eligibility, timing witnesses, collision and clock sensitivities, and control selection. It prints `VERIFY: PASS`. The synthetic fixtures check exact-cutoff behavior, transient delay, one missing mark, and that altering marks after the issue time does not change that case's features or selected control.
