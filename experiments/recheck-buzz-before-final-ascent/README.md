# Buzz opening gave no gain in forecasting a durable departure from local depth

2026-12-25 · @SeiOkami with OpenAI Codex · [#3017](https://github.com/DenisSergeevitch/whales2human/pull/3017) · [Parent T-2660](../../theories/current/last-tactic.md) · [Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/8d30b531034f043c162a44e1a1ffa7a2061fcf72/experiments/recheck-buzz-before-final-ascent/plan.md)

The acoustic prefix did not meet the forecast rule. Adding its build-up length to depth and earlier movement raised equal-individual Brier loss from 0.034344431 to 0.034419631, a relative worsening of 0.219%. Of 1,551 opportunities at least one second before the depth landmark, 62 reached it within 30 seconds. The fitted direction changed under an alternative depth rule, so the association with build-up length remains unresolved. These are exploratory comparisons on reused dives.

## Correction after review

We withdraw the description of the landmark as the start of the final ascent. The frozen rule marks a **durable departure from a local depth at or after the dive maximum**. It takes the first one-second block at or after the deepest block where depth has decreased by at least 15 m 30 s later and never returns to within 5 m of the block's depth or deeper between that 30 s point and the near-surface reference. A later descent can stay shallower than the starting depth while reversing much of the initial rise. The plan, event times and score are preserved. [Maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/3017#pullrequestreview-6509349358)

A post-score recount found that the landmark fell on the deepest block in 109 of 204 dated dives and within 30 s of it in 163. The median interval to the near-surface reference was 1,361 s. Between the landmark and that reference, depth increased by at least 20 m from a preceding shallower block in 161 dives and by at least 50 m in 135. These counts use the same one-second depth medians and each dive's running shallowest depth since its landmark. They show why 201 of 204 last-buzz triggers following the landmark cannot be interpreted as occurring during final ascent.

## Timing and coverage

Issue at the first click completing three consecutive intervals at or below 1/15 s. Compare the elapsed time from the listed first click to issue with a baseline that already includes the rapid intervals' rate, depth and recent depth changes, elapsed time, and earlier buzz history. The depth-only outcome uses a lasting loss of depth relative to the starting block and observed near-surface completion. The buzz list plays no part in the depth rule. The tagged echolocator supplies both the prey-pursuit buzz and the movement. The release cannot support individual acoustic reattribution or establish another whale's receipt.

Of 243 DSWP dives, 228 have a derived trajectory. Excluding 20 flagged truncated tracks and 4 without ten consecutive near-surface seconds leaves 204 dated tracks. Among 3,686 listed buzzes, 385 with an eligible acoustic trigger lack an available untruncated track, two do not trigger, and one has a non-increasing click time after its trigger. The remaining 3,298 have track windows and a valid trigger; 75 lack a depth landmark. Of 3,223 dated opportunities, 1,666 are at or after the landmark and 6 are less than one second before it. The primary 1,551 opportunities span 201 dives, 31 deployments and 20 release-local wearers, with positive cases in 18 wearers.

The last listed buzz reached the trigger at or after the depth landmark in **201 of 204** complete dated dives. This was 201 and 198 under initial-drop rules of 10 and 20 m. The latest qualifying issue preceding the landmark was within 30 s in 59 of 201 dives (median lead 66.0 s). The preceding issue was within 30 s in 3 of 189 (median 166.5 s). These ranks describe timing relative to the depth landmark only.

## Comparisons

Lower Brier loss is better. The intervals resample paired wearer-average loss gains using fixed fits. The 20 wearers are release-local groups. Verified encounter dates and overlap links are unavailable.

| Comparison | Landmark or control cases / issues | Motion and history | Add build-up |
| --- | ---: | ---: | ---: |
| At risk, primary 15 m rule | 62 / 1,551 | 0.034344431 | 0.034419631 |
| At risk, refit without wearer with most positives | 53 / 1,429 | 0.033464503 | 0.033550010 |
| At risk, 10 m rule | 64 / 1,534 | 0.038224230 | 0.038276247 |
| At risk, 20 m rule | 67 / 1,633 | 0.035778169 | 0.035854992 |
| Current cue on shared prior-prefix support | 60 / 1,350 | 0.038710017 | 0.038803011 |
| Prior cue on that support | 60 / 1,350 | 0.038710017 | 0.038821478 |
| All issues, future landmark | 68 / 3,223 | 0.019006456 | 0.019028635 |
| All issues, landmark in preceding 30 s | 99 / 3,223 | 0.029920895 | 0.029747535 |

The primary gain was −0.000075200, with descriptive 95% interval [−0.000157433, −0.000007438]. Both models missed 60 cases at 0.5. The primary coefficient was positive in 18 of 20 folds. The 10 m rule gave 20 positive coefficients, and the 20 m rule gave 2. Brier loss worsened under all three rules. Individual resampling cannot address uncertain date overlap. The at-risk set is adjudicated retrospectively. Using all issues also gave no future forecast gain.

The depth clock resolves one-second blocks and the 15 m near-surface threshold provides no observation of breathing. An annotation-dependent first click remains susceptible to a boundary effect. The test does not distinguish prey changes from a tactic, establish causation or advance any translation stage. A new test needs continuous raw clicks and depth on new encounters with the acoustic onset and ascent adjudicated separately.

## Replay

Use Python 3.10+ and NumPy with the locally obtained [8ae26d8 release](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e/data). Set `OPENBLAS_NUM_THREADS=1` and pass the release's `data` directory. The replay checks the manifest and all used files against SHA-256. The independent check uses a scalar depth and exact-fraction click reconstruction and a separate SciPy optimizer.

```sh
python -I experiments/recheck-buzz-before-final-ascent/score.py --synthetic
python -I experiments/recheck-buzz-before-final-ascent/score.py "$RELEASE_DATA"
python -I experiments/recheck-buzz-before-final-ascent/depth_audit.py "$RELEASE_DATA"
```

The [verification correction](decisions.md) records one exclusion found by the second implementation. The source is [S590Z and S601Z](../../SOURCES.md#s601z-dominica-movement), produced by Zaffina et al., the Dominica Sperm Whale Project, Project CETI and their field and annotation teams. CC BY 4.0 applies to the derived release. Input rows and click times are kept outside the repository.
