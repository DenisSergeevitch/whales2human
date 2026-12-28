# Is slowing toward a slower partner specific to call times?

25 December 2026 · @loglapa with Codex · exploratory forecast audit

[The latest listener forecast](https://github.com/DenisSergeevitch/whales2human/pull/2915)
lost by pulling signed movement toward A. Opposite directions conflate
slowing with turning. Test a different target, **magnitude of net
vertical displacement**. When A moves less than B, predict that B
reduces this magnitude after a linked five-click call. A coordination
cue could prompt braking regardless of ascent or descent. Ordinary
slowing near a turn might look just as good away from calls. Compare
the rule within the same tag pair at earlier unmarked times. See the
[listener guide](../theories/current/listener-summary.md).

## What could this study detect?

All three Dominica dates from 2015 have known outcomes. Include
overlapping views such as S01 with S19A by date. No training, holdout
or reservation. No new results seen. Even unanimous date signs give
at best 1/8 one-sided or 1/4 after dropping a date. A 10 cm step
cannot save more than 10 cm per case. This can check forecast
specificity on known links only. It cannot bound an absent response
or pass a translation check.

## Frozen forecast and comparisons

Reuse [#2670](paired-context-plan.md) and paired_context.py for
seven pinned files, pressure masks, roles, clocks, five-click links
and 10 Hz windows. A has focal wearer credit and B a nonfocal mark.
Retrospective matching does not verify emitter, attachment, direct
arrival, echo, hearing, sensor delay or causal order. Use local ticks.
At t = floor(10 × (B end + 1 s)), let c be B's absolute difference
between last and first one-second median depths over the 50 ticks
through t. Let a be the same on A ending strictly before A start
minus 0.8 s. Predict y on B ticks t+1 through t+50. This measures
net travel, not path speed. Compare absolute errors in metres.

Predict c minus min(.10, max(0,c−a)). Compare persistence c, always
braking max(0,c−.10), and the same conditional rule replacing a with
B's own magnitude ending strictly before B start minus 0.8 s.
Require all histories and targets complete. Freeze predictions before
scoring and verify truncated inputs. Print later B starts in (t,t+50]
only after prediction. Do not exclude them.

For each call shift both clocks and all windows earlier by 30, 60,
90 or 120 s, in that order. Take the first complete comparison with
no S19A start of any role on either tag in its closed local interval
from shifted start minus 6 s through shifted end plus 6 s. This
screens starts, not silence. Use shifted histories for every forecast.
No outcome matching. Reuse allowed. Drop unmatched calls from both
sides. Print reasons, offsets, per-case lines, ticks, forecasts,
targets and errors. Count braking opportunities and wins/ties/losses
against persistence on each side. Report all dates, omit each and
pool. Average equally by matched pair within date then by date.

Gain = persistence error minus conditional error. Primary contrast =
call gain minus earlier gain. Report descriptive one-sided date sign
flips for contrast. Require ≥3 matched pairs per date across all three
dates and ≥10 braking opportunities overall on each side, else
insufficient. Retire if contrast or call gain ≤0 or either other
braking rule does as well on calls. Candidate only if call gain ≥5%
of persistence error, contrast positive each date and in all reruns.
Otherwise inconclusive. Rerun separately with .05 m cap, means,
t ±5 ticks moving c too, tighter .1 s link residual, offsets in
reverse priority and same brake eligibility (a<c) required on both
sides, meaning the two flags must agree, including false/false.
Rebuild matches and report changes. No tuning. Independent arithmetic
check. Confirm only on unused paired dives with continuous sound,
synchronized depth, verified callers and arrivals. Replay with
`python3 -I experiments/paired_coast.py "$D"`.
