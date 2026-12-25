# T02 · Does the role that starts later catch up at click four?

@Nafarion with OpenAI Codex · 22 December 2026 · exploratory, frozen before
downloading the tables. [Parent](../../theories/current/shared-rhythm.md).
I have seen the published W03 examples and results including
[#22](../../theories/failed/click-separation.md),
[#231](../../theories/failed/within-gap-phase.md),
[#233](../../theories/failed/inside-opening.md),
[#580](../../theories/failed/paired-span.md) and
[#1027](../../theories/current/voice-dependence.md).
Here the cue is **the original start order**, regardless of subsequent
collisions, A's tempo or whether A continues. No data are reserved.

## Clock and split

One receiver per date, full annotated REC excerpts. Use the pinned
[Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) dialogue CSV
on 2014-04-16/24/29 and 2015-03-02/19/26/31 (106a 114b 119b 061b 078a
085a 090a as in the [first-click test](../first-click-clock-plan.md)).
Exclude the six spent dates, alternate tags, sensor files, WHAM clips and
reannotations. Separately score only 2016-04-12 sw103a in the pinned
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) CSV, a
previously analysed date. No fitting or tuning. Keep repeated animals,
all views and reciprocal forecasts within dates. No claim across individuals.

Use any positive local role B as target. At B3 use just the prefix through
that mark on this REC, including retrospective role and onset labels.
Require B's two gaps each in 30–300 ms with max/min ≤1.2, as in #231.
Require exactly one other row beginning within ±250 ms of B1 already
seen by B3. It must have a different positive role A, start at least
10 ms apart from B1 and at least 50 ms before B3. Reject any of A1,
B1–3 within 2 ms inclusive of a different row's mark already seen.
Do not condition on a later A click or on the final length of either row.
Roles need independent localization for an animal claim. With timing
alone this tests only labelled arrivals, with unknown movement and paths.

## Forecast and decision

Predict B3 to B4 by the mean M of B's first two gaps. Shared activity or
a stereotyped internal rhythm could explain close starts without correction.
If A started first, predict M minus 5 ms, otherwise M plus 5 ms (step
scale of #22 and #231). Compare also to repeating B's last gap and to
two fixed shifts of M by ±5 ms irrespective of order. Score only a marked
fourth within 500 ms with no different row's mark within 2 ms of B4.
Count missing, late and contested outcomes separately by sign. None implies silence.

Average absolute error first within date then equally across scored S01
dates. Require ≥30 scores on ≥4 dates, ≥10 per sign, ≥1 ms saved vs M,
positive savings for each sign separately and after dropping any date,
and lower error than all other baselines. Rotate signs cyclically among
scored B rows in start order (row breaks ties) within REC and B role.
Use 9999 independent sets of uniform offsets including zero, sorted keys,
Python Random(42). Require upper tail (1 + gains ≥ observed)/10000 ≤.05
and ≥20 scores in mixed blocks. This tests alignment conditional on fixed
opportunities, not causal significance. Report date sign flips for uncertainty.
For S19A require ≥10 scores, both signs and ≥1 ms saved vs M for extension.
Insufficient coverage leaves generalization open. A loss retires this
step on that sample. No threshold search.

Stress tests on S01: include contested outcomes, require A1 by B2,
move non-role-1 starts ±2 ms relative to role 1 and rebuild, and check
whether B's second gap already moved in the predicted direction vs its
first. Check decisions from truncated input. Bound best possible gain for
**any** common nonnegative step up to 30 ms by evaluating the breakpoints
of absolute loss, as a diagnostic only. Verify main counts and errors
independently from source. Replay with Python 3.11+ via
`python3 -I experiments/onset-order/score.py S01.csv S19A.csv --details`
including source row locators, exclusions and all misses.

## After scoring · sensitivity only

The main loss was 1.799 ms. SQL already reproduced both panel scores.
I saw that 40 S01 pairs scored in both directions and 32 of them shortened
both gaps. Check equal weighting of unordered pairs within day, keep
just one direction per pair in turn and inspect the change in absolute
separation from click three to four. Show the two known W03 examples.
These descriptions use outcomes for selection and make no new forecast.
