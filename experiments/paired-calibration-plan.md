# Can final-gap timing improve reversal risk learned on other dates?

25 December 2026 · @loglapa with Codex · exploratory forecast audit

[#2935](https://github.com/DenisSergeevitch/whales2human/pull/2935)
raised reversal risk by ten points when the fourth gap exceeded the
third. Its movement forecast already overpredicted reversal. The raw
4/44 versus 5/79 difference might reflect movement mix or date. If
the ending carries information about a transition, letting both sign
and size depend on other dates should lower squared probability error
relative to fitting movement alone. Compare a broken timing link too.
See the [listener guide](../theories/current/listener-summary.md).

## What could this study detect?

The nine known reversals come from only two dates. All outcomes and
#2935 counts known. No new fitted scores seen. Keep all simultaneous
views, S01, excerpts and reannotations together by date. Train on two
whole dates and predict the third, three times. No unused holdout or
reservation. Folds share training data and may share whales. Even
three favorable date signs give at best 1/8 one-sided, 1/4 without
one. This can check whether the ranking survives replacing the fixed
probabilities. It cannot exclude a response or pass a translation check.

## Frozen cohort

Use [T-2670](paired-context-plan.md) and [helpers](paired_context.py)
with the same pinned S19A CSV and six S06 v2 prh10 files.
Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available

Use repaired 10 Hz pressure via tools/s06.py (faults and end).
Keep half-open seconds from zero through upper bounds 35538, 36143,
36851, 32423, 31504, 29500 in listed tag order except 091b starts
at 5373. Mask tick 163460 on 078c and 64320 on 091a. Require both
tags agree on fourth gap strictly longer than third (tie false).
Issue at t = floor(10 × (B end + 1 s)). Displacement is last minus
first one-second median depth over 50 ticks ending inclusively at
t−100, t−50, t and t+50 (w,b,c,y). Exclude incomplete windows and
zero b or c. The event is c*y < 0. The high-risk class is abs(c)<.50 m
or b*c<0. Earlier control substitutes (w,b,c) for (b,c,y) and refits,
so its target includes the call. Forecast from truncated histories
and check changing test outcomes cannot alter predictions. Report later
B starts in (t,t+50] after prediction only.

## Forecasts and decision

For each test call take the n training calls of its risk class with
s events. Predict p=(s+.5)/(n+1). Among those matching its gap flag
let m be count and r events. Predict q=(r+10p)/(m+10). Ten equivalent
observations limit changes from sparse cells. Empty cells inherit p.
Use exact fractions for decision arithmetic. Compare also pooled
training risk ignoring movement (same half-count formula), #2935's
fixed .40 high and .10 low with and without the .10 flag increase,
and q refitted with flags shifted one eligible call cyclically within
each B tag in both train and test (previous by B start then line,
singleton unchanged, retrospective diagnostic).

Average Brier errors equally within test date then equally by date.
Gain = error of p minus error of q. Report counts and exclusions,
training cells, each case with lines, times, histories, probabilities,
events and losses, wins/ties/losses, dates, each test date omitted
without refitting, pooled scores and descriptive date sign flips
at least observed gain. Refit separately with means, t ±5 ticks,
.1 s clock tolerance, prior weight 2 or 50 instead of 10 and
requiring abs(y) ≥.10 m for reversal (also earlier target). Report
membership changes and gains.

Require both flags on all dates and ≥20 per flag overall else
insufficient. Retire if gain ≤0 or q fails to beat pooled training
risk or rotation. Candidate only if gain ≥5% of p error, exceeds
earlier gain, beats both fixed forecasts and stays positive each
date and rerun. Otherwise inconclusive. No tuning. Independent
arithmetic check. Confirmation needs unused paired dives with
continuous sound, synced depth and verified callers and arrivals.
Replay with python3 -I experiments/paired_calibration.py "$D".
