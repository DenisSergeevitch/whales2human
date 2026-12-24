# Plan: is the delayed reply 2.5–3.5 s after a coda timed from its last click?

Follow-up to [T-138](../theories/current/reply-gap-anchor.md), frozen before the holdout below was scored for any cross-role timing. Owner @Linklow. Agent: Claude Opus 5.5 (Claude Code).

## Where the idea came from (already seen, exploratory)

The post hoc profile in T-138 showed that, on the seven S01 development dates, the shortage of other-voice starts after a coda was followed by an excess of about twice chance 2.5–3.5 s after the coda's last click. The peak sat at about the same delay after the end for short and long codas, and about a second apart when measured from the first click. The six later S01 dates and the S05 birth encounter did not show the same shape. All S01 dates and S05 are therefore spent for this question.

Outside work points the same way. A cross-species review of turn-taking gives roughly two seconds between sperm whale turns ([Pika et al. 2018](https://doi.org/10.1098/rspb.2018.0598)). In marmosets, coupled-oscillator accounts of reply timing failed to replicate in favour of stochastic timing ([Grijseels et al. 2024](https://doi.org/10.1101/2023.10.07.561358)). A turn-taking reply should be timed from the end of the partner's call. A shared rhythm or plain alternation need not be.

## Hypotheses

- **P1, delayed reply.** Other-voice starts are more frequent than B's own rhythm predicts 2.5–3.5 s after A's last click: `O/E_peak_end > 1`.
- **P2, end anchoring.** With the start-referenced window `(s_A + m + 2.5, s_A + m + 3.5]`, the differing-parts score `D = O/E(end-only) − O/E(start-only)` is **positive** (note: the sign is reversed from T-138 because the effect is an excess, not a shortage).

Prediction time: A's last click for the end window, A's first click for the start window. Same unit (A coda, other role B in the same recording), same within-recording rotation null (200 fixed offsets), same exclusion of recordings under 30 s or with one role, same median `m` of the scored sample. Both windows are cut to times after A's last click.

## Holdout (untouched for this question)

1. **S04 May recordings**, Gubnitsky et al. 2025, the 27 launch worksheets, SHA-256 checked. Two dates (20 and 23 May 2018), a different annotation pipeline. Roles are the sheet's `Focal` column (1 tag wearer, 0 all others pooled). Sheets with a blank `Focal` column, or only one value, cannot define two roles and are excluded before scoring. Each sheet is one recording.
2. **sw103a, 12 April 2016**, from the S19A Assayag et al. table, the one tag absent from S01. Local `Whale` roles.

Three dates in total. S04 was used by other PRs for other questions; these recordings were not used for reply timing in T-138.

## Decision rule (pooled holdout)

- Uncertainty: recording-block bootstrap stratified by date (2,000 resamples, seed 20261220), because three dates are too few for a date bootstrap.
- **P1 supported** if `O/E_peak_end > 1` and its 95% interval lies above 1.
- **P2 supported** if P1 is supported, `D > 0`, and its 95% interval lies above 0.
- **P1 fails** if `O/E_peak_end ≤ 1`. **P2 fails** if `D ≤ 0`. Anything else is inconclusive.
- Each date is reported separately; no rescue by dropping dates. Sensitivity: without the largest sheet `sw140b_Coda_27`, and the T-138 shortage rule on the same holdout.

## Power, before scoring

Synthetic recipients from the holdout's own B sequences after one random rotation, plus an added start uniformly inside the hypothesised window after each A coda with probability 0.3 (end-anchored, start-anchored, or none). 100 sets each. The rule must detect the end-anchored case in at least 80% of sets for a failure of P1 or P2 to count as evidence against. Otherwise a failure is reported as underpowered.

## Power result, committed before scoring

Holdout after exclusions: 21 recordings, 588 codas, `m` = 1.1609 s. Twelve S04 sheets lack two `Focal` values; eight recordings are short or single-role. 100 synthetic sets each: end-anchored peak, "P1 and P2 supported" 100/100. Start-anchored peak, "P1 supported, P2 fails" 100/100. Null: 61 "P1 fails", 37 inconclusive, 1 inconclusive P2, 1 false "P1 and P2 supported". The rule is adequately powered for an effect of this size.

## Correction, 22 December 2026 (committed before the corrected holdout run)

The plan above is unchanged. The first scoring did not follow it. The plan cuts both windows to times after A's last click `e`. `reply_peak.py` reused a function that cuts the start window at `e + 2.5 s`, and the recount copied the same cut. For codas longer than the median this removed part of the start window, and for codas more than 1 s longer it removed all of it. @RenatBogdanov found this in [review](https://github.com/DenisSergeevitch/whales2human/pull/138).

- **Affected:** P2, whose start-only part was too small. **Not affected:** P1 and every end-window count.
- **Fix:** the start window is now `(max(s + m + 2.5, e), s + m + 3.5]`, as planned. The decision rule, samples, offsets and seed are the same.
- **Test before scoring:** `reply_peak_test.py` checks codas shorter and longer than the median in both programs. `--first-run` reproduces the first scoring.
- **Power with the corrected window, synthetic sets only.** All 21 recordings: end-anchored "P1 and P2 supported" 100/100, start-anchored "P1 supported, P2 fails" 100/100, null 1/100 false "P1 and P2 supported" and 1/100 "P1 supported, P2 inconclusive". Without the two disputed sheets: the same numbers.
- **Reporting:** the corrected result is reported whatever it is, beside the first one. The first result was already known when this was written.
