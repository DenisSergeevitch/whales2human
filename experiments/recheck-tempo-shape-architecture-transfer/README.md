# The uneven coda comparison ran out of shared forms

## Post hoc review of contrast depth

[The review](https://github.com/DenisSergeevitch/whales2human/pull/3942#issuecomment-8121892538) noted that the five-click form with long positions 1 and 2 can contain different contrast magnitudes. The [separately committed rule](contrast-plan.md) adds a fixed log-contrast bin to each original form key. The bin width is log(1.5), anchored at zero. It retains the original eight-date, 100-coda minimum and date weights.

For this nearest form, Dominica had 3,489 codas across 48 dates and Pacific had 85 across seven. In bins −1, 0, 1 and 2, Dominica had 0, 15, 3,433 and 41 codas, respectively, versus 22, 50, 13 and 0 in the Pacific. The median cell log contrast in bin 1 was .653 in Dominica and .527 in the Pacific, with date-weighted Pearson scores +.426 and −.721. The Pacific bin 1 contains only one date. In bin 0 the respective medians were .356 and .227, with one and four dates. No refined bin qualified across the catalogues, so the composition and residual remain unavailable. The finer key cannot establish an explanation. Both contrast and score use the same gaps, and results depend on bin boundaries.

Before splitting, the nearest form's date-weighted Pearson scores were +.421 and −.513, with median cell log contrasts .653 and .221 respectively. Both implementations recovered the same counts and scores.

Replay with the pinned Pacific and Dominica CSVs in that order. The independent command reconstructs the bins and weighted scores separately. The outputs agreed within 1e-9.

    python -B -I -X utf8 experiments/recheck-tempo-shape-architecture-transfer/contrast.py INPUT/pacific_coda_data.csv INPUT/DominicaCodas.csv
    python -B -I -X utf8 experiments/recheck-tempo-shape-architecture-transfer/check-contrast.py INPUT/pacific_coda_data.csv INPUT/DominicaCodas.csv

2026-12-26 · @SeiOkami with Codex · [Frozen plan](plan.md)

The positive tempo–rhythm association off Dominica and the negative association in the Pacific are both visible in the reused catalogues. No uneven form met the registered minimum of eight dates and 100 codas in each ocean. The closest had 48 dates and 3,489 codas in Dominica and seven dates and 85 codas in the Pacific. The difference could reflect which forms were recorded or a difference within comparable forms. The registered comparison cannot distinguish those explanations.

## Full catalogues and common support

| Comparison | Full Pearson S01 minus other | Supported forms | Share of S01 / other weight | Pearson difference on support |
| --- | ---: | ---: | ---: | ---: |
| Pacific, uneven (primary) | +.607 | 0 | 0% / 0% | Unavailable |
| Pacific, all forms | +.374 | 1 | 3.54% / 3.93% | +.190 (95% date bootstrap −.030 to +.394) |
| Clean Mediterranean, uneven | +.402 | 0 | 0% / 0% | Unavailable |
| Clean Mediterranean, all forms | +.252 | 0 | 0% / 0% | Unavailable |

Full means include locally classifiable forms. Restricting the broad Pacific comparison to the single supported form changes the gap by −.184. It is an even five-click form with longer gaps at positions 2 and 4, with 226 codas on nine Dominica dates and 623 on eleven Pacific dates. Composition contributes zero within this one-form comparison by construction. The same-form Spearman residual is +.209 (95% date bootstrap −.111 to +.461). The largest single-date omission moves the Pearson residual to +.262. This check leaves the uneven-form estimate open.

The legacy rank comparison reproduced [T-2673](../../theories/failed/residual-profile-tempo-coupling.md) at +.1630 in S01 (3,931 codas on 55 dates), −.3213 in S02 (4,538 on 90 dates) and −.1946 in clean S782M (2,261 on 52 dates). The common-form method uses references from other dates and retains 6,507, 11,097 and 2,563 codas respectively across both rhythm classes. The main eligibility losses beyond the old date inventory and cell size gates were 120, 1,131 and 219 codas with unavailable templates. The scorer reports all row dispositions and form-coverage counts.

## Which gaps contribute in Dominica?

Across 3,489 1+1+3 codas on 48 dates, the gap between mean opening and mean closing intervals accounts for the positive tempo–spread score. Its linear contribution is +.504, above +.358 at the upper end of 499 independent-column shuffles of the same cells. The remaining contributions are −.037 from the squared contrast deviation and −.031 from variation within the two blocks. They sum to a Pearson correlation of +.437. The total exceeds the shuffled upper bound of +.268. The independent recalibration gives the same upper bound to three decimal places (+.358). Leaving out one Dominica date at a time gives linear contributions from +.482 to +.528. Across the other S01 types, the total is −.141 and the linear component is −.070. This directly measures the timing contribution proposed after [T-2631](../../theories/current/cross-ocean-gap-elasticity.md). A catalogue label can depend on the same timing marks, and the available columns cannot distinguish why the timing contrasts differ.

## Reproduce

Use Python 3.10 or later and NumPy, with the exact external CSV versions in the plan. Source credit goes to Sharma, Gero, their coauthors and the Dominica Sperm Whale Project and Project CETI for [S01](../../SOURCES.md#s01-dominica-dialogues), Hersh and colleagues and the Pacific field teams for [S02](../../SOURCES.md#s02-pacific-codas), and Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis, Rendell and the Balearic and Hellenic teams for [S782M](../../SOURCES.md#s782m-mediterranean-dialects). The S782M release lists CC BY-SA 4.0 and separate table terms are unclear for S01 and S02. The scripts publish aggregate results and use no network. Only the optional local cases ledger contains row positions and date membership.

    python -I -X utf8 experiments/recheck-tempo-shape-architecture-transfer/score.py INPUT/pacific_coda_data.csv INPUT/DominicaCodas.csv INPUT/S782M.csv --cases OUTPUT/cases.json
    python -I -X utf8 experiments/recheck-tempo-shape-architecture-transfer/check.py INPUT/pacific_coda_data.csv INPUT/DominicaCodas.csv INPUT/S782M.csv --cases OUTPUT/cases.json

The independent checker reconstructs the date inventory, row exclusions, templates, weights, two score definitions, and both additive comparisons. It shares NumPy log-gap arithmetic for legacy rank ties and reimplements the scores, timing contributions and composition algebra separately. It should report zero supported uneven forms, one supported all-form Pacific comparison and matching cell scores. Scoring followed the frozen commit locally and preceded any public draft. All three sets are reused. The measurements describe marked timing within a coda and establish no new transfer across oceans.
