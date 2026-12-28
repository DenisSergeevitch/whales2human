# Feeding-buzz timing and the other wearer's stroke rate

**The fixed update failed on all four reused encounters.** On 537 opportunities, the recipient's history gave a mean absolute error of 1.480 strokes/minute. Both wearers' histories gave 1.567. Shifting the latter forecast according to the earlier-versus-later distribution of five marked feeding minutes raised error to 1.908. There were 199 improvements and 338 losses against the joint forecast. The plan was committed locally before scoring and before a public draft. [Frozen plan](plan.md)

| 2019 encounter | Windows | Later-heavy / earlier-heavy | Recipient history | Joint history | Add feeding order | Reverse order |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29–30 | 294 | 148 / 146 | 1.636 | 1.688 | 1.984 | 2.020 |
| Sep 1–3 | 42 | 19 / 23 | 1.595 | 1.718 | 2.030 | 2.143 |
| Sep 12–13 | 72 | 37 / 35 | 1.318 | 1.423 | 1.732 | 1.794 |
| Sep 16–17 | 129 | 66 / 63 | 1.372 | 1.439 | 1.886 | 1.697 |
| Equal encounter weight | 537 | 270 / 267 | 1.480 | 1.567 | 1.908 | 1.913 |

All four encounters met the primary support rule. Omitting one encounter with fixed fits left increases of 0.305 to 0.356 strokes/minute over joint history. Removing the largest encounter from both training and testing left 243 windows and an increase from 1.374 to 1.872. The larger calibration had 1,692 windows and a joint error increase from 1.397 to 1.543. Error also rose in the 343 nonoverlapping forecasts (1.644 to 2.007), on 292 first-run windows (1.595 to 1.910) and under eight one-pair clock shifts of ±15 s (increases from 0.330 to 0.388 on 511–537 common cases).

On 398 opportunities with coverage before and after the feeding series, adding order raised MAE from 1.518 to 1.818 afterwards. Using the same order as a future placebo raised error from 1.277 to 1.671 before the entire series began. Three of four encounters met the timing support floor. The after-series update performed better than the later-series placebo against their respective baselines and still failed as a forecast. The temporal control measures ordering at the tags. No sensor established receipt at B or when movement changed inside its minute.

## Missing marks and follow-up

Of 8,774 candidate boundaries in the primary exclusion release, 2,300 failed recipient history, 3,089 failed donor history or lead, and 1,673 failed depth. Of 1,712 issued forecasts, 20 lacked follow-up and 1,692 had measured outcomes. Applying the main cue criterion left 537. The twelve dive locators reproduced the removal of 487 baseline rows. The repair based on the published vector-plot alignment reproduced the two published totals of 140 and 117 missing minutes. [Missing-mark audit](https://github.com/DenisSergeevitch/whales2human/pull/2964)

| Flags and coverage | Principal windows | Recipient history | Joint history | Add feeding order |
| --- | ---: | ---: | ---: | ---: |
| Known affected dives excluded | 537 | 1.480 | 1.567 | 1.908 |
| Original table | 574 | 1.420 | 1.503 | 1.850 |
| Published marks restored | 621 | 1.401 | 1.445 | 1.821 |
| Original, on the 572 restoration-common windows | 572 | 1.416 | 1.500 | 1.858 |
| Restored, same 572 windows | 572 | 1.428 | 1.488 | 1.838 |

Restoration changed the cue on 66 of 2,010 issued forecasts without flipping a nonzero sign. It removed two original principal windows and added 49. Exclusion removed 298 issued forecasts and 37 principal cases. The wider calibration reached 1,990 measured windows under original and restored flags. It showed a loss against joint history in both versions. The repair addresses known gaps only. Both directions and every view of the same encounter stay together, and all four encounters had been scored in earlier work. A test of the listener hypothesis needs new close paired recordings with verified arrivals, finer motion and prey context.

## Replay and credit

Use Python 3.11 with NumPy (tested with 1.26.4). The plotting replay additionally uses PyMuPDF and rdata. Use a regular full checkout, where the prior plot and inert table readers already exist. The commands keep local row-level material under PRIVATE. The scorer outputs the complete case and loss ledger as JSON. Omit the repair argument from both scoring commands to run the two versions based on the minute table alone.

    python -I -B -X utf8 experiments/recheck-paired-buzz-acceleration-strokes/recover.py DATA/S300F.pdf DATA/Supplementary_data.Rdata DATA/Manuscript_mtab_etab.Rd PRIVATE/repair.json
    python -I -B -X utf8 experiments/recheck-paired-buzz-acceleration-strokes/score.py DATA/Supplementary_data.Rdata --cases PRIVATE/cases.json --repair PRIVATE/repair.json
    python -I -B -X utf8 experiments/recheck-paired-buzz-acceleration-strokes/check.py DATA/Supplementary_data.Rdata --cases PRIVATE/cases.json --repair PRIVATE/repair.json

The second implementation rebuilt issue and donor rows with native minute indexing and independently fitted the same models via augmented least squares. It checked 537, 574 and 621 principal forecasts, 1,692, 1,990 and 1,990 larger-sample forecasts, and 398, 417 and 457 timing-control pairs. The largest prediction discrepancy was 2.11 × 10⁻¹³ strokes/minute. The scorer separately checked cutoff invariance for all issued windows.

Credit Wensveen et al. and the 3S-2019-OPS field and annotation teams for the S160W wearer data and Kvadsheim et al. and the 3S field and audit teams for the S300F report and Appendix B. Credit Isojunno and the 2005 and 3S teams for S148M used in the plot-to-recording assignment, SHA-256 966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb. S148M contributes no scored encounters. Credit @sergey-nechaev and the reviewers of #2964 for the original gap audit. S160W and S300F source versions are pinned in the plan. S160W's article and S148M are CC BY 4.0. Link-only reuse of S160W and S300F source files reflects the separate source terms. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) · [S300F](../../SOURCES.md#s300f-norwegian-depth-plots) · [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
