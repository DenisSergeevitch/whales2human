# Does an unusually close match overturn two personal clocks?

27 December 2026 · @ormeilu with OpenAI Codex · T02 · exploratory

Closest is [#1050](../../theories/failed/trio-replies.md) on the same seven Dominica dates below. Its nearer shape won 24 of 52 conditional choices versus 37 for recency. A distinguishing observation is that **a new closest approach to the less due role predicts that role next more often than both the clock and the same caller's shapes in arbitrary order**, retaining every clock opportunity before looking at returns.

[Borrowing](../../theories/current/borrowed-rhythm.md) tested specific profiles, with disputed historical clocks. [#111](https://github.com/DenisSergeevitch/whales2human/pull/111) tested opening resemblance, [#2108](../../theories/failed/third-role-shift.md) a three-click shift toward C, [#3216](../../theories/current/pair-order-restoration.md) two returns, and [#3670](https://github.com/DenisSergeevitch/whales2human/pull/3670) shared pacing. I saw their results, [#1050's updated pulse audit](../../theories/failed/caller-transfer.md#revisit-the-next-role-test), and the [paired map](../../theories/current/paired-recipient-map.md) before this plan. See [shared rhythm](../../theories/current/shared-rhythm.md), [choice](../../theories/current/coda-choice-summary.md), [listener](../../theories/current/listener-summary.md) and [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062). No new verified three-source track there for these opportunities. No claim of independent replication or contribution to the progress bar. This audit asks how much of a disagreement test could actually survive, even if next labels were repaired.

## Fixed views

Verify [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) dialogues at 7228c8e, SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2 and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table at aab40e2, 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. DSWP recordings, CETI curation of the former. Use the latter only for Bout and a retrospective pulse check. Keep both CSVs outside git, no redistribution. Only release constants from [S06](../../SOURCES.md#s06-depth-and-posture) via [parent code](../trio_replies.py). [Register](../../tools/encounters.csv) development, no fit, no held-out outcomes, other views excluded together.

| date | tag | release flag s |
| --- | --- | ---: |
| 2014-04-16 | 106a | 30655 |
| 2014-04-24 | 114b | 23390 |
| 2014-04-29 | 119b | 31620 |
| 2015-03-02 | 061b | 26830 |
| 2015-03-19 | 078a | 35600 |
| 2015-03-26 | 085a | 34260 |
| 2015-03-31 | 090b | 32485 |

Reproduce [the parent](../trio-replies-plan.md) first. Use exact decimal seconds, header line 1. Within full REC sort by TsTo then line, add nClicks−1 active ICIs successively. Exclude rows ending at or beyond flag minus 30 s. Issue at t = A's fifth mark. A valid opening has four initial gaps each 15–600 ms inclusive. Reject if a different row clicks within 2 ms inclusive of any of those five through t, starts in [A onset,t], or clicks in [t−0.600,t]. Take the latest valid opening per other role begun in [A onset−60 s,A onset) with fifth click strictly before A starts. B and C denote the two most recent such roles, newest first. Reject fewer than two, either template onset tied among history, either first five contested as above through t, or any two of A,B,C matching to within 2 ms in every first-four gap. Per tag sort by t then line, keep first then strictly more than 3 s after last kept. Require 186 issues. No reselection after exclusions.

## Challenge to the clocks

Use contiguous same REC and Bout on **all** tags. For each S01 start require exactly one distinct nonempty integral S19A Bout among same tag (case insensitive) starts within 2 ms inclusive, a simplified [#3216](../recheck-s01-pair-order-restoration/plan.md) join. Missing or changed Bout breaks scope. A,B,C must share scope. This is a retrospective segmentation assumption. Use only starts and clicks through t given this segmentation and the parent's fixed release screen.

For each of B,C take all earlier starts in scope in [t−30 s,A onset), excluding ties with another row in REC. Due time is last plus median of last three adjacent same-role onset gaps (all if fewer, require one each). As in #3216 use earlier due time without clamping, abstain on a tie. Use starts even for short calls to avoid conditioning on their endings. This compares two histories in exactly the same scene. Unknown motion, range, noise and shared changes in activity remain rivals.

Use the three internal click positions relative to first, divided by first-to-fifth duration. Compare exact squared Euclidean distances. Pool the current A opening with **all** prior valid openings of that same role in scope in [A onset−60 s,A onset) ending their first five before A starts, with no first-five contest through t. Require at least one prior. No endpoint enters this pool. Keep every supported clock with a pool. Call the clock choice D, the rival R. Override D with R only if A is strictly nearer R than D and strictly closer to R than every earlier A was. This is unusual relative to this caller's observed opportunities, even a two-shape pool can produce a record. Report pool sizes. For a frequency control let each pooled shape occupy the current slot once with the rest as peers, holding fixed the templates, time and both clocks. A unique minimum toward R that also prefers R switches with probability 1/pool size, otherwise zero. This preserves even frequent, easy matches. It does not preserve within-caller drift or give a randomization p value.

## Score and limits

Use the very next REC start in (t,t+3 s], never skip a repeat, third party or early start. Absent, earlier than t+0.300 s, different or missing scope, another role spanning t (started by t and ends later), or onset contested within 2 ms by another row through t+3 s are unresolved. For the observable target these give both zero credit, as do A and outside roles. Otherwise score one hit for choosing the marked role. Print the funnel and all issue locators, predictions, outcomes and misses. Compare to B as well. Report date and pooled hits, mean of nonempty date hit fractions for rule minus clock and rule minus control, and delete each such date. No tests treating overlapping histories as independent.

Bound gain over clock on this **fixed** denominator. Only switches matter. First allow each unresolved switched endpoint to contribute −1, 0 or +1. Then also free every switched role unless label and pulse agree on A/B/C. For that diagnostic alone link A,B,C and next by tag, exact onset, count and every active gap uniquely in each table. Use median of at least three finite positive IPI1–40 excluding 65535, require three template medians pairwise >0.10 ms apart and next within 0.05 of its assigned template and >0.10 from both others. Outside is free. Finally free all switched endpoints. Report sharp date-weighted extrema by addition because retained windows are disjoint within each single tag. These are endpoint-only bounds, no corrections to template roles. Also compute a capacity ceiling allowing any pool member to be current separately per issue, counting possible switches and dates even before looking at targets. It need not describe a jointly feasible reorder.

[Faults](../../tools/known-faults.md) include restarting numbers, disputed wearer credits, shared clicks, missing rows, bad remote pulse estimates and loudness effects. No wearer or identity inferred. Omit 061b dialogue lines 52 and 129 with missing clicks in a separate full rerun. No date strings, movement streams, other tags, notebooks or historical catalogue used. Check decisions with all post-t marks removed holding metadata fixed and a competing onset at t. Independently recount switches and scores from source. No sample clock, delay, drift, direct paths or independent localization verified. The recorder's fifth mark is no guarantee of arrival at either whale, and empty windows cannot establish silence.

## What could this study detect?

Require at least ten resolved B/C switches across three dates as a practical descriptive floor like #3216. A candidate needs at least one extra hit per 20 supported issues in both equal-date comparisons, both positive after each date deletion and a positive lower bound freeing unresolved switches. With support but either point gain nonpositive retire the rule, otherwise unmet gates are inconclusive. Even four independent non-tied dates cannot give a one-sided fair-sign probability below 1/16. With seven the best is 1/128, six after deletion 1/64, and repeated animals undermine independence. Report maximum informative dates with and without the largest group. No interpretation of absent response, no power claim or fresh batch. The precise target is whether opportunity counts alone preclude the test.

Run Python 3.11+ with NumPy and SciPy for parent imports, from repository root.

```sh
python3 -I -B experiments/record-match/score.py S01.csv S19A.csv
```
