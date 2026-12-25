# T-959 · Does a coda that copies the tag wearer's last coda bring its next coda sooner?

@lemonleks with omp (Claude Opus 5.5) · [#959](https://github.com/DenisSergeevitch/whales2human/pull/959) · 21 December 2026 · Follows [T-131](matched-reply.md) (@Takexito) · [Plan, frozen before scoring](../../experiments/matched-wearer-plan.md) · [Counts before scoring and recorded outputs](../../experiments/matched-wearer-checks.md) · [Replay](../../experiments/README.md#matched-replies-and-the-tag-wearer)

**No difference detected (permutation p 0.58).** T-131 asked whether a whale calls again sooner when the reply it hears copies its own last coda. It could not score silence, because that whale's later codas were not documented as fully annotated. Here the copied whale is the tag wearer, and its next start is scored against its own calling cycle (T-465's model, [#465](https://github.com/DenisSergeevitch/whales2human/pull/465)). After another voice's coda ends during the wearer's silence, the wearer's start rate over the next 0.25–8 s is **0.86×** as high when that coda copied the wearer's last coda (T-131's rule) as when it did not. Most of that has nothing to do with the copy: when the labels are shuffled within each cluster of calls, the ratio is still **0.90×** on average.

This test does **not** supply the documented coverage T-131 lacked. The wearer's codas on the 2014–2016 S19A tags (959 of 1,193 starts) come from an annotation whose coverage is undocumented. On the 2018 S04 tags, [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) scanned the audio of all 19 clips with a frozen detector (230 of 239 wearer codas found; no unmarked candidate 0–2 s after another coda), but its verdict rests on a check added after scoring.

## The test

- **Data.** T-929's cohorts ([#929](https://github.com/DenisSergeevitch/whales2human/pull/929)): 2014–2016 [S19A](../../SOURCES.md#s19a-retagged-deployment) tags (1,002 silences, 959 starts, 14 dates) and 2018 [S04](../../SOURCES.md#s04-may-recordings) tags (244, 234, 2 dates). T-929's code is imported unchanged.
- **Cue.** The latest other-voice coda that ended during the wearer's silence. It **matches** if it has the same number of clicks as the wearer coda that opened the silence and every gap, as a share of the coda's duration, is within 0.10 (T-131's rule). Of 970 such codas, 492 match and 478 do not. 478 of the matches answer a 5-click wearer coda.
- **Model.** T-465's: one free baseline per tag over time since the wearer's own last coda, with follow-up capped at 60 s. The cue window is 0.25–8 s after the cue's end, split into matched and unmatched. Also included: the first 0.25 s, ends before the wearer finished, recent activity of others and of the wearer, a coda running, and a coda begun in the last second.
- **Statistic.** Δ = log of the ratio of the wearer's start rates after matched and after unmatched cues. T-131's direction predicts Δ > 0.
- **Null.** 499 permutations shuffle matched and unmatched labels among cue codas in the same tag and 30 s activity cluster. Timing and each cluster's mix of matches are kept.
- **Previously seen.** T-131's result on overlapping S01/S19A recordings: B called again within 10 s after 192 of 243 matches and 180 of 223 mismatches. T-131's placebo (an older B coda) did about as well as the real cue, which it read as shared repertoire and bout state. The plan lists the first and names T-131's placebo, but does not list that placebo result as seen.

## Results

All numbers below are in the [recorded scored run](../../experiments/matched-wearer-checks.md#scored-run-verbatim).

| | Wearer starts in the window (O) | Expected at equal own time (E_own) | Adjusted model HR |
| --- | ---: | ---: | ---: |
| After a matched coda | 234 | 236.87 | 1.023 |
| After an unmatched coda | 238 | 219.01 | 1.183 |

The hazard ratios come from the full model with the other covariates. They are not O / E_own.

- **Δ = −0.146** (ratio 0.864); permutation p_lower 0.292, p_upper 0.710, p_two 0.584.
- **Where the shuffled labels lie** ([post hoc](../../experiments/matched-wearer-checks.md#where-the-shuffled-labels-lie-post-hoc), after the maintainer's review). Their mean Δ is −0.103, not 0, and their central 95% runs from −0.240 to +0.049. Shuffling keeps each cluster's share of copies, so this offset comes from differences between clusters. That is why p is large.
- Date jackknife −0.293 to +0.001. It only shows sensitivity to single dates. It was not a decision criterion, and it is about as wide as the shuffled range. (An earlier version called it narrower and gave that as the reason for the large p. That was wrong.)
- Without 2 March 2015: −0.148. 2018 tags alone: −0.526 (37 matched cues). 2014–2016 tags alone: −0.085.
- **Frozen verdict: no difference detected.**

**Reported, not decisive:**

| Variant | Δ | Ratio |
| --- | ---: | ---: |
| Same click count only (T-131's secondary rule), permutation p 0.336 | −0.183 | 0.83 |
| Strata by the wearer coda's click count (3–4, 5, 6–40) | −0.090 | 0.91 |
| Caller check (cue codas near the wearer's pulse interval set to unknown) | −0.074 | 0.93 |
| **Placebo:** match against the wearer's latest coda that ended ≥ 60 s before the cue | **−0.208** | **0.81** |

- **Caller check counts.** After the check, S19A has 318 matched, 244 unmatched and 274 unknown cue codas. S04 has 11, 68 and 55. Before it, no cue coda was unknown. Δ falls to half.
- **Placebo check (post hoc, added after scoring following review).** A reviewer asked whether the placebo can pick the silence's own opening coda W_j. It cannot. Follow-up stops at the earlier of E_j + 60 s and the cluster's end (T-465's 60 s cap). So the latest cue coda ends 59.72 s after E_j, and any wearer coda ending ≥ 60 s before it is older than W_j. The one-off `--placebo-wj` mode counts placebo codas equal to W_j: 0 of 970. It also prints the placebo statuses: S19A 363 matched, 370 unmatched and 103 unknown; S04 28, 97 and 9. A cue is unknown when no wearer coda in the tag is that old ([recorded output](../../experiments/matched-wearer-checks.md#placebo-check-post-hoc)).

| Time after the cue's end | After a matched coda | After an unmatched coda |
| --- | ---: | ---: |
| 0.25–2 s | 0.70 | 0.89 |
| 2–4 s | 1.22 | 1.29 |
| 4–8 s | 1.05 | 1.69 |

- After a matched coda, the wearer holds back a little more in the first 2 s and shows less of the late excess. Neither contrast was tested.
- **Reading.** The placebo behaves like the real cue. Its Δ of −0.208 is close to what its own shuffled labels give (mean −0.178, central 95% −0.316 to −0.042; permutation p 0.72, [post hoc](../../experiments/matched-wearer-checks.md#where-the-shuffled-labels-lie-post-hoc)). Its date jackknife (−0.363 to −0.052) excludes zero, but zero is not where shuffled labels lie. This is consistent with shared repertoire, as T-131 had already seen. The real and placebo contrasts were not tested against each other.
- Most matches are a 5-click coda answering a 5-click coda. Within wearer codas of the same length, the contrast shrinks to 0.91.

## Checks

- **Before outcomes.** The plan was pushed at 16:33:09 UTC on 21 December ([f4a776d](https://github.com/lemonleks/whales2human/blob/f4a776d4/experiments/matched-wearer-plan.md)). The scorer, self-tests and outcome-free counts were pushed at 16:36:25 ([0551b1e](https://github.com/lemonleks/whales2human/commit/0551b1e7)), before any model was fitted on real data. The scored analysis did not change after scoring. Added after scoring, following review: the post hoc `--placebo-wj` and `--null` modes, the recorded outputs in the checks file, and the wording on this page. The maintainer rebuilt the primary result, the permutations and the placebo's permutation separately ([review](https://github.com/DenisSergeevitch/whales2human/pull/959)).
- **Self-tests.** The match rule passes hand-made cases: equal proportions match, a 0.10 difference matches, 0.11 does not. In a synthetic world where matched codas bring the wearer's next coda sooner, Δ = +0.393. Where the wearer ignores the others, Δ = −0.041. This is not power on real data.
- **Independent recount.** A separate agent wrote [`matched_wearer_check.py`](../../experiments/matched_wearer_check.py) from the plan, reusing T-929's blind recount. It was committed with the scored result. Its [recorded output](../../experiments/matched-wearer-checks.md#recount-verbatim) agrees with the scorer to six decimals on:
  - Δ and its jackknife interval, and the primary and click-count-only permutation p-values;
  - Δ without 2 March 2015 and for each cohort alone, and the verdict;
  - the band coefficients (their exponentials are the band hazard ratios), and the strata, placebo and caller-check Δ.

  Its gate counts agree too. It does not print O, E_own, the matched and unmatched hazard ratios, the jackknife intervals of the variants, or the caller-check counts.

## What this does and does not show

- **Shown, on these recordings:** against the wearer's own rhythm, no difference was detected between the wearer's start rate after a copied reply and after an uncopied one. The estimate (0.86) is close to what shuffled labels give (0.90), so it says nothing for or against T-131's direction.
- **Not shown:**
  - That annotation of the wearer is complete. S19A coverage is undocumented. Missing wearer codas would lengthen some silences, and they would bias Δ only if the omissions depended on whether the cue matched.
  - That copies have no effect on timing. No power on real data is shown.
  - Whether whales notice copies at all. A copy could change what the wearer says next rather than when it says it.
  - Who is calling. Voices are not identified, and some "other" codas may be the wearer's own.
- **Relation to T-131.** T-131's frozen rule gave 192/243 against 180/223 from the other role's side, slightly against the prediction. It was withdrawn to inconclusive because silence could not be scored. This test adds an own-rhythm baseline. It does not add documented coverage. It uses overlapping S01/S19A recordings, and the S04 tags are new to this question. Independent encounters are still missing.

## Next test

On new tag recordings with documented wearer coverage, freeze this model and test the content of the wearer's next coda instead of its timing. Does the wearer's next coda copy the cue more often after a copied reply? Use T-920's local type counts as the baseline (open PR [#920](https://github.com/DenisSergeevitch/whales2human/pull/920)).
