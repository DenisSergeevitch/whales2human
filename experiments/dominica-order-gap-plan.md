# T02 · Which opening belongs in the forecast?

**Exploratory reconstruction.** The authors already know these outcomes. This protocol records a local analysis and subsequent diagnostics for public replay. Its publication cannot create a prospective test.

## Sequence of decisions

1. On 2026-12-21 the collaborators locked the local Cycle 2 rule before their label extraction. The historical plan SHA-256 is `b280c2ed16d666fb102a1424c0fe7618b1107f0b2fa9ebd7dba850133628b69c`. The S01 corpus had already been explored, including the six [F04 dates](../theories/failed/dive-state.md). The primary comparison pools no new independent sample.
2. After inspecting those results they chose the 5B donor diagnostic and three influential dates. The 2026-12-21 local diagnostic plan SHA-256 is `03c18ca94333026810e80cfe04954c1580aea068cf86909c4c68473a3d270034`. The 02:05:35 UTC addendum that day added a sorted donor before the diagnostic run, since sorting the immediate opening had worked better. Its SHA-256 is `94ecc1a5e69214f5965a32719c818949131cdb9070d21659cd022e08f31b18a7`. These hashes identify historical records, without establishing a public timestamp. This document is a reconstruction.
3. After both analyses came the W02 release checks and complete sw106a training exclusion. Keep the original selection and threshold. No diagnostic changes the decision.

## Cycle 2

At B's fourth mark, forecast a seventh mark in the same annotated coda. Compare different local roles A then B in the same recording. Hold B's three first gaps, prior history and onset lag fixed. The proposed cue is the chronological arrangement of A's first three gaps. Shared rhythm, tempo, tag quality or annotation conventions could explain apparent success.

Use [S01](../SOURCES.md#s01-dominica-dialogues) and the [date split](README.md#which-recordings-count). Use the most annotated tag per date with lexical tie breaking. Reject cross-tag role-1 disputes on corresponding prefix gaps within 2 ms. Take consecutive rows by onset within REC, breaking ties by source line for ordering and excluding tied onsets on that tag. Never bridge exclusions. Require four marks per role, each of the three gaps at least 15 ms, A4 strictly before B1 and onset lag in (0, 10] seconds. Reject competing prefix marks within 2 ms through B1 for A and through B4 for B. Missing history is flagged. Require a clean previous same-role opening in the same REC starting within 30 s and finished strictly before the relevant onset to use history or donors.

Fit log-gap logistic models with a free intercept and unit ridge on slopes. Fit all transformations on training dates only. Compare Base, Base plus sorted A and Base plus ordered A on all eligible rows, then train again on donor-matched rows including the unsorted donor and its rank-only control. Require donor/A opening span ratio in [2/3, 1.5], closest absolute log ratio then latest start. Use leave-one-date-out folds. Give each date equal weight. Also show pooled scores, natural log loss and descriptive paired t intervals.

**Decision.** Require Brier improvement of at least 0.003 for ordered A over each of Base and sorted A, both gains positive on every single-date deletion of the scored folds, and positive improvement over the earlier donor on matched folds. Failure of any part defeats this forecast. Check 0.005 for materiality only. Report seven development dates separately and retrain after removing 2015-03-02. No alternative subset rescues a failure.

## Subsequent diagnostics

On matched rows compare sorted earlier and immediate prefixes. Split the original difference into donor representation and timing/context contrasts. Remove 2015-04-01, 2015-04-07 and 2016-04-24 jointly in two ways, by refitting and by deleting only scored dates. Separately check suspected release at each available flag and 30 s earlier, plus all of 2014-04-16. Hold original recorder choices fixed. These sensitivity analyses and independent software checks reuse the same evidence. A new test needs separate encounters with independently assigned callers and reliable mark coverage.
