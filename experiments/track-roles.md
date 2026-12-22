# Does a timing gain require picking the tagged whale?

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · 21 December 2026

**With the original training labels and clock fixed, the broader-band penalty beat the fine-only penalty on average for every allowed evaluation assignment.** This is a limit on the interpretation of one forecast. We can predict some of the association between delay and the next recorded role without consistently singling out the wearer at evaluation. This does not tell us who heard a call.

On seven reused dates, the improvement was **.010900 nats per occupied cell** using recorded roles. Its worst attainable value was **+.002916**. All 59 rapid transitions in sections with two eligible choices switched roles either way. In the sections with three choices, even the best contribution to that seven-date score was negative. With adverse evaluation choices, the overall sign can reverse after changing training labels or moving the clocks separately.

## What changes

Use [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment). A track is one local `Whale` number inside one tag and restored `REC`. A section with a wearer gets **one** number as B. All other numbers form A. The recorded choice is the number labelled focal, even on disputed rows for the initial encoding test. The separate credit check below excludes possible conflicts. If no wearer appears, leave everything A. These numbers need not follow individuals beyond a section.

Each marked coda start belongs to a right-closed 100 ms cell. Label an occupied cell A alone, B alone or mixed. Two A numbers together are still A alone. At each occupied cell's end forecast the delay and label of the next occupied cell through ten seconds. End the episode at a longer gap or section end. Keep the final issue, including a singleton, with a fourth outcome of no further mark in the episode. This is a property of the annotation. Under this convention a final issue survives the whole forecast horizon even at an uncertain boundary.

For example, the same three successive track numbers 2, 3, 1 can yield A, A, B with number 1 singled out, or B, A, A with number 2. The second forecast changes both its history and its answer. Rebuild all prefixes and all labels for every choice. Only the occupied clocks, issue weights and fitted coefficients stay fixed. The choice itself uses the completed section. It is a retrospective sensitivity check, never a caller forecast.

## A comparison using the same information

Both rules forecast a discrete delay hazard, then a mixed destination given arrival, then B given a pure destination. For each issue they agree on the chance of **each delay**, including no new mark, and the total chance of **each label**. Only the pairing of delay and label can improve.

1. Fit logistic models on the seven earlier dates. The fine delay bands end at .2, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 7 and 10 seconds. At each possible delay use its band as an outcome coordinate. No future time is given to the forecast. At a 200 ms grid use the same cuts and the available ticks in each band. Proximity features use nominal upper edges. Fit a smoothed intercept for mixed marks if either class has fewer than 20 examples.
2. Use recent roles, run length, smoothed B share, previous delay, counts over 2 and 10 seconds, times since each role, its last two gaps and proximity to repeating the latest gap. Include current role crossed with previous delay and with candidate delay. For both pure-label forecasts add the latest switch residual and symmetric summaries of the preceding two, with availability indicators and role interactions. A residual is the observed switch minus its initial predicted probability for a pure link. Estimate training residuals with the whole date omitted. Use all training dates for initial predictions at evaluation. See [the fit](track_fit.py) for cut points and missing states.
3. Penalize slopes by 5/2 times their squared norm in the summed negative log likelihood. The challenger adds current role crossed with three broad delays, through .5 s, then through 2 s, then later. Each added indicator is a sum of existing fine indicators. For a group of m fine effects β, minimizing Σ(βⱼ−γ)² + γ² over their shared coefficient γ gives Σβⱼ² − (Σβⱼ)²/(m+1). The broad columns change **shrinkage**. They add no observations or information. A fine level absent from training may inherit a shared effect.
4. For this prefix let wⱼ be shared probability mass on a pure destination in band j, pⱼ the baseline B probability given that destination, and zⱼ the challenger's logit. Solve Σwⱼ sigmoid(zⱼ+c) = Σwⱼ pⱼ by bisection. Use this single offset c across all bands. Forecast margins agree between models **within a designation**, and may change under another designation.
5. Score log probability of the observed outcome under the adjusted challenger minus that under baseline. Only a pure next cell can change the score. Average over **all** issues within each date and give the dates equal weight.

The [release plan](track-plan.md) records the prior search. An older switch-order comparison lost in the separate May check. This is a selected comparison from a wider search over other predictors, assignment weights, ranks and many groupings. The .5 and 2 s cuts came from an earlier timing fit. They are selected in the larger search. The May annotations lack equivalent track keys for this analysis. No fresh test set or significance claim.

## Exact range on the recorded clock

For section s, compute its sum of log gains for choice k. Divide by the total number of issues on that date and by seven. The denominator cannot depend on k. Histories reset and choices in other sections impose no constraint. Adding section minima therefore gives a **reachable minimum**. Maxima work the same way. The uniform mean averages choices equally within each section. This is arithmetic over admissible encodings. It assumes no law for who wears a tag.

| Date | Issues | Recorded | Minimum | Uniform mean | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 | 115 | .020289 | .008342 | .015334 | .022268 |
| 2015-04-07 | 44 | .014001 | .006694 | .013837 | .020979 |
| 2015-04-10 | 47 | .009004 | −.005158 | .002269 | .009004 |
| 2016-04-12 | 133 | .013656 | −.000381 | .009838 | .020830 |
| 2016-04-24 | 44 | −.005694 | −.007552 | −.005967 | −.004655 |
| 2016-05-12 | 48 | .017820 | .016179 | .017795 | .019411 |
| 2016-05-13 | 41 | .007225 | .002289 | .006126 | .009964 |
| Equal dates | 472 | .010900 | .002916 | .008462 | .013972 |

April 24 loses for **every** designation. May 12 gives the largest guaranteed gain. Dropping it leaves the smallest six-date minimum, .000706. Omissions gauge concentration on this archive. There are only seven dates.

| Eligible choices | Sections | Issues | Recorded contribution | Minimum | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed | 24 | 108 | .001448 | .001448 | .001448 |
| Two | 19 | 281 | .009845 | .005567 | .012698 |
| Three | 7 | 83 | −.000394 | −.004100 | −.000174 |

The fixed group has ten wearer-only sections and fourteen without a wearer, three of those with two local numbers. The table retains full date denominators. For the three-choice group alone, dividing instead by its own issues on each of its four dates gives recorded **+.002263**, range −.030021 to +.003210. April 24 has 21 of 44 issues in this group. Its influence changes with the weights. The sign of this contribution also need not survive a change of recorder.

Swapping two eligible numbers exchanges A and B while preserving mixed cells. It preserves all 158 pure switches there. In particular every link at most .5 s apart in those sections switches, 59/59. These are separations between occupied cells. The first call can still be in progress. In three-choice sections 12/13 rapid links switch as recorded, with 2 to 13 possible. Overall, 71/77 switch, with 61 to 72 possible. None touches a mixed cell. Rapid A→B minus B→A is +13 as recorded, range −35 to +37. Large switch counts and a stable direction are different questions. Short gaps may leave too little time for the same caller to restart and annotation may separate overlaps by construction.

## How far does this travel?

| Grid and view | Issues | End / mixed destinations | Recorded | Minimum | Uniform mean | Maximum | Worst six dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 ms later | 472 | 58 / 10 | .010900 | .002916 | .008462 | .013972 | .000706 |
| 100 ms alternate | 600 | 57 / 14 | .009668 | .002594 | .007856 | .013106 | .000329 |
| 200 ms later | 462 | 58 / 20 | .012200 | .003171 | .009060 | .015106 | .001124 |
| 200 ms alternate | 583 | 57 / 29 | .010485 | .003096 | .008309 | .013635 | .001038 |

End and mixed counts describe recorded choices. Refit for the wider grid. The alternate view replaces two tags on the same dates. It has 23 fixed, 19 two-choice and eight three-choice sections. That gives 3,439,853,568 assignments compared with 1,146,617,856 on the primary view.

**Exclude conflicting credits.** The [credit check](track-credit-plan.md) applies the [duplicate rule](README.md#which-recordings-count) conservatively before any wearer interpretation. The original calculation perturbs all annotation labels, including disputed ones. Across all tags before truncation, drop both rows of every same-date cross-tag match with equal click count, every stored gap within 2 ms and either row marked focal. This flags 457 of 3,933 rows, also removing consistent alternative views and possible chance rhythm matches. Rebuild sections, choices and fits at 100 ms. There are now 2,210 development starts in 90 sections giving 2,170 issues. No physical caller assignment is inferred even after this screen.

| Screened view | Starts / sections | Issues | End / mixed destinations | Recorded | Minimum | Uniform mean | Maximum | Worst six dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Later | 414 / 47 | 406 | 55 / 7 | .012745 | .003855 | .009848 | .015771 | .001540 |
| Alternate | 542 / 47 | 526 | 56 / 12 | .010526 | .002745 | .008266 | .013949 | .000244 |

After screening, 49/49 rapid links in the 16 two-choice sections on the later view still switch. April 24 still loses even at its best (−.004007). The next two sensitivities return to **all annotation labels** to stress the original calculation.

**Move the test grid only.** Keep the original 100 ms development fit. A section's occupied pattern changes only at an onset residue modulo 100 ms after rounding timestamps to picoseconds. Evaluate zero and each distinct residue, 392 origins on the later view and 479 on the alternate. With one common origin and adverse assignments, minima are +.002110 and +.002131. Also omitting a date leaves just +.000023 and +.000035. Allow a separate origin per section and the minima are +.000046 and **−.000119**, falling to −.001845 and −.002038 after an omission. The [clock check](track_clock.py) combines attainable counts within each date, keeping the lowest and highest gain sums at each issue count before dividing. Separate shifts measure sensitivity. Their distribution is unknown.

**Change development labels too.** The [extension](track-refit-plan.md) follows 199 previously seen uniform draws, independent by section and coupled for unchanged recordings in the two evaluation views. Refit all stages on each development draw. Every paired draw gained on both panels, including each omission, and each fitted rule gained on average across uniform evaluation choices. But allowing adverse evaluation choices gives losses for **4/199** fits on the later view and **9/199** on the alternate. Trial 25, counting from zero, permits −.001821 and −.002383. Allowing one date omission yields losses in 50 and 77 fits respectively. These are counts in the sampled fits. Only the evaluation assignments within each fit have been exhausted. We did not jointly optimize training choices and clock offsets.

No choice here changes the microphone, visibility of calls, sound path, echo assignment or activity of the recorded animals. Reassigning a track can change the relative abundance and the number of mixed marks. The models could use motor recovery, shared timing or annotation structure. The result cannot establish an answer, a special listener or a meaning. A test of that claim needs fresh recordings with recipient and source assigned independently of the rhythm, checks of audibility, and a comparison with the recipient's own activity.

## Prior comparisons and credit

- [#92](https://github.com/DenisSergeevitch/whales2human/pull/92) by @weals-theater models role and delay together. [#581](https://github.com/DenisSergeevitch/whales2human/pull/581) by @apodgaiko holds margins fixed in a feeding-buzz comparison. [#512](https://github.com/DenisSergeevitch/whales2human/pull/512), [#562](https://github.com/DenisSergeevitch/whales2human/pull/562) and [#916](https://github.com/DenisSergeevitch/whales2human/pull/916) by @weals-theater discuss penalty changes or redundant predictors.
- [#248](https://github.com/DenisSergeevitch/whales2human/pull/248) by @weals-theater bounds switches hidden by pooling. [#359](https://github.com/DenisSergeevitch/whales2human/pull/359) and [#413](https://github.com/DenisSergeevitch/whales2human/pull/413) by @khakhulin give each local role a turn. [#946](https://github.com/DenisSergeevitch/whales2human/pull/946) varies which slots are pooled. [#218](https://github.com/DenisSergeevitch/whales2human/pull/218) and [#669](https://github.com/DenisSergeevitch/whales2human/pull/669) by @TeaOwl constrain relabeling. [#934](https://github.com/DenisSergeevitch/whales2human/pull/934) holds predictions fixed when reassigning targets. Here a single designation fixes all targets and **changes later forecasts** in the same section.
- See [#129](https://github.com/DenisSergeevitch/whales2human/pull/129), [#420](https://github.com/DenisSergeevitch/whales2human/pull/420) as revised in [#943](https://github.com/DenisSergeevitch/whales2human/pull/943), and [#895](https://github.com/DenisSergeevitch/whales2human/pull/895) for restart and segmentation limits. This reuses observations. No discovery or progress check changes.

## Replay

CPython 3.13, standard library only, assertions on. Set `D` to an external input directory. Use original bytes. The reader verifies both SHA-256 digests.

- [S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project recordings retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, revision `aab40e2`. Put the retagged table at `$D/S19A/retagged.csv`. The repository lists Apache 2.0. No separate table license identified. Link only.
- [S01](../SOURCES.md#s01-dominica-dialogues), Pratyusha Sharma and colleagues with Project CETI and the Dominica Sperm Whale Project, revision `7228c8e`. Put the date crosswalk at `$D/S01/DominicaCodas.csv`. No standalone table license identified. Link only.

Use the tags and truncation times in the [plan](track-plan.md). Restore 061b before truncation following [#366](https://github.com/DenisSergeevitch/whales2human/pull/366). Of 2,424 earlier rows, 59 fall outside the limits, leaving 2,365 starts in 97 sections, 2,323 occupied issues at 100 ms. All 483 later and 618 alternate rows enter, in 50 sections each. No additional unassigned exclusions or abstentions. Forecasts use the supplied marks without independent source validation.

```sh
for s in input fit roles credit clock refit
do
  python3 -I "experiments/track_$s.py" --test
done
python3 -I experiments/track_input.py "$D"
python3 -I experiments/track_roles.py "$D"
python3 -I experiments/track_credit.py "$D"
python3 -I experiments/track_clock.py "$D"
python3 -I experiments/track_refit.py "$D" 1
# Full extension, 199 draws
python3 -I experiments/track_refit.py "$D"
```

Expect three roster lines, four fixed-grid summaries, four credit check counts followed by two screened summaries and two clock summaries. The short refit is a smoke test. The complete extension prints 199 trial lines and two summaries. Daily scores in `days` and `daily` are sums. Divide by the respective issue counts to get date means. All signs and ranges above use date means. Codex wrote the scripts and report for @ZabelinK. Checks included a second roster reconstruction, a separate fit implementation, explicit enumeration of date assignments and an independent calculation for varying issue counts. No manual outcome choices.
