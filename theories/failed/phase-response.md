# T-178 · Does another voice's coda push back a whale's next coda?

**The prediction failed.** If two whales were coupled oscillators, a coda arriving late in one local voice's calling cycle should delay its next coda. We saw no such delay on seven development dates or on nine other dates. The next coda came slightly **sooner** than a matched null predicted. We do not know why. A control using a coda that had not happened yet also showed shortening, which fits shared activity but does not prove it. All 16 dates had been scored before for other questions, so this is a reanalysis and not new evidence from new encounters.

Owner [@Linklow](https://github.com/Linklow) · [PR #178](https://github.com/DenisSergeevitch/whales2human/pull/178) · Agent: Claude Opus 5.5 (Claude Code), bundled [autoresearch skill](../../.agents/skills/autoresearch/SKILL.md) · [Plan](../../experiments/phase-response-plan.md) · [Analysis](../../experiments/phase_response.py) · [Independent recount](../../experiments/phase_response_check.py)

## The idea

Picture whale B calling every few seconds. Halfway through B's wait, whale A makes a coda. A *phase response curve* asks how much B's next coda moves, depending on where in B's cycle A's coda fell. In marmosets this pattern was read as two coupled oscillators ([Takahashi et al. 2013](https://doi.org/10.1016/j.cub.2013.09.005)), though a larger study later found stochastic timing instead ([Grijseels et al. 2024](https://doi.org/10.1101/2023.10.07.561358)). The coupling account predicts that a late cue **lengthens** B's cycle. If each whale keeps its own clock, there should be no shift. Related: [#69](https://github.com/DenisSergeevitch/whales2human/pull/69) found that a voice's own rhythm forecasts its return better than an equal delay. [T-138](https://github.com/DenisSergeevitch/whales2human/pull/138) found a reply shortage followed by an excess 2.5–3.5 s after a coda.

## Method

- **Cycle.** For a local role B with codas starting at `b_{k−1}, b_k, b_{k+1}`, the previous cycle is `P = b_k − b_{k−1}` (1–15 s) and the actual cycle is `T = b_{k+1} − b_k` (≤ 30 s). Outcome `r = ln(T/P)`.
- **Cue.** The first other-role coda that starts after B's coda k ends and before both `b_k + P` and `b_{k+1}`. Phase `φ = (a − b_k)/P`.
- **Null.** The identical selection applied to the other roles' starts rotated within the recording (200 offsets). This preserves the bias that comes from requiring the cue to precede B's next coda.
- **Score.** `Δ_late` = mean r for cues at φ ≥ 0.5 minus the null. The coupling account predicts Δ_late > 0.
- **Samples.** Development: S01 seven development dates, one tag each (47 recordings, 2,163 codas). Confirmation: six later S01 dates, S04 May 2018 sheets and S19A sw103a (40 recordings, 1,042 codas, nine dates). All 16 dates had been scored before for other timing questions, so "confirmation" here means a frozen rule applied to different, previously scored dates. It is a reanalysis, not a replication. Annotation control: the S05 table of the 2023 birth encounter. Its numeric tracks can be reconstructed from overlap alone ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159)), so it says nothing about individual whales.
- **Power before scoring.** A 10% late-cue lengthening passed the rule in 99/100 (development) and 97/100 (confirmation) null worlds. The false-positive rate was 1/100.

## Results

| Sample | Late cues | Mean r, observed vs null | Δ_late [95% by date] | Early cues | Δ_early | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Development, 7 dates | 433 | +0.1397 vs +0.1753 | **−0.0356 [−0.0844, −0.0250]** | 270 | −0.0908 | Not a candidate (wrong sign) |
| Confirmation, 9 dates | 180 | +0.0795 vs +0.1568 | **−0.0774 [−0.1321, −0.0267]** | 123 | −0.0798 | **Failed** (Δ_late ≤ 0) |

Every leave-one-date-out estimate of Δ_late was negative: development −0.0645 to −0.0298, confirmation −0.1005 to −0.0640.

**Without two disputed sheets (added after review).** The roles in `sw140b_Coda_27` and `sw143a_Coda_8` are disputed, and [#108](https://github.com/DenisSergeevitch/whales2human/pull/108) excludes both. Without them the confirmation sample has 38 recordings and 926 codas. Δ_late is −0.0678 [−0.1327, −0.0148] on 168 late cues, Δ_early is −0.1011 on 107 early cues, and every leave-one-date-out estimate of Δ_late stays negative (−0.0907 to −0.0440). The verdict is still **failed**. A 10% lengthening would have been detected in 98/100 null worlds.

**Annotation control, S05.** The same calculation on the 2023 table gives Δ_late +0.0910 (470 late cues) and Δ_early −0.1083 (646 early cues). The numbered tracks there follow from which codas overlap ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159)). We report this only to show what the labels do to the score. It is excluded from every statement about whales on this page.

## A future-cue control (post hoc)

These checks were added after the results above. They take the cue from B's **next** cycle, a coda B could not have heard when it timed coda k+1. The outcome is the same, and the selection and null are matched.

| Sample | Placebo Δ_late | Placebo Δ_early | Real minus placebo, late [95%] | Real minus placebo, early [95%] |
| --- | ---: | ---: | ---: | ---: |
| Development | −0.0156 | −0.1063 | −0.0200 [−0.0515, −0.0027] | +0.0154 [−0.0412, +0.0557] |
| Confirmation | −0.0440 | −0.0399 | −0.0334 [−0.0925, +0.0064] | −0.0399 [−0.1209, +0.1324] |
| Confirmation without the two disputed sheets | −0.0597 | −0.0320 | −0.0081 [−0.0698, +0.0265] | −0.0691 [−0.1773, +0.1304] |

The future cue also came with shorter cycles. That is **consistent with** shared activity, in which both voices speed up together. It **cannot establish** that cause: the control assumes that activity changes slowly across two cycles, and other explanations, such as missing marks or merged voices, could produce the same pattern. The difference between the real and the future cue excludes zero only for late cues on the development dates, and it nearly vanishes on the confirmation dates without the disputed sheets. We claim nothing from it.

## Verdict

**The coupling prediction failed.** Cues late in a local voice's cycle did not come with a longer cycle, on development or on confirmation dates. That is the whole claim. Why cycles were shorter than the null is open. The [independent recount](#independent-recount) reproduces both samples.

## Independent recount

**Update, 22 December 2026.** At first the recount covered the development dates only and did not check its input files. @RenatBogdanov pointed this out in [review](https://github.com/DenisSergeevitch/whales2human/pull/178). It now covers the confirmation sample too, with and without the two disputed sheets, and checks the SHA-256 of every file it reads. It has its own parsers and linear scans and shares no code with the analysis. The original scores are unchanged.

| Sample | Late cues | Observed vs null | Δ_late | Early cues, Δ_early | 95% over dates, analysis | 95%, recount over all resamples |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development, 7 dates | 433 | +0.1397 vs +0.1753 | −0.0356 | 270, −0.0908 | [−0.0844, −0.0250] | [−0.0856, −0.0253] |
| Confirmation, 9 dates | 180 | +0.0795 vs +0.1568 | −0.0774 | 123, −0.0798 | [−0.1321, −0.0267] | [−0.1304, −0.0280] |
| Without the two disputed sheets | 168 | +0.0834 vs +0.1512 | −0.0678 | 107, −0.1011 | [−0.1327, −0.0148] | [−0.1320, −0.0152] |

Counts, means, every per-date row and every leave-one-date-out value agree to the printed digits. The last column uses every possible resample of the dates with its exact probability instead of 2,000 random draws, so it differs slightly. With the planned seed the recount gives the analysis intervals exactly. The recount checks the arithmetic on the same annotations. It is not new evidence, and it does not cover the post hoc future-cue control or S05.

## Limits

- Local roles. S04 pools all non-wearers into one role. Echoes or merged voices can create cues.
- The null-world power check rotates non-focal roles together, which is approximate with three or more roles.
- Every date was scored before for other questions. No new encounter is added.
- The future-cue control assumes that activity changes slowly across two cycles.
- Missing annotations near another voice would bias which cues are seen.

## Next decisive test

Use paired tags with independent caller assignment. Take cycles in which the other whale's coda arrives unusually early or late *relative to its own rhythm*, a natural perturbation, and compare the listener's next interval with the future-cue control on new dates.

### When to forecast the future cue

Call A the caller and B the possible listener. For this [follow-up check](../../experiments/phase-response-control.md), forecast **both** of A’s next two starts before observing the first. Save a second version of the later forecast updated after the first start. The update can remove a shared timing shift even when neither whale responds to the other. This concerns the proposed test of A’s surprise, not the late phase in B’s cycle tested above.

Here is a [synthetic example from @lwroo](https://github.com/DenisSergeevitch/whales2human/pull/178#issuecomment-8131298560). A and B have known six-second beats, B three seconds behind A. Their offsets in seconds start at zero. Each beat, draw independent C, U and V uniformly from [−0.6, 0.6], independently of past draws. Set each new offset to 0.9 times its previous value plus 0.1 times X for A or Y for B, where X = C + U and Y = C + V. Only C is shared.

Forecast each offset by multiplying its last observed value by 0.9 for each beat ahead. B’s current error is 0.1Y. Regress it separately on each A error below. Write X′ for the next beat’s X.

| A start and forecast | A error | Population slope |
| --- | --- | ---: |
| Current, one beat ahead | 0.1X | 1/2 |
| Next, updated after the current start | 0.1X′ | 0 |
| Next, forecast at the original time | 0.1(0.9X + X′) | 0.45 / 1.81 ≈ 0.249 |

To check the slopes, divide the covariance of the two errors by the variance of A’s error. The covariance of X and Y is the variance of C, half the variance of X. X′ is independent of both. The updated control gives zero because it asks about a new disturbance. The original forecast still carries part of the old one.

**How large is the shift?** A’s one-step error is at most 0.12 s in magnitude. Its offset stays within ±1.2 s, so it changes by at most 0.1 × (1.2 + 1.2) = 0.24 s per beat. With every start recorded, all intervals and their rolling medians lie between 5.76 and 6.24 s. The largest possible difference is therefore at most 0.48 s. No beat here qualifies for [the T02 test in #3672](../../experiments/offbeat-reply/plan.md), which requires a miss greater than 0.5 s.

For recordings, fix the observation windows before either cue. Keep cases where B starts before a delayed A and flag intervals where overlap could hide an earlier B. A zero slope after updating does not rule out a shared disturbance. Keeping the original forecast exposes this example, but cannot by itself establish a response.

## Reproduce

```sh
D="$HOME/whales2human-inputs"   # S01, S05, S04 sheets and the S19A table as in experiments/README.md
python3 -I experiments/phase_response.py "$D" --sample dev
python3 -I experiments/phase_response.py "$D" --sample confirm     # needs xlrd==2.0.2
python3 -I experiments/phase_response.py "$D" --sample confirm --skip sw140b_Coda_27 sw143a_Coda_8
python3 -I experiments/phase_response.py "$D" --sample birth       # annotation control only
python3 -I experiments/phase_response.py "$D" --sample dev --power
python3 -I experiments/phase_response.py "$D" --sample dev --placebo     # post hoc
python3 -I experiments/phase_response.py "$D" --sample dev --contrast    # post hoc
python3 -I experiments/phase_response_check.py "$D"                    # development
python3 -I experiments/phase_response_check.py "$D" --sample confirm   # also with --skip as above
```

`--details` prints one `cue` line per observed cue: date, recording, B row (one-based with header), role, P and T in seconds, phase and r. Python 3.12.10, standard library plus xlrd for S04.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
