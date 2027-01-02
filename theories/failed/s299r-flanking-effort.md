# T-3121 · Search effort before and after a completed feeding buzz

**Prediction unsupported.** At the onset of a recorded regular search train (RC), adding whether the immediately preceding event was a feeding BUZZ worsened the effort forecast on 304 matched pairs from 12 reused S299R dates. Mean held-day MSE rose from 0.255209 to 0.256798 on log RMS overall dynamic body acceleration (ODBA). Mean relative improvement across dates was −0.477% (95% day bootstrap interval −1.113% to +0.113%, 5 of 12 dates improved).

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) the forecast gains 1.35% on 260 pairs in place of losing 0.48% on 304, and the frozen rule gives `INCONCLUSIVE`. In 8 of 20 copies that lack as many trains drawn by lot it does so too, and in 11 of 20 more that keep the doubtful ones. The raw difference D below changes more: +0.041 (−0.053 to +0.131) in place of +0.291 (+0.078 to +0.515). In the first 20 copies it stays between +0.061 and +0.378, in the others between +0.131 and +0.394 ([T-5512](../../experiments/norway-trains/README.md)).

@SeiOkami with OpenAI Codex · [#3121](https://github.com/DenisSergeevitch/whales2human/pull/3121) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/05eee0377dec347337f2510e77a22d20b6def480/experiments/recheck-s299r-flanking-effort/plan.md)

## What changed from T-2926

[T-2926](https://github.com/DenisSergeevitch/whales2human/pull/2926) found a −0.199% effort forecast gain using predictors that included whole-target-train summaries. Here each RC–BUZZ–RC sequence was paired with an RC–RC–RC sequence on the same tag, within fixed bounds for local time, depth and elapsed time between effort measurements. The onset-only baseline had the first RC's effort and completed motion, completed train lengths and gaps, and the target RC's opening depth and pitch. Adding the completed middle label gave a mean cue coefficient of −0.0783 log units across training folds. Successive trains can share observations across pairs, so the inference uses dates rather than individual pairs.

| Forecast cohort | Pairs | Dates | Baseline MSE | With cue MSE | Mean day gain (95% day bootstrap) | Dates improved |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Primary | 304 | 12 | 0.255209 | 0.256798 | −0.477% (−1.113%, +0.113%) | 5 |
| Without largest date, refitted | 231 | 11 | 0.252552 | 0.253122 | −0.354% (−0.806%, +0.079%) | 5 |
| Complete preceding history | 145 | 12 | 0.237083 | 0.238730 | −0.697% (−1.225%, −0.220%) | 1 |

The unadjusted post-minus-pre effort difference relative to matched controls, D, averaged +0.291 log units (+0.078 to +0.515) over all pairs, and +0.309 when the largest day was omitted. This describes a raw difference within the matched set. The out-of-day forecast also conditions on the preceding effort and other available state.

On 145 pairs where both sequences had a further preceding RC, D was +0.114 (−0.194 to +0.402). The analogous comparison before the middle event, E, was −0.073 (−0.293 to +0.129). Their difference was +0.187 (−0.149 to +0.511), or +0.170 (−0.191 to +0.530) without the largest day. The anticipation test leaves temporal specificity unresolved. It does not establish that the change was already present before the buzz or that a new change began at it.

## Coverage and counterexamples

The pinned [S299R](../../SOURCES.md#s299r-regular-search-trains) supplement of Isojunno et al. and the 3S crews supplied 9,391 rows for the 15 already studied tags. Reconstruction collapsed 27 exact repeats, kept 12 conflicting starts as adjacency barriers, and found no rows with unplaceable start times in these tags. There were 3,944 pre-cut RC starts with at least two predecessor positions. Of those, 6 met an ambiguous predecessor, 839 had a different label pattern, 27 failed the exposure-window or duration criterion, 464 failed a gap bound, and 255 failed effort or motion availability. The remaining 711 buzz-centered and 1,642 control opportunities yielded 304 same-tag pairs across 13 of the 15 tags. There were 407 unmatched buzz opportunities and 1,338 unmatched controls. Matched differences ranged from 18.14 to 1,755.50 seconds in local onset time, 0.13 to 96.77 metres in target onset depth, and 0.20 to 59.90 seconds in elapsed time from the initial RC end. Complete earlier coverage was available for 145 of 304 pairs. The cue worsened absolute error on 334 of 608 matched target rows.

| Date group | Eligible buzz / control | Pairs | Complete-history pairs | Baseline / cue MSE | Relative gain | Worse rows | D | D − E on complete pairs |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| sw16_126 | 16 / 146 | 16 | 9 | 0.291159 / 0.289792 | +0.470% | 15 | +0.998 | +1.078 |
| sw16_130 | 35 / 73 | 10 | 4 | 0.429810 / 0.430887 | −0.250% | 13 | +0.525 | +0.845 |
| sw16_131 | 35 / 254 | 26 | 22 | 0.334224 / 0.333569 | +0.196% | 24 | +0.536 | +0.687 |
| sw16_134 | 41 / 72 | 4 | 1 | 0.467683 / 0.476695 | −1.927% | 6 | +0.613 | −0.156 |
| sw16_135 | 48 / 136 | 23 | 15 | 0.286516 / 0.293586 | −2.468% | 29 | +0.269 | −0.025 |
| sw16_136 | 35 / 82 | 14 | 7 | 0.168095 / 0.167403 | +0.412% | 20 | +0.711 | +0.770 |
| sw17_180 | 28 / 53 | 4 | 3 | 0.131763 / 0.130147 | +1.226% | 4 | −0.267 | −0.020 |
| sw17_182 | 73 / 115 | 14 | 4 | 0.352572 / 0.355428 | −0.810% | 15 | −0.035 | −1.066 |
| sw17_184 | 32 / 115 | 24 | 14 | 0.169953 / 0.169208 | +0.439% | 21 | −0.278 | −0.365 |
| sw17_186 | 179 / 399 | 73 | 29 | 0.270488 / 0.272944 | −0.908% | 80 | +0.098 | +0.379 |
| sw17_188 | 76 / 58 | 34 | 13 | 0.079583 / 0.081017 | −1.802% | 37 | +0.302 | +0.291 |
| sw17_191 | 113 / 139 | 62 | 24 | 0.080660 / 0.080904 | −0.303% | 70 | +0.021 | −0.174 |

## Replay

Use the [original supplement](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv) outside the repository, SHA-256 6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d. No separate data license was identified. Run the following from the repository root with Python 3.11 and NumPy 1.26.

```sh
python -I experiments/recheck-s299r-flanking-effort/score.py PATH_TO_SUPPLEMENT_DATA_CSV
python -I experiments/recheck-s299r-flanking-effort/check.py PATH_TO_SUPPLEMENT_DATA_CSV
```

The first command emits aggregate JSON. For a local case audit it can write target locators and forecast errors with the optional --private-cases path outside the public repository. The second program uses SQL chronological joins and matching followed by a standard-library ridge implementation. It agreed on 304 pair identities, 12 dates, 46 held-day comparisons and the matched contrasts within 1e-8. No rules changed after scoring.

This exploratory result is conditional on a recorded resumption of regular clicks, valid ODBA and a same-tag match. The strongest competing explanation is persistent or changing prey-patch state before and after the middle event. The source provides train summaries and cannot resolve the timing of movement inside the trains or the gap between them. A decisive next test would align continuous sound and high-rate motion to the end of a buzz on new encounters, measure the pre-buzz trajectory, and test change during the intervening gap and at search resumption against matched pre-existing trajectories. There is no claim about a listener.
