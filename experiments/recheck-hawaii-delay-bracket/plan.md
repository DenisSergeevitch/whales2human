# Does time weighting improve bracketed delay reconstruction off Hawaii?

25 December 2026 · @SeiOkami with OpenAI Codex · exploratory reconstruction

## Question and opportunity

[T-2936](https://github.com/DenisSergeevitch/whales2human/pull/2936) found 69/75 hits within .300 ms when interpolating between an earlier call B and a later call C, against 62/75 when holding B. The net hit gain came from queries where B was older than five seconds. Adding C and using time weights were bundled. Test whether time weighting lowers error when the comparison also has both measurements. The strongest competing account is that the additional anchor helps through averaging or local delay persistence. [T-2934](https://github.com/DenisSergeevitch/whales2human/pull/2934) used delay to select earlier calls and tested pulse spacing. [T-2940](https://github.com/DenisSergeevitch/whales2human/pull/2940) found receiver agreement but unstable pulse estimates for the selected two-path overlap.

The unit is one eligible catalogue run Q. The acoustic feature is the published spacing between pulses inside its clicks. The target is the catalogue far-minus-near inter-hydrophone delay of that run, a signed projection onto the towed array. The offline reconstruction is defined once C has ended and its catalogue measurements are available, with C beginning no more than 60 s after Q begins. Hold out only the delay cell of Q during reconstruction. The existing pulse estimates, flags and catalogue selection used array alignment. There is no independent observation of a caller, listener, source position or trajectory here.

## Population and fixed joins

Replay the [T-2936 plan and implementation](https://github.com/DenisSergeevitch/whales2human/tree/305cbbe9e0/experiments/bearing-from-voice) for membership. Join the zero-based row indices in the pulse table to the catalogue. Require catalogue likely at least 0.5, pulse quality at least 1.2 and a front-to-rear pulse-spacing difference at most 100 microseconds. Exclude flags double, endfire or echo. As in T-2936, round each pulse estimate, each delay and the absolute physical delay limit to the nearest integer microsecond and each start and end to the nearest 0.1 ms before testing differences, with ties to even. Compare within the same literal encounter. Group all continuations for reporting by field_encounter.

For each Q use other passing rows beginning within 60 s of Q's start, with absolute pulse-spacing difference at most 50 microseconds. B is the latest start among rows ending strictly before Q starts. A is the latest start among rows ending strictly before B starts and starting at least 1 s before B starts. For B and A break equal-start ties toward the larger index. C is the earliest start strictly after Q ends, with lower index first on ties. Abstain if any of B, A or C is missing, in that order. Keep A to reproduce the earlier bracket subset. No scored rule uses A's delay. Use non-overlap of listed runs only and do not infer continuity of acoustic coverage between them. Include turning and loose flags in the primary set.

All fields are previously used S08 material. 1706-41 (16 July), 1706-58 (19 July), 1706-77 (22 July), 1706-121 (31 July), 1706-168 (19 August), 1705-97 (4 September), 1706-285 (18 September) and 1705-264 (28 October), all in 2017. T-2686 used these fields for pulse-spacing work and T-2936 reported on the eligible subset. 19 July dominates the earlier primary comparison. Its overlap row 803 has a published bracket. Row 804 lacks B and remains excluded. The published interpolation and B-only outcomes were known when writing this plan. No new field is reserved. Shared rows, clocks and references are not independent observations.

## Scores and decision

Use the recorded onset times t and delays d. On each bracket compute w = (tQ − tB) / (tC − tB). Compare dB + w(dC − dB) to (dB + dC) / 2 and to the delay of the temporally nearer anchor, resolving equal onset distances toward B. These methods use the same B/C measurements and onset times. The midpoint intentionally ignores the times after selection. Also carry dB as the original baseline. Keep exact arithmetic for scoring and retain any physical-limit excess.

Per query take absolute error in microseconds. Within each field average paired error reductions (control minus interpolation). Then give all scoring fields equal weight. Support an exploratory time-weighting advantage only if both reductions are strictly positive overall and strictly positive after removing field 1706-58. Require at least three scoring fields and at least one case outside 1706-58 where interpolation and each respective control make different predictions. If support is missing because of coverage or all predictions coincide for a comparator outside July 19, call it unresolved under this design. With adequate coverage, a nonpositive contrast means the proposed advantage fails the planned test. No population-level exclusion follows.

Report pooled and per-field absolute mean and median errors, hits at or below 300 microseconds, errors over 1,000 microseconds, out-of-bound estimates, and wins, ties and losses on paired absolute error. Show the range across leave-one-field-out results, the separately planned removal of overlap row 803 without rematching, counts of distinct B/C pairs, and each eligible query's IDs and errors. Also report hits at or below 300 microseconds by the original B age split (at most five seconds versus older). This split and the 300 microsecond tolerance are diagnostics, not criteria to vary. Reproduce 371 clear rows, 174 missing B, 84 missing A, 38 further missing C and the 75 bracketed rows, with the 69 and 62 known hit totals, before interpreting the new comparisons. Treat discrepancies as replay errors until explained.

## Inputs and repeat checks

Read raw bytes from base 8f90e2d502a94403471a2b97830e937c86f29dc1 with git show. The following SHA-256 values are those pinned by T-2936.

| Repository input | SHA-256 |
| --- | --- |
| experiments/hawaii-codas.csv | 04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0 |
| experiments/hawaii-codas-encounters.csv | 5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66 |
| experiments/who-clicks/codas-voices.csv | 879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc |

Run the two planned standard-library implementations from the repository root. The second will reconstruct eligibility and scores from the same inputs by a separate method and check decisive counts and field contrasts.

```sh
python -I experiments/recheck-hawaii-delay-bracket/score.py 8f90e2d502a94403471a2b97830e937c86f29dc1
python -I experiments/recheck-hawaii-delay-bracket/check.py 8f90e2d502a94403471a2b97830e937c86f29dc1
```

[S08](../../SOURCES.md#s08-hawaiian-array) · NOAA Pacific Islands Fisheries Science Center (2022), [Hawaiian Islands Cetacean and Ecosystem Assessment Survey towed array data edited and annotated for DCLDE 2022](https://doi.org/10.25921/e12p-gj65). Follow archive attribution and reuse guidance. No separate recording licence assumed. Credit @yesetsissenov's T-1539 catalogue, @lemonleks' detector, @gulldan's T-2686 pulse measurements and @eugeneasib's T-2936 and T-2940. Publish only original summaries and error witnesses with public row locators. Independent synchronized localization and direct-path evidence are needed to evaluate source motion. This check uses the same observations and moves no translation-progress criterion.
