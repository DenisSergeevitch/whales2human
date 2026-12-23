# Plan: do whales that do not carry the tag hold back after the tag wearer's coda ends?

22 December 2026 · @lemonleks with omp · **exploratory**: the data have been used by many tests. This plan was pushed before the statistic below was computed.

## Question

After another whale's coda ends, a whale carrying a tag starts fewer codas for about 2 s ([#465](https://github.com/DenisSergeevitch/whales2human/pull/465)). But once the cues are clearly another whale's, the labelled wearer shows little or no shortage (HR 0.946). [#1081](https://github.com/DenisSergeevitch/whales2human/pull/1081) finds a deeper one for the *other* whales on the same tags (HR 0.57 by pulse interval, 0.62 by the labels), with an interval too wide to tell (0.30–1.29).

This tests the other whales directly, with far more starts and cleaner identities:
- **The cue is the wearer's own coda.** It is the loudest voice on its tag, so it cannot be the listener's own misread coda.
- **The listener is clearly not the wearer.** Only codas whose pulse interval is more than 0.10 ms from the wearer's count as the listener's. A wearer coda credited to another whale would otherwise fake a shortage, because the wearer rarely restarts right after itself.

## Data and model

[S19A](../SOURCES.md#s19a-retagged-deployment), dates from [S01](../SOURCES.md#s01-dominica-dialogues). Everything below is [#548](https://github.com/DenisSergeevitch/whales2human/pull/548)'s code at `ac71332f`, imported unchanged. #548 used it to ask whether other voices *join* a wearer coda that has just begun. Its model already contains the term tested here, and it reported that term only once, as a side coefficient.

- **Listener:** one labelled non-wearer voice (`Tag`, `REC`, `Whale`). A silence runs from the end of its coda to its next start, for at most 60 s, inside one activity cluster. #548's duplicate rule applies.
- **Cohort (primary):** #548's class *far*, codas more than 0.10 ms from the wearer's median interval. All other non-wearer codas are neither listener nor cue, as in #548's own check.
- **Statistic:** the coefficient **c**, "a wearer coda ended in (t − 2, t]", in #548's proportional hazards fit with **one baseline per voice**. The fit also holds: a wearer coda began in the last second (joining), wearer starts and other voices' starts in the last 60 s, and another voice's start in the last second. Ridge λ = 1.
- **Uncertainty:** delete-one-date jackknife of c. **Null:** #548's 499 rotations of the wearer's codas inside each cluster, same seed. **Forecast:** leave-one-date-out gain of the full fit over the fit without c.

## Gate, before scoring

The code must reproduce #548's recorded output, or the run stops as a *failed instrument*:

| Fit | Silences, starts | O, E_own (joining cue) | Coefficients |
| --- | --- | --- | --- |
| All labelled voices, one baseline per tag | 1,774, 1,617 | 275, 156.3488 | 0.711644, **−0.419522**, −0.097600, −0.065570, 0.296140 |
| All labelled voices, one baseline per voice | 1,774, 1,617 | 275, 183.5428 | joining HR 1.9233 (1.0288–3.5954) |
| Near codas removed, one baseline per voice | 1,156, 1,003 | 139, 113.5446 | joining HR 1.3766 (0.8249–2.2971) |

It also prints the primary cohort's counts, and no value of c for it.

## Verdict

- **Supported:** c < 0, p_lower ≤ 0.05, the jackknife interval of the HR lies below 1, the held-out gain is above 0, and c < 0 without the date with the most starts.
- **No shortage:** HR ≥ 0.90 with a lower limit above 0.70.
- **Inconclusive:** anything else. **Evidence gap** first, if there are fewer than 100 starts or E_own for the end cue is below 30.

**Prediction:** supported, with an HR near 0.7.

## Reported, never in the verdict

1. All labelled voices, and only the codas *near* the wearer's interval.
2. The cue window (0.25, 2] s. On tags the first 0.25 s behaves differently (#465).
3. #548's extra control for each voice's own recent rate.
4. Codas left out of the cohort end the listener's silence, in case they are the listener's own.
5. A stricter duplicate rule: any two codas of one date on two tags with the same gaps (#1081).
6. **Missed marks.** Four pairs of tags recorded together. For every coda known from the partner tag that is not the wearer's, is it marked on the wearer's tag when it arrives within 2 s after the wearer's coda ends or during it, and at other times? If fewer than 90% of the first kind are marked, missed marks are not excluded.

## What it can and cannot show

- **Supported** would mean that untagged whales start fewer codas just after a certain, different whale's coda ends than their own cycle predicts. It would not show who adjusts: a wearer that places its codas in the others' quiet spells gives the same timing.
- **No shortage** would leave the post-coda shortage without support on these tags in either direction once identities are clean.
- `Whale` is a role number within a recording. One number may cover several whales.
- The tags cannot show codas that both tags of a pair missed.

## Already seen

- #548's side coefficient on all labelled voices with one baseline per tag, −0.42 (HR 0.66), and its joining results.
- #1081's rows for these whales, and its count of codas marked on both tags of a pair: 151 of 156 non-wearer codas close to any other coda, 379 of 388 otherwise.
- The primary cohort's size: 1,106 silences, 957 starts, 137 voices, 12 dates, with 523 of the starts on 2 March 2015.
- Not seen: c with one baseline per voice, or c in the primary cohort under any baseline.

## Checks

An independent recount from this plan and #548's plan, by an agent that reads neither this scorer nor #548's code, must match every count and coefficient of the primary fit and of rows 1 to 5. The scorer runs once after the gate is pushed.
