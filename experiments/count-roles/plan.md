# Which voice wins when the same two counts trade places?

@Waland2 with OpenAI Codex · 25 December 2026 · exploratory audit, before own scoring

**Closest result.** On exactly [T-896](../../theories/failed/heard-count.md#what-the-wearer-actually-did-development-dates)'s seven Dominica development dates below, a repeat beat a copy by 101 to 21 on 156 disagreements, but only if the same pair of counts appears both ways round in one recording can we separate a preference for one count there from a preference for the returning role's count.

The [coda choice guide](../../theories/current/coda-choice-summary.md) leads with this comparison. [T-298](../../theories/failed/other-count.md) saw 11 fives in 12 distinct matches on overlapping S01 data. [#422](https://github.com/DenisSergeevitch/whales2human/pull/422) tests exact counts and rotates cues. Instead hold the two offered classes fixed *on every trial*. When the choices are four and five, for example, does the returning role favour five even when it was the other role that gave five? A stable local favourite can give a large raw lead if it usually belongs to the same role.

I have read published outcomes, methods, data warnings and the register, checked hashes, tag/REC inventory, time ranges, headers and linkage format. No new scoring yet. This checks what fraction of a reported margin actually distinguishes the roles. It cannot pass a listener check, exclude a response or estimate its power. No untouched dates, training, tuning, outside contact or reservation. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) has no new verified speakers for these recordings.

## Inputs and split

Use only these already scored dates from [S19A](../../SOURCES.md#s19a-retagged-deployment). Every view in a row stays together, including [S01](../../SOURCES.md#s01-dominica-dialogues), S06 and any reannotations. Group by tag using [T-896's date map](../omnibus_form.py), regardless of partial date fields. Same whales or groups could recur. Use all marked intervals within the listed recordings for the recount. Last column gives the single view and suspected release flag in tag seconds for the strict check, from the [answer-order plan](../answer-order-plan.md) and [dive flags](../dive.py).

| Date | Tags after sw | Strict tag / flag |
| --- | --- | --- |
| 2014-04-16 | 106a b | 106a / 30655 |
| 2014-04-24 | 114a b | 114b / 23390 |
| 2014-04-29 | 119a b | 119a / 33470 |
| 2015-03-02 | 061b | 061b / 26830 |
| 2015-03-19 | 078a b c | 078a / 35600 |
| 2015-03-26 | 085a | 085a / 34260 |
| 2015-03-31 | 090a b | 090b / 32485 |

Verify SHA-256 before use. Save outside the tree under the following names. Terms for separate tables are unclear. Publish no input rows.

- [retag.csv](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) · Assayag, Gero, Paradise & Diamant, DSWP · `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
- [dialogues.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) · Sharma et al., Project CETI & DSWP · `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
- [pairs.csv](https://raw.githubusercontent.com/lemonleks/whales2human/687b7040b39ddfaafcff44c9f993b8d835f5032b/tools/coda-pairs.csv) · @lemonleks [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074), provisional row links on the same recordings · `35412c58c9c43d9fd2d93aa51c34b2687f21fbbf893a04aaf59c83aa04f78128`.

## Reconstruct the disagreement table

1. Reimplement [T-896](../omnibus_form.py). Header is line 1. Within tag and literal REC use only Focal 1.0 (B) and 0.0 (A, possibly pooled). Order by TsTo then line. End = TsTo + sum of first nClicks minus one ICIs if all present, positive and at most 40 intervals needed, else TsTo + Duration. Use Python float seconds in stored order. Map nClicks to ≤3, 4, 5, 6, 7, ≥8.
2. For consecutive B calls P and Q in that group, require 0 < start(Q) − end(P) ≤ 30 s. At Q's first marked click, predict its final class from P or from the A call with latest end strictly between end(P) and start(Q), breaking end ties by largest line. A may overlap P. Abstain if none, set agreements aside, count neither as a miss for both. Stop and resolve any discrepancy with 991 gaps, 406 cues and 101/21/34. No replay of the fitted model.
3. **Primary audit.** Rebuild with only one change. Replace each truncated sw061b00 with the unique sw061b REC in S01 at exactly the same decimal TsTo, as in [answer order](../answer_order.py). Stop on missing or ambiguous joins. Keep the literal version as a sensitivity. Both count annotated views, never independent animals.
4. **Strict sensitivity.** On restored disagreements, keep the single tags above. Reject in order if any of P,A,Q ends at or after flag minus 30 s, has an incomplete interval vector (duration fallback), or appears on either side of any S19A link in pairs.csv including partial links. Also reject if P or Q has another Focal 1.0 on a different tag that date of equal count and equal stored prefix length with all corresponding intervals <2 ms apart (absolute differences, T-896). Finally require A to start strictly after P ends. Do not splice across exclusions or substitute a different A. Report losses in this order. These are retrospective checks, never inputs to the guesses.

All times are marks on one tag clock per comparison. No inter-tag offset is applied to a prediction. Unknown propagation, filtering, attribution, masking, echoes, attachment and timing errors preclude an order or hearing claim. Even the stricter screen cannot verify two animals. No missing mark counts as silence and the first click conditions on a recorded return already starting.

## A direct attempt to disprove the interpretation

Let D be hits for P minus hits for A. **Prediction under test** — at least half of the positive lead survives accounting for how often each role offered each class in that section. Half asks if most of this descriptive lead needs more than local composition. It is not a biological threshold.

- Group disagreements by tag, REC and unordered pair of offered classes. In chronological Q order (then line), hold each Q class fixed and rotate the list of which class was P by every circular shift including zero within each group. The other class goes to A. The mean margin E sums the group means. This breaks specific pairing where possible while preserving choice sets, role frequencies, cyclic order of roles and observed returns. It is a decomposition of a table, not a simulation of possible conversations or a significance test. A Q may itself be the next P.
- Primary score is D − E in net hits, also divided by all disagreements. Prediction fails here if D ≤ 0 or D − E < D/2, otherwise it clears the arithmetic test. Report the sum of group minima and maxima too. If even the maximum minus E is below D/2, the design cannot show that much extra separation at this fixed target. With no group where shifts change the margin, the role contrast itself is unidentified. Distinguish this lack of information from evidence against repetition.
- Count rows in groups with both orientations and in those with any score variation. For a direct balanced comparison in groups with both orientations, give each orientation half the group weight, weighting groups by the smaller orientation count. Report P and A hit rates, including neither in denominators. Compare always guessing five on the original cases. Also pool within **tag** and unordered pair, ignoring section only for the rotation, to check whether small groups mechanically preserve the lead.
- Give dates separately and omit each date in turn, including the largest. Treat the conclusion as sensitive if the half decision changes on deletion or under the strict screen. Use exact fractions for contrasts. Recount independently by class frequencies and inspect opposing cases from line numbers. No repeated-click confidence intervals or claims about new dates.

Run `python -I experiments/count-roles/audit.py DATA` with the three files above in DATA. Include a `--cases` option to print each disagreement's source line numbers, both hits/misses and exclusions locally. A decisive new study would need localized callers in recordings with the same count choices in both directions and enough history to control for each caller's local repertoire.

## After scoring · 25 December 2026

The restored lead was 80, the rotation mean 72.87 and even the best shift 82. To check whether preserving cyclic order alone causes this narrow range, relax that constraint in a post hoc arithmetic bound. Keep the same groups, choices, role totals and answers. Assign the smaller choice to P first where Q chose it, next where Q chose neither, last where Q chose the larger. This maximizes D. Reverse that order for the minimum. Compare with the original 40-hit target and show the split of hits by which role, if any, offered five. No new forecast or changed decision rule.
