# Repair: cue and future focal return cross-export stability

**T-2937 follow-up VI, 25 December 2026. Verdict: negative prediction result remains; limited annotation reproducibility, not behavioral repair.** [Frozen protocol](repair-crosswalk-plan.md) committed at d4a3de35 before scoring. The question is whether a completed other-whale marked cue (known at anchor end +3 s) and the later focal mark defining parent eligibility survive annotation export changes. Parent 171 pairs, 13 dates; 151 had no completed marked nonfocal call and 20 had at least one; 146 repeated the source type. Contrast support and original acceptance gate fail.

## Input and eligibility

Reuse S19A (Assayag, Gero, Paradise, Diamant) and S01 (Sharma, Gero, Payne, Gruber, Rus, Torralba, Andreas; DSWP/CETI), exact CSV versions and retrieval instructions in [crosswalk report](opener-crosswalk.md). SHA-256 S19A `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, S01 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, parent result `3c21ea32b2cbbfa18e2d94b969161f7f5daad52e3ba01b702b56e48a2fc14065`. Parent clean-run pair digest `1c8b2df61590c2bbe71b51d30207156ce43734cef9971b66a1ae9af71223b47b`. Mutual full-ICI/clock shape matching; prior linked roles both present with no disagreement; fixed issue guard and 30 s return horizon; raw ordered scans stop at invalid/near/discordant row. No skip. Cue classification does not depend on later focal target; nonfinite group clock abstains. Compare only the retrospective parent cohort. S01 is a role/geometry crosswalk, not independent type annotation.

| View | Scoreable cue / parent | No-mark / marked among joint | Identical ordered mapped cue | Same focal target | Unresolved |
|---|---:|---:|---:|---:|---:|
| S19A raw same REC, ignore Bout | 171/171 | 151 / 20 | 171 | 171 | 0 |
| S19A raw same tag | 171/171 | 151 / 20 | 171 | 171 | 0 |
| S01 same REC (primary) | 162/171 | 143 / 19 | 162 | 162 | 9 |
| S01 same tag (diagnostic) | 162/171 | 143 / 19 | 162 | 162 | 9 |

No binary flip, count change, missing cue marker within a scoreable pair, target substitution or linked source-type repeat flip across jointly scoreable S01 cases. Only 100/162 scoreable cases have stricter prior same-REC role credit. All three tolerance values have 3,521 mutual links and identical case results. Nine unresolved: missing anchor link 4, prior role credit failed 4, invalid preissue row 1. One of 20 original positive cue cases unresolved, eight of 151 original zero cases unresolved. The 2016-04-12 singleton (anchor 3098, positive cue) and both 2016-05-12 cases are entirely unscored in S01; no imputation. Case and by-date diagnostics in JSON. No claim zero-mark windows have verified detection coverage.

## Frozen original predictions; alternate linked labels only

Equal-date two-class Brier gain = baseline loss minus added-feature loss (positive is improvement). No fitting or scoring alternative cue vectors. Matched and identical-cue subsets coincide; the original label and the alternate *linked S19A type* label agree on all 162.

| Cohort | n / dates | Baseline | Added | Absolute gain | Relative gain |
|---|---:|---:|---:|---:|---:|
| Parent | 171 / 13 | .325376 | .378187 | −.052811 | −16.23% |
| Joint linked type and same cue | 162 / 11 | .294591 | .300457 | −.005866 | −1.99% |
| Parent omit largest date | 131 / 12 | .337639 | .394693 | −.057054 | −16.90% |
| Joint omit largest date | 124 / 10 | .306119 | .312195 | −.006076 | −1.98% |

Subset selection substantially attenuates the loss; it does not reverse the sign. Exact fixed-prediction absolute gain bounds over nine flexible linked-type outcomes on original date weights: [−.055301, +.015876]; omit largest [−.059376, +.017356] (seven flexible). These are hypothetical binary completions, not measured error rates, confidence intervals, corrected labels, or retrained generalization estimates. Parent contrast gate still fails. No independent support for real-world repair: both CSVs share recorded encounters and possibly common omission/attribution errors, the cohort requires a future focal call, and no absence of a reply is acoustically confirmed. The next valid repair study must prospectively retain all observable issue windows, including no verified later focal return, verify detection/individual attribution, and test separately the timing and type of later returns in independent encounters.

## Reproduce

See [README](README.md) for commands, source provenance and runtime. Repeat primary JSON byte-identical; SHA-256 `64361a306281355eb92d5b52e970cc51a453aab0534a3789834232d049e7d3a8`. Independent SQL raw-window/mutual-link query and direct ridge replay + scalar bound check: 2,052 view/case/tolerance checks, 2,358 numeric checks; maximum absolute discrepancy 5.59e−14. Checker SHA-256 `07f89157bc4f42f1ea822533d17f398f7f62af53fda546daea29e1f493341c9d`. Shared source parsers/parent feature arrays are not independently validated by this checker. No waveform reviewed; no raw sources redistributed; no external data request.
