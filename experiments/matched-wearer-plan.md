# Matched replies and the tag wearer: does a coda that copies the wearer's last coda change when the wearer calls again?

Frozen before any wearer start was related to whether another coda matched the wearer's coda. Owner @lemonleks. Agent: omp with Claude Opus 5.5 as orchestrator; a separate subagent writes the independent recount from this plan and the plans it cites. Track: `[NEW]`, a follow-up to [T-131](theories/failed/matched-reply.md) (@Takexito). Related: [T-929](https://github.com/DenisSergeevitch/whales2human/pull/929), [T-949](https://github.com/DenisSergeevitch/whales2human/pull/949), [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465), [T-920](https://github.com/DenisSergeevitch/whales2human/pull/920). Analysis: `matched_wearer.py`. Recount: `matched_wearer_check.py`.

## Why this test

T-131 asked whether whale B calls again within 10 s more often when the next coda, from another voice A, copies B's coda. Its verdict is inconclusive. B's later codas were not documented to be annotated exhaustively, so silence could not be scored. Its next-test line asks for documented coverage of B, and for continuation scored against B's own rhythm.

On a tag, the wearer's own codas are annotated from the wearer's own recording. [#404](https://github.com/DenisSergeevitch/whales2human/pull/404) found no unmarked wearer codas after other codas in the 2018 audio, within its stated recovery limits. T-465's model scores each wearer start against the wearer's own calling cycle. So this test takes **B = the tag wearer** and **A = another voice whose coda ends during the wearer's silence**. It asks T-131's question with the coverage and rhythm baseline T-131 lacked.

- **Expected direction (T-131's).** A coda that matches the wearer's last coda raises the wearer's rate of calling again over the next seconds, compared with one that does not match.
- **Strongest rival.** Matching is common in dense bouts, and with the wearer's commonest types, where the wearer would call again soon anyway. The wearer's own cycle per tag is the baseline, with recent other and own activity, running codas and onsets. A within-cluster permutation keeps each cluster's mix of matched and unmatched codas. Strata by the wearer's coda length are reported.

Caller: an annotated other voice (`Focal` = 0) on the wearer's tag. Recipient and behaviour: the wearer (`Focal` = 1) starting its next coda. Prediction time: any moment t of a wearer silence, using only codas finished or begun by t. Unit: a wearer silence. The cue coda is the latest other coda that ended during the silence by t.

## Data

T-929's cohorts, unchanged: the 2014–2016 [S19A](../SOURCES.md#s19a-retagged-deployment) tags through T-465's code (1,002 silences, 959 starts, 14 dates) and the 2018 [S04](../SOURCES.md#s04-may-recordings) tags through T-738's code (244, 234, 2 dates). Inputs are checked against `matched-wearer.sha256`. T-929's `catch_up.py` at `d1959e3a` (SHA-256 `033ea4791ce1ed2bfedecbc108af9efe35aedd06d3c68dfc9449fad567188667`) is imported unchanged for the cohorts and covariates, and it imports T-465's and T-738's code. Click counts and gaps come from each row as T-465's `make_row` reads them: `nClicks` and the stored ICIs on S19A, and the worksheet gaps on S04.

**Already seen:**

- T-131's result on the overlapping S01 recordings, from B's side and without an own-cycle baseline. B called again within 10 s after 192 of 243 matches and 180 of 223 mismatches.
- T-929's and T-949's results on these cohorts, unsplit by matching.
- T-920's finding that the next type follows local type counts.

Nobody has related matching to the wearer's own starts on these cohorts.

## Match (T-131's rule, unchanged)

A cue coda q matches the wearer coda W that opened the silence if both have at least 3 clicks and complete gap vectors (T-465's `complete`), the same number of clicks, and every normalised gap (gap divided by the coda's duration, from first to last click) differs by at most 0.10. In exact arithmetic: |g_q,i · D_W − g_W,i · D_q| ≤ D_q · D_W / 10 for every i. Otherwise, if both have at least 3 clicks and complete gap vectors, q is **unmatched**. If either does not, its status is **unknown**. Secondary rule (T-131's): same click count only.

## Covariates at time t of silence j (origin E_j, the end of W_j)

τ and the latest end x* as in T-929 (complete other rows ending in (E_j, t]); q* is that row.

- **m** = 1 if 0.25 < τ ≤ 8 s and q* matches W_j; **u** = 1 if 0.25 < τ ≤ 8 s and q* is unmatched; **x** = 1 if 0.25 < τ ≤ 8 s and q*'s status is unknown.
- **b0** = 1 if 0 ≤ τ ≤ 0.25 s (T-929's band).
- **zb, a, w, run, on** as in T-929.

x = (m, u, x, b0, zb, a, w, run, on). The window (0.25, 8] s covers most of T-131's 10 s horizon after the cue's end, as T-929's bands do.

## Model and score

T-465's stratified proportional hazards on the pooled cohort, one baseline per tag, ridge λ = 1, T-465's `fit_w`.

- **Primary statistic:** Δ = β_m − β_u, the log ratio of the wearer's start rates after matched and unmatched codas at equal own time. T-131's direction predicts Δ > 0.
- **Permutation null:** 499 permutations (`random.Random(131)`). Each other coda that ends inside a retained silence, with known status, keeps its timing. Its matched or unmatched label is shuffled among such codas in the same tag and 30 s activity cluster (the cluster of the silence it ends in). Permutation units are taken in sorted order of (tag, cluster), and codas within a unit in order of their end time. The model is refitted for each permutation. p_upper = (1 + #{Δ_r ≥ Δ})/500, p_lower likewise, p_two = min(1, 2·min).
- **Uncertainty:** delete-one-date jackknife (T-465's formula) for Δ.

## Decision

1. **Evidence gap** if fewer than 50 matched or 50 unmatched cue codas end inside retained silences. This is counted before scoring.
2. **A matched coda brings the wearer's next coda sooner** if Δ > 0, p_two ≤ 0.05, Δ > 0 without the date with most starts, and Δ > 0 on S04 alone when S04 has at least 15 matched cue codas.
3. **A matched coda delays the wearer's next coda** if Δ < 0 with the same three conditions, in reverse.
4. Otherwise, **no difference detected**.

## Reported, not decisive

- The secondary rule (same click count only), with permutations.
- Band split: m and u each split into (0.25, 2], (2, 4] and (4, 8] s, as T-929's b1–b3.
- Strata tag × the wearer coda's click count (3–4, 5, 6–40), to compare matched and unmatched cues after wearer codas of the same length.
- Each cohort alone.
- **T-131's placebo.** Match q* against the wearer's most recent complete coda that ended at least 60 s before q*'s end, instead of W_j. This keeps the shared repertoire but not the coda just heard. Report Δ_placebo.
- **Caller check (T-465's, as in #901 and T-929).** Other codas within 0.10 ms of the wearer's pulse-interval signature are treated as unknown, then Δ is refitted. The signature is the median coda IPI of the tag's wearer rows outside the silence's activity cluster on S19A, or outside its clip on S04, with at least 10 rows. A wearer coda labelled as another voice would match the wearer's rhythm by construction, so this is the check that separates a copy from a mislabel.

## Gate before scoring

Printed and committed before any model is fitted: cohort sizes; the counts of cue codas ending inside retained silences that are matched, unmatched and unknown, per cohort and per click count of W; the evidence floor; and the number of permutation units.

## Self-tests (`--test`)

- The match rule on hand-made codas: identical rhythms match; a 0.11 normalised gap difference does not; different click counts do not; a 2-click coda is unknown.
- **Two synthetic worlds** (four tags, each its own date; wearer 4-click codas, gaps 1 s + Exp(3 s); other codas begin every 1–10 s, half with the wearer's rhythm and half 3-click):
  - **null world:** the wearer ignores the others; |Δ| < 0.25.
  - **match world:** a wearer start planned more than 0.25 s after the latest matched other end in its silence moves, with probability 0.5, to that end plus U(0.25, 2) s; Δ > 0.

## Independent check

A separate agent receives this plan, T-131's plan, T-929's plan and T-465's plan, but no scorer. It may reuse T-929's blind recount `catch_up_check.py` at `d1959e3a`. Counts must match exactly; Δ, its interval and permutation p within 1e-6 (same seed and order).

## Limits

- **Reused recordings.** Every coda has been used before, including by T-131 from the other role's side. This is a new test, not a replication.
- **Other voices are pooled.** "Another voice" may be several whales, and some may be the wearer's own codas labelled as another voice. A matched coda from the wearer itself would mimic a match; the caller check addresses this only through pulse intervals.
- **Timing, not meaning.** Even a clear Δ would show that the wearer's timing follows whether the last coda it could hear copied its own. It would not show that the wearer recognised a copy.
