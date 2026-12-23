# W03 lag check · plan

Owner: unassigned (local branch `w03-lag-check`, prepared by Claude Code). Status: **exploratory sensitivity analysis**, written before running the script below.

## Question

[W03](../discoveries/paired-starts.md) reports that 3 of 4 opportunities with a start lag under 250 ms both changed to split fives, against 0 of 15 farther apart. The 250 ms cutoff was chosen after seeing the data, and moving it to 300 ms gives 3 of 8. Does the association between a short lag and a joint change survive (a) a cutoff-free score, (b) a null that keeps each recording's number of joint changes fixed, and (c) dropping each recording? Separately, is the headline "negative margin" (later voice began before the earlier voice's click two) informative beyond the lag, or does it follow from the split-five definition?

## What is already seen

I have read all 19 rows of [paired-starts.csv](paired-starts.csv), including lags, margins and outcomes. Everything below is therefore exploratory. It reuses the same recordings and can only test the robustness of W03, not replicate it.

## Units and fixed choices

- **Acoustic distinction.** Joint change to a split five (`both_split` = 1) versus not.
- **Caller / recipient.** Earlier / later local voice in each opportunity, as assigned in W03. Roles are local to a recording. No identity claims.
- **Unit.** The opportunity (19). Also reported per recording (5) and date (4). Some opportunities share a call (rows 1911–1915), so they are not independent.
- **Score.** AUC: probability that a joint-change opportunity has a shorter lag than a non-change one (ties count half).
- **Null.** Exact enumeration of all reassignments of the joint-change labels *within each recording*, keeping each recording's count fixed. One-sided p = share of reassignments with AUC ≥ observed.
- **Leave-one-recording-out.** Recompute AUC with each recording removed (skip if no positives or no negatives remain).
- **Margin check.** The earlier call's first gap is recovered as `lag − margin`. For every non-change opportunity, recompute its margin as if the earlier call had each of the three observed split-five first gaps. Count how many would then be negative.

## Failure conditions (fixed now)

The short-lag association **fails** this check if the within-recording exact p ≥ 0.05, **or** any leave-one-recording-out AUC falls below 0.75. The margin sign is judged **not informative beyond lag** if at least two non-change opportunities would have a negative margin given a split-five first gap.

## Strongest rival

Both voices switch at the same bout transition (shared context, e.g. a group-wide change of coda type), and calls are denser there, which shortens lags. This table cannot separate that from a reaction. A pass here only means the association is not an artifact of the cutoff or one recording.

## Command

```sh
python3 -I experiments/w03_lag.py
```
