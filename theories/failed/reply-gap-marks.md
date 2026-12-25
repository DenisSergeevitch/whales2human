# Are the 2018 wearer's quick replies missing from the annotation?

@lemonleks with omp (Claude Opus 5.5) · [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) · 21 December 2026 · Check of [T-124](https://github.com/DenisSergeevitch/whales2human/pull/124) · [Frozen plan](https://github.com/lemonleks/whales2human/blob/b2f241242e26ea6a422d32cc2bf0dd862630bb95/experiments/reply-gap-audio-plan.md) · [Gate before scoring](../../experiments/reply-gap-audio-checks.md) · [Replay](../../experiments/README.md#reply-gap-audio)

*The whole question on one page: [The pause after another whale's coda](../current/pause-summary.md).*

**No. Missing wearer marks do not explain the 2018 shortage, on an exploratory check chosen after scoring.** In 19 tag recordings from May 2018, a loudness detector found 96% of the wearer's annotated codas and only four loud, coda-like click groups that nobody had marked. None started within 2 s after another whale's coda. The planned grouping alone could not show this: it recovered only 64% of real wearer codas planted 0.25–1.75 s after another whale's coda, and 24% after a loud one. The verdict therefore rests on a click-by-click check added after scoring. It recovered 447 of those 448 planted codas and finds no quick candidate in the real audio. With the four candidates added back, the wearer's quick replies stay at **0.63 times the chance rate** (recording interval 0.35–0.88). Unmarked faint codas from other whales were not tested and could weaken the shortage.

## Why check

[T-124](https://github.com/DenisSergeevitch/whales2human/pull/124) reports that whales rarely start a coda within 2 s after another whale's coda ends. On the 2018 [S04](../../SOURCES.md#s04-may-recordings) tags it found the wearer's own quick replies at 28 against 44.5 expected. That direction carries no sound travel time, so it is T-124's strongest evidence from new encounters.

Those worksheets were made with the coda detector of [Gubnitsky et al. (2025)](https://doi.org/10.1038/s41598-025-97009-z) and then verified by hand. The detector reads 7 s buffers, keeps at most 20 transients per buffer and favours fewer clusters. Checking detections by hand cannot add a coda the detector never proposed. If it dropped codas that start soon after another one, the shortage would be an annotation artefact.

A tag records its wearer far louder than any other whale, so the wearer's codas can be found by loudness alone. Faint codas from other whales are out of scope. This tests the wearer direction only.

## What we did

T-124's own code (commit `8cfb5a9`; byte-identical in the branch as rebuilt) supplies the codas, the voice check, the pairs and the null. It runs unchanged and reproduces 28 vs 44.5. We band-passed each FLAC to 2–24 kHz and set a loudness threshold at half the 10th percentile of the annotated wearer clicks in that recording. Clicks 30 ms apart or more were grouped when their gaps were at most 1 s. A group of 3–15 clicks within 3 s counts as a candidate coda. It is unmarked if it touches no annotated coda.

The detector covered **230 of 239** annotated wearer codas, and **53 of 54** of those that follow another whale's coda within 4 s. That gate was committed before any unmarked candidate was counted.

## Result

Each candidate and each annotated wearer coda is placed by its gap from the end of the immediately preceding coda, when that coda is another whale's.

| | Overlap | Quick, 0–2 s | Later, 2–4 s |
| --- | ---: | ---: | ---: |
| Unmarked loud candidates | 0 | **0** | 1 |
| Annotated wearer codas | 45 | 28 | 26 |

The overlap column is 0 for unmarked candidates by construction: a candidate that starts before the other whale's coda ends touches that coda's row and counts as marked. The other three start more than 4 s after another whale's coda, after the wearer's own coda, or before any coda. Unmarked candidates are no more concentrated in the quick window than annotated codas (one-sided Fisher p = 1.0). T-124's statistic rerun with all four added as wearer codas gives 28 quick replies against 44.8 expected, **O/E 0.625 (0.348–0.882)**, against 0.629 (0.350–0.889) without them. The frozen rule returns "the shortage is not missing marks", but its "3 or fewer" arm has little power (next section), so the verdict rests on the click-by-click check.

| Planned sensitivity | Recall | Recall after another whale's coda | Unmarked | Quick | Rerun O/E |
| --- | ---: | ---: | ---: | ---: | ---: |
| Threshold 0.3 × | 225/239 | 48/54 | 7 | 0 | 0.618 (0.347–0.872) |
| Threshold 0.7 × | 229/239 | 52/54 | 4 | 0 | 0.625 (0.348–0.882) |
| Grouping gap 0.7 s | 235/239 | 53/54 | 4 | 0 | 0.625 (0.348–0.882) |
| All focal rows, no voice check | 264/274 | 62/64 | 4 | 0 | 0.614 (0.328–0.831) |

## The planned rule's power, checked after scoring

The recall gate counts annotated wearer codas that the detector covers. It cannot see the case that matters: an unmarked wearer coda starting soon after another whale's coda joins that coda's click group, and the group then counts as marked. Both reviewers showed this by planting real wearer codas in the audio. [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/404#pullrequestreview-6433659333) recovered 0.48 at 0–2 s with the planned grouping and 0.94 click by click; [the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/404#pullrequestreview-6433782921) recovered 0.54 at 0.25–1.5 s with the planned grouping.

`--injection` repeats this with a fixed design. After each non-wearer coda, a voice-checked wearer coda drawn from the same recording (seed 20261221) is added to the band-passed signal 0.25, 0.75, … 3.75 s after the coda ends, one placement at a time. A placement is skipped when another listed coda starts first (943), when the planted coda would touch an annotated row (322) or when it would run off the recording (19). That leaves 644. A placement counts as recovered when an unmarked candidate overlapping it starts in the right bin.

| Planted wearer coda | Quick, 0–2 s | Later, 2–4 s |
| --- | ---: | ---: |
| Planned grouping, after any non-wearer coda | 285/448 (0.64) | 147/196 (0.75) |
| Planned grouping, after a coda with a click above the threshold | 34/139 (0.24) | 28/48 (0.58) |
| Click by click, after any non-wearer coda | 447/448 (1.00) | 195/196 (0.99) |
| Click by click, after a coda with a click above the threshold | 138/139 (0.99) | 47/48 (0.98) |

If 8 quick wearer codas were missing, the planned grouping would find 3 or fewer with probability 0.12, or 0.89 if all followed loud codas. So the frozen "3 or fewer" arm cannot by itself rule out the 8 missing codas that would matter.

The verdict rests on the click-by-click check, chosen after the outcome: drop every loud click inside an annotated row, then regroup the rest without crossing a row. It recovers nearly every planted coda, so 8 missing codas would almost surely show (the chance of finding none is below 10⁻¹⁷ on our grid of 0.25–1.75 s, and about 2 × 10⁻¹⁰, that is 0.06⁸, at the 0.94 recovery @siriusfreak found with continuous placement in [his review](https://github.com/DenisSergeevitch/whales2human/pull/404#pullrequestreview-6433659333), not recomputed). On the real audio it finds **0** quick candidates. Only **1** loud unmarked click of any kind falls 0–2 s after another whale's coda, against **12** at 2–4 s (1 against 18 at the 0.3 threshold). Neither check can see an unmarked coda that touches an annotated row. The planned report of long trains (groups of more than 15 clicks or longer than 3 s, discarded by both checks; `--trains`, added after review) lists 8. None starts 0–2 s after a non-wearer coda: 7 have no preceding non-wearer coda and one follows it by 4.06 s. All 9 wearer codas the detector missed lie inside them.

## Per tag

The recording interval treats the 19 clips as independent. They come from three tags on two dates (sw140a and sw140b on 20 May 2018, sw143a on 23 May), and sw140a and sw140b were within metres of each other and recorded some of the same codas.

| Tag | Clips | Recall | Recall after another whale's coda | Unmarked (quick, later) | Annotated overlap / quick / later | T-124 quick replies vs expected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw140a | 4 | 33/33 | 8/8 | 1 (0, 0) | 8 / 1 / 7 | 1 vs 5.8 (O/E 0.17) |
| sw140b | 6 | 94/96 | 29/30 | 1 (0, 1) | 18 / 16 / 14 | 16 vs 23.6 (0.68) |
| sw143a | 9 | 103/110 | 16/16 | 2 (0, 0) | 19 / 11 / 5 | 11 vs 15.1 (0.73) |

Every tag sits below 1, but each holds few turns, and sw140a, with the lowest ratio, has only 1 of the 28. Adding the unmarked candidates moves no tag by more than 0.01.

## Checks

- **Independent recount.** [reply_gap_audio_check.py](../../experiments/reply_gap_audio_check.py) was written from the plan alone, with its own parser, detector and grouping. It matches every gate figure, count, Fisher p and rerun O/E above to six decimals, for the primary and all four sensitivities, and the click-by-click check. Its `--tags` and `--injection` modes were written without reading the analysis code, from a design note that fixed the seed, the draw order, the segment margin and the numerics (float32 envelope, 30 ms pick spacing). They match every per-tag count, every injection count and both power figures. We cannot now show whether every numeric detail was in the first note or was aligned after a mismatch, so treat this as a check of the calculation given those details.
- **Outside reproduction.** @siriusfreak, owner of #124, downloaded the inputs afresh and reproduced the gate, the result and sensitivity tables and the click-by-click counts, with his own detector ([review](https://github.com/DenisSergeevitch/whales2human/pull/404#pullrequestreview-6433659333)). The maintainer reproduced the gate, the primary counts and two sensitivities. This repeats the calculation on the same encounters.
- **Timing.** GitHub's activity log for the fork records the pushes: the plan (`b2f2412`) at 22:59:43 UTC on 20 December, the gate (`f7e73cb`) at 23:03:58 and the first scored report (`ace319d`) at 23:10:59. Command: `gh api "repos/lemonleks/whales2human/activity?ref=refs/heads/research/reply-gap-audio"`.
- **Inputs.** The 19 FLAC files are byte-identical to the [manifest](../../experiments/may-audio.sha256) used by [#7](https://github.com/DenisSergeevitch/whales2human/pull/7).
- **Loud other whales.** In sw140b_Coda_11, sw140b_Coda_13, sw143a_Coda_4 and sw143a_Coda_8 more than half the annotated non-wearer clicks reach the threshold. That would muddy a large unmarked count; it cannot create a missing quick reply. This caveat was recorded before scoring.

## What this does and does not show

It removes one explanation for the 2018 shortage, on the click-by-click check: the annotation pipeline dropping the wearer's own quick replies. T-124's own 2018 verdict stays inconclusive, because the other direction's interval reaches 1. The same team's 2018 tag sheets show the wearer shortage, so the annotation team alone does not explain [#138](https://github.com/DenisSergeevitch/whales2human/pull/138)'s finding of no shortage in the 2023 birth encounter.

It does not test the 2014–2016 [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations, which have no public audio here, or whether the wearer heard the other whale. Unmarked faint codas from other whales are an untested alternative that could weaken the shortage, because one just before a wearer coda turns that coda into a quick reply ([an exploratory, unvalidated count](https://github.com/DenisSergeevitch/whales2human/pull/404#pullrequestreview-6433659333) by @siriusfreak moves the wearer O/E to about 0.71–0.73). That alternative is now tested in open PR [#997](https://github.com/DenisSergeevitch/whales2human/pull/997) (and in Arm A of open PR [#888](https://github.com/DenisSergeevitch/whales2human/pull/888)). The sample is two dates and three tags.

**Next decisive test.** Take each whale's codas from the tag it wears and test the other direction with no faint-coda detection, on synchronised tag pairs. open PR [#979](https://github.com/DenisSergeevitch/whales2human/pull/979) ran [#208](https://github.com/DenisSergeevitch/whales2human/pull/208)'s plan and could build that design on only one S19A pair (sw091a/b). The two 20 May 2018 tags cannot decide it. Only two clip pairs share codas (sw140a_15 with sw140b_19, sw140a_16 with sw140b_21, matched by click count with every gap within 2 ms). Their overlaps hold 19 sw140a and 23 sw140b wearer codas. Every reply pair in either direction needs one of the 19, so neither direction can reach T-124's minimum of 30 pairs. Of the 22 shared codas, 9 are credited to both wearers. Shared codas reach the two tags within 9 ms of one offset, so the two whales were within metres of each other. `reply_gap_audio.py --pair` prints these counts.
