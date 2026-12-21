# T-131 · Does a matched reply keep the other whale calling?

Status: **inconclusive** after review. The page stays in the failed folder so that existing links still work. See [Coverage](#coverage-post-hoc-after-review). The S05 birth-encounter transfer is **withdrawn as recipient evidence**; see [Why S05 was withdrawn](#why-s05-was-withdrawn-correction-after-the-plan).

**Inconclusive. These annotations cannot score the outcome. After review, the earlier "failed" verdict is withdrawn.** Whale B makes a coda and another voice A answers. The test asks whether B calls again within 10 s of A's last click. S01 does not document that B's calls were annotated exhaustively, so a case with no annotated B coda is *unknown*, not silence. Only continuations are observed: at least **192 of 243** after a match and at least **180 of 223** after a mismatch. If unannotated time is treated as silence, the date-stratified difference is **−0.051**. The worst-case range is **−0.229 to +0.178**. The sign reverses if true continuations after a match are annotated just **6.2 %** less often (relative) than after a mismatch. The forecast gains below rest on the same assumption. The S05 transfer does not test the question at all, because its `SegmentWhale` labels are overlap order, not callers. Nothing here supports the hypothesis, and nothing here shows it is false. The coverage analysis is post hoc.

*Earlier version (frozen rule, unannotated = silent), kept for the record:* "No, not beyond what the other whale was already doing." Whale B makes a coda and another voice A answers. B called again within 10 s in **192 of 243** cases when A's coda copied B's type and in **180 of 223** when it did not. The date-stratified difference was **−0.051**, the opposite of the prediction. Adding the match to a forecast built from recent calling made held-out dates worse by **0.006 bits** on average, improving only 2 of 5 scored dates. On the separate 2023 birth encounter, B continued more often after a match (339/515 vs 202/341). The frozen forecast still gained nothing (−0.0007 bits), because the calling rate already explained the difference. *(S05 sentence withdrawn after the plan: these S05 labels are overlap order, so the figures do not measure continuation; see [Why S05 was withdrawn](#why-s05-was-withdrawn-correction-after-the-plan).)* This is a failed forecast on these annotations, not a statement about what matching means to whales.

@Takexito · [PR #131](https://github.com/DenisSergeevitch/whales2human/pull/131) · [Plan, frozen before scoring](../../experiments/continuation-plan.md) · [Script](../../experiments/continuation.py) · [How to reproduce](../../experiments/README.md#matched-replies)

## The test

- **Cue.** A's coda *matches* B's last coda when both have the same click count and every gap, as a fraction of the coda's duration, is within 0.10.
- **Prediction time.** A's last click.
- **Outcome.** B starts another coda within 10 s after A's last click. Every interval on this page is measured from the end of one coda (its last click) to the start of the next, unless it says start to start.
- **Opportunities.** A's coda must be the next annotated start after B's. It must start after B has finished and within 8 s.
- **Abstentions.** Overlapping pairs are excluded. We abstain when B had already called again before A finished. We also abstain when the recording has no annotated start 10 s or more after A's last click, because missing annotation is not silence.
- **Expected direction.** Matching raises B's continuation. The plan took this direction from the description of matching in exchanges by [Schulz et al. 2008](../../SOURCES.md#s131s-coda-matching-study); it is our hypothesis, not their claim.
- **Rival.** Matching is common in dense bouts in which B would keep calling anyway.
  - The baseline is a ridge logistic model trained on other dates. It uses the time since B's last annotated coda and the number of codas from B, A and third roles in the past minute.
  - A placebo replaces the cue with A matching an *older* B coda that ended at least 60 s earlier.

## Results

Every number in this section, including the dominance check, follows the frozen rule that counts a window with no annotated B coda as no continuation. After review these values are **conditional on that assumption** and do not score the outcome. [Coverage](#coverage-post-hoc-after-review) gives the bounds without it.

| Sample | Scored | B continued after match | After mismatch | Stratified difference | Forecast gain from match |
| --- | ---: | ---: | ---: | ---: | ---: |
| [S01](../../SOURCES.md#s01-dominica-dialogues) development, 7 dates (one tag each) | 466 | 192/243 | 180/223 | −0.051 by date | −0.00583 bits (2/5 dates positive, sign-flip p 0.84) |
| Same, click count only | 466 | 210/265 | 162/201 | −0.043 | −0.00896 (0/5) |
| ~~[S05](../../SOURCES.md#s05-birth-encounter) birth encounter, 17 segments, scored once~~ **withdrawn: labels are overlap order, not callers** | 856 | 339/515 | 202/341 | +0.066 pooled, +0.033 by segment (annotation check only; does not measure continuation) | −0.00073 bits (not recipient evidence) |
| S01 later dates (spent by F04), scored once | 116 | 68/74 | 36/42 | +0.046 | −0.00233 bits |

- **S05 stratification note.** The script now stratifies S05 by segment (`Recording`) and prints both values. In the earlier version it grouped S05 by its single date, so the documented command printed only the pooled +0.066 under the stratified label. The numbers in the table did not change.
- **Development uncertainty.**
  - A bootstrap over 48 recordings puts the pooled difference between −0.100 and +0.077.
  - One tag date, 2 March 2015, holds 318 of the 466 opportunities. Removing it from the data and rerunning leave-one-date-out on the other six dates gives a mean gain of **−0.0044 bits**, positive on 3 of 4 scored dates. Removing any other single date gives −0.0041 to −0.0087.
  - *Earlier version:* −0.0007 without 2 March and −0.0064 to −0.0077 without any other date. Those values only dropped the omitted date's test score; the remaining dates were still scored by models trained on it, so they were not an analysis without that date.
  - Two dates were not scored (fewer than 10 opportunities). On 24 April 2014 all eight opportunities were matches.
- **Placebo.**
  - 243 opportunities had an older B coda to compare. On that subset the real cue gained +0.012 bits and the placebo +0.010.
  - Refitting without 2 March leaves two scored dates on this subset: real −0.0146, placebo −0.0472. Both subset gains depend on that one date.
  - The placebo, which cannot carry a reply, does about as well. That points to shared repertoire and bout state, not the coda just heard.
- **Exclusions in development.**
  - 1,519 cross-role adjacent pairs, of which 631 overlapped, 34 started more than 8 s later and 6 had fewer than 3 clicks.
  - In 320, B had already called again. In 62, coverage ended too soon.

## Coverage (post hoc, after review)

The frozen plan abstained only when a recording had no annotated start 10 s or more after A's last click. That shows the recording continued. It does not show that every coda by B was annotated. The [methods](../../experiments/README.md#which-recordings-count) call the S01 dialogue table a partial annotation. For S05 we found no documented coverage either. Under the [coverage rule](../../AGENTS.md), `y = 0` therefore cannot be scored as silence. The script now also reports what is still identified:

| Sample | Observed continuations, match | Mismatch | Unknown (match + mismatch) | Stratified difference if unannotated = silent | Worst-case bounds | Sign reverses if continuations in one arm are annotated less often by |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 development | ≥ 192/243 | ≥ 180/223 | 51 + 43 | −0.051 by date | −0.229 to +0.178 | 6.2 % in the match arm |
| Same, click count only | ≥ 210/265 | ≥ 162/201 | 55 + 39 | −0.043 | −0.226 to +0.183 | 5.3 % in the match arm |
| ~~S05, by segment~~ withdrawn (overlap order, not continuation) | ≥ 339/515 | ≥ 202/341 | 176 + 139 | +0.033 | −0.354 to +0.387 | 5.2 % in the mismatch arm |
| S01 later dates | ≥ 68/74 | ≥ 36/42 | 6 + 6 | +0.046 | −0.099 to +0.145 | 8.9 % in the mismatch arm |

- If annotators missed the same share of true continuations in both arms, every stratified difference would keep its sign. But a gap of about 5–9 % between the arms reverses each sign. For example, a matching A coda might be credited to B, or the reverse. We have no measurement that rules out such a gap.
- The plan's failure condition (mean gain ≤ 0 or stratified difference ≤ 0) and its candidate condition both need the `y = 0` labels. Neither can be established. Under the plan's own rule, that leaves the result **inconclusive**.
- The forecast gains (−0.0058 bits in development, −0.0007 on S05) are reported only under the same unannotated = silent assumption. They are not evidence either way. The S05 values are additionally withdrawn because they do not score B's continuation at all; see below.

## Why S05 was withdrawn (correction after the plan)

The frozen plan used S05 `SegmentWhale` as the caller role within each `Recording`. Main already records that this column is reproduced by overlap order alone: a call gets 1 when no earlier call is still active, otherwise one more than the highest active number ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159), [third-click correction](third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test); [#149](https://github.com/DenisSergeevitch/whales2human/pull/149), [endings correction](../current/endings.md#second-check-withdrawn-birth-encounter-labels-are-not-callers); [#167](https://github.com/DenisSergeevitch/whales2human/pull/167) used it only as an overlap index).

This holds for every S05 opportunity the rule selects. Of the **856** scored S05 opportunities, B has label 2 or higher in **856**, and A has label 1 in **855** (the other is A = 5, B = 6). B's coda started while an earlier coda was still active in 855; in the remaining one (CETI23-278, row 639) B starts exactly when an earlier label-4 coda ends, a tie at the 1 ns rounding used in #159. So an A–B opportunity on S05 is a non-overlapping coda that followed an overlapping one, and "B starts again within 10 s" means that another *overlapping* coda starts, not that the same whale kept calling.

The S05 numbers (339/515 vs 202/341; +0.066 pooled, +0.033 by segment; bounds −0.354 to +0.387; gain −0.0007 bits) are therefore **withdrawn as recipient evidence** and kept only as an annotation check on this column. This correction was made after the plan and after scoring, following review; the frozen plan is unchanged. The S01 development result and its inconclusive verdict do not depend on S05 and stand. The verdict does not change: there is still no transfer evidence for or against the hypothesis.

The label check (post hoc) is [`continuation_s05_labels.py`](../../experiments/continuation_s05_labels.py). It reuses the script's opportunity rule and the #159 overlap rule with 1 ns ties on the same hash-checked S05 file; no new data. See [How to reproduce](../../experiments/README.md#matched-replies).

## Two cases

Rows include the header and come from [S01](../../SOURCES.md#s01-dominica-dialogues) tag 106a, 16 April 2014.

| Rows | What happened | Result |
| --- | --- | --- |
| 3178 → 3179 | Role 1 gives a four-click regular coda (gaps 452, 434, 433 ms). Role 2 starts 5.9 s after role 1's last click, with the same rhythm. Role 1 is not annotated again within 10 s of role 2's last click while role 2 keeps calling. | Match, no annotated continuation (outcome unknown after review) |
| 3181 → 3182 | Role 2 gives a four-click regular coda. Role 3 answers with a five-click coda ending in two fast gaps. Role 2 starts again 3.0 s after role 3's last click (row 3182 ends at 30657.756 s, row 3183 starts at 30660.755 s; 4.2 s start to start). An earlier version gave the start-to-start 4.2 s as if it followed the last click. | Mismatch, annotated continuation |

## Limits

- Roles are local annotator labels and may pool animals. We cannot show that B heard A.
- A continuation may be unannotated even when the recording continues. That is why the result is inconclusive; see [Coverage](#coverage-post-hoc-after-review).
- The S01 dates were already used by many PRs for other outcomes, so the development analysis is exploratory.
- S05 is a different year and annotation team and a single encounter. Its `SegmentWhale` labels are overlap order, not callers, so it cannot test continuation; it is withdrawn as recipient evidence ([correction](#why-s05-was-withdrawn-correction-after-the-plan)).
- The 0.10 rhythm tolerance is coarse and was not tuned.

## Independent check

A separate implementation loaded the CSVs into SQLite and selected opportunities with self-joins, sharing no code with the script. It reproduced all 466 development opportunities row by row, with the same match labels and outcomes. It also matched the S05 counts (339/515 and 202/341; withdrawn as recipient evidence, a calculation check only) and the later-date counts (68/74 and 36/42). It is a calculation check on the same data, not a replication.

## What would change this

Documented coverage first: a recording in which every coda by B is annotated through the response window, or an audit of a random sample of `y = 0` windows in the source audio, scored blind to the match label. Then:

An encounter with independently localised callers, where B's continuation could be scored against its own rhythm. For example, a whale that usually keeps calling should fall silent more often after a mismatch than its own rate predicts.
