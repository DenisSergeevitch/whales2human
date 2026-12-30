# T-12 · Reply tempo after removing a local linear trend

**The paired test lacked coverage.** Of 165 reconstructed [T-12](https://github.com/DenisSergeevitch/whales2human/pull/12) windows, 62 met the new timing rules. Only three dates supplied at least five windows each, against the required five dates. In the broader comparison, the more recent cue beat its same-role stale control on 360 of 586 windows. Giving dates equal weight, it won 59.36% against the planned 60% gate and 65.35% on average when cue changes were shuffled within dates in a post hoc check. The cue correction raised absolute error from 0.25214 to 0.25773 over the recipient’s earlier pace line. The broader rule also supported a directional link in 32.5% of simulated curved-drift runs without following, against a limit of 5%.

@SeiOkami with OpenAI Codex · 2026-12-26 · [Frozen plan](plan.md) · [S01](../../SOURCES.md#s01-dominica-dialogues). Both panels reuse used dates. T-12 had compared two fitted duration models. [T-269](https://github.com/DenisSergeevitch/whales2human/pull/269) found that recent shared tempo absorbed most of the gain. We used median inter-click intervals and subtracted the same local pace trend from both cue candidates. In the paired reconstruction the focal role’s preceding and following codas define that trend. The focal response’s tempo enters only through scoring. Its marked end helps decide eligibility. The following coda and future cue make this a retrospective test. The broader comparison extrapolates from earlier recipient marks and uses a prior same-role cue as its control.

## Observed windows

Lower error is better. All losses are equal-date mean absolute error in log median ICI. The frozen reference tail flips the contrast between candidate and control at the date level. Repeated animals and asymmetric recording selection can limit that reference. For the broader comparison, the post hoc controls below show that the contrast can favor the candidate without its observed cue change.

| Comparison | Windows / dates | Candidate wins, equal date | Pace line | Candidate | Control | Date sign-flip tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Paired retrospective, descriptive | 62 / 12 | 37.04% | 0.10363 | 0.11665 | 0.10625 | 0.9414 |
| Paired onset-buffer sensitivity, descriptive | 67 / 12 | 34.29% | 0.09865 | 0.11311 | 0.09940 | 0.9922 |
| Paired, all five marks same click count, descriptive | 25 / 7 | 39.29% | 0.03416 | 0.03856 | 0.04315 | 0.8281 |
| Broader, earlier-context comparison | 586 / 13 | 59.36% | 0.25214 | 0.25773 | 0.26706 | 0.0020 |

The paired results had 26 wins and 36 losses, with no ties. The largest date supplied 27/62 windows. Dropping it gave a descriptive win rate of 36.36%. Dropping each date in turn gave 31.31% to 40.40%. The 103 additional exclusions from the T-12 roster were 92 overlaps with an adjacent wearer mark, eight failing the 100 ms buffer and three outside the ten-second gate. The buffer sensitivity recovered five windows and still had three qualifying dates. The same-count subset pools rhythms of the same click count.

The larger panel reconstructed all 722 parent [T-269 windows](https://github.com/DenisSergeevitch/whales2human/pull/3026) in the two used panels. Of these, 123 lacked the extra B history or stale cue, four had tied onsets, two had invalid additional history and seven had disputed wearer credits. The largest date supplied 288/586 windows. Dropping individual dates gave candidate win rates of 58.20% to 60.61%. Omitting the largest date gave 59.19%. The earlier seven dates gave 64.34% and the later six 53.56%, with the unadjusted pace line beating the cue adjustment in each panel. On the largest date the recent cue beat the stale cue in 177/288 windows and raised mean error from 0.30981 to 0.31236 over the pace line, an example of why the stale control alone is insufficient. There were no ties.

## Post hoc broad-panel controls

[@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3995#issuecomment-8122355739) identified that the same recipient pace slope enters both the target residual and the cue correction. The slope is multiplied by a positive elapsed time and subtracted in both places. Under the mirrored comparison the candidate wins when the residual and correction have the same sign, up to the tie tolerance. Slope error can therefore align their signs even with an unrelated cue change, which offers a mechanism for false support in the drift simulations.

| Cue change and recipient baseline | Candidate wins, equal date | Baseline error | Candidate error |
| --- | ---: | ---: | ---: |
| Observed cue change, pace line (frozen) | 59.36% | 0.25214 | 0.25773 |
| Within-date shuffled cue change, pace line | 65.35% (middle 95% of shuffles 59.25–71.22%) | | |
| Zero raw cue change, pace line | 71.29% | | |
| Observed cue change, last recipient tempo | 49.93% (301 wins, 285 losses) | 0.22462 | 0.23945 |

The offline replay uses the same 586 windows. In each of 10,000 draws (Python random seed `3995`), it permutes the raw log tempo differences between the recent and stale cues within each date. The target and pace history, times and slope correction stay fixed in each window. The middle 95% describes the permutation distribution conditional on this roster. In the zero-cue check the slope term still enters the correction. In the last-tempo check the baseline is the most recent B log tempo and the correction is one quarter of A’s observed raw log tempo difference. The last-tempo baseline beat the pace line on 11 of 13 dates.

50% is an inappropriate chance benchmark for the broad win rate. The frozen sign-flip tail of 0.0020 describes the nominal symmetry reference and provides no evidence for the cue against these controls. These checks were chosen after scoring and address the broader roster only. The shuffle breaks cue-to-window alignment, including local serial structure across windows. It diagnoses the shared slope without providing a calibrated biological null. The paired coverage limit and the frozen simulation results still apply.

## Calibration on fixed observed rosters

Each count is out of 1,000 simulations. Both comparisons reuse the same simulated value wherever the same source row recurs. The co-varying nulls leave the marked starts, durations, roles and eligibility fixed. Wilson intervals describe simulation variability conditional on that geometry and generator.

| Broader scenario | All dates, support count and Wilson 95% | Without largest date, support count and Wilson 95% |
| --- | ---: | ---: |
| Common affine drift and role noise | 261, 23.5–28.9% | 275, 24.8–30.3% |
| Common curved drift and role noise | 325, 29.7–35.5% | 328, 30.0–35.8% |
| Curved drift with earlier following plant | 544, 51.3–57.5% | 533, 50.2–56.4% |

The first two scenarios exceed the 50/1,000 limit for false support. The positive plant falls below the required 800/1,000 recovery. The paired coverage gate prevented support on all 1,000 runs in every scenario, including the positive, reverse and reciprocal plants, both with and without the largest date. This is a coverage limit. It gives no estimate of sensitivity on a supported paired roster.

The broad rule failed to improve on earlier pace and failed calibration. The paired directional estimate remains unresolved. Shared context and retrospective annotation remain plausible. The table cannot establish direct sound arrival, attention, complete participation, independent encounters or a recipient’s own movements. The next informative test needs more independently attributed two-role exchanges with verified arrival and enough paired windows, plus calibration that controls false support before scoring a new set.

## Replay

Use Python 3.11 or later and the pinned [dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Sharma et al., Project CETI, Gero and the Dominica Sperm Whale Project supplied the data and annotations. The matching [Zenodo release](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. Separate table terms at the pinned GitHub revision are unclear. Supply writable private storage for any cases file. The first command replays the conditional simulation with its fixed seed. The second independently rebuilds the rosters, compares every exclusion and scored window, and reconstructs observed errors and date sign flips. The third runs the post hoc broad-panel controls. All commands run offline from a full checkout.

```sh
python -I -X utf8 experiments/recheck-reply-tempo-detrended-mirror/score.py DATA/sperm-whale-dialogues.csv --cases PRIVATE/cases.json
python -I -X utf8 experiments/recheck-reply-tempo-detrended-mirror/check.py DATA/sperm-whale-dialogues.csv --cases PRIVATE/cases.json
python -I -X utf8 experiments/recheck-reply-tempo-detrended-mirror/score.py DATA/sperm-whale-dialogues.csv --broad-audit
```
