# T02 · Four tests inside repeated calls

2026-12-22 · @Nafarion with OpenAI Codex. Exploratory after local
return analysis (587/718 repeats at eight seconds and known short
gaps), #1571, #73, #708 and #950. Same seven S19A development
dates, role 1, S01 section crosswalk, #1287 omissions, no new dates.
Do not infer names for other roles. Freeze before scoring dynamics.

Use consecutive wearer calls in REC, positive previous-end to
next-start gap <=8 s. Run means same guy_coda_type and physical
click count. Break at missing or tiny gaps (<10 ms after zero
collapse). No bridging. For forecasts require three calls already
in run. At the current marked end predict a different type next,
conditional on an eligible next call. Exclude unusable next calls.
A changed count alone breaks history but is not a type switch.

1. Acceleration. For maximal observed runs of at least three fit
slope of log mean interval against ordinal position. Require >=1%
shortening per step (median run slope within date, equal dates),
negative on most dates and >55% of runs negative. Also report
first vs last, strictly decreasing and start-to-start cadence.
2. Cumulative warning. Add tempo slope, log pace change since first
and RMS centered log-gap displacement from first to context.
Context: current type, click count, current log mean gap, run length,
previous wait, number of other starts in previous eight seconds.
3. Instability. Compare latest vs preceding RMS centered log-gap
step between successive calls. Require larger increase before
switches than repeats within day and type on most paired dates.
Also add latest step and difference to context.
4. Other role leads. At current end take latest other call completed
within eight seconds and immediately previous completed same local
role in REC within eight seconds of that call's onset (end-to-start,
positive). Compare added type change and absolute log mean gap
change vs context plus their recency, spacing and previous type.
Check same-type pace separately and describe the broader risk
set after one wearer call. Keep all information before forecast.

Leave one day out, train-standardized ridge penalty 10 with free
intercept, clip to [0,1]. Require .002 equal-day Brier reduction
with gains on most days, 20 switches and at least four days with
both outcomes. Check grouping both FORK dates, drop-one-day
refits, five and twelve seconds and alternate tree labels. These
are tests of annotation sequences with overlapping histories,
not prospective replication, real-time listening or causation.

## After primary results

62/116 negative slopes, 25/329 switches, 13/180 after matched
other-role histories. Drift and instability both raised loss.
Test one forecast per run (at third), compare training prevalence,
unscaled binary columns and pooled calls to equal-day scores.
Check how often a new other cue actually arrived during the
current series or since its predecessor ended. For cue reuse
retain only first forecast per cue. Also restrict to no overlap
(cue completed before current onset). Check 1+1+3 separately.
Reconstruct clocks and histories using decimal times and compare
with augmented least squares. No additional dates or primary tests.

## After reconstruction

Training prevalence beat all full regressions. As a model-free
diagnostic, tabulate switch fractions by sign of fitted tempo
slope, increase in shape movement, and exact position three,
four or five, six or later. Check within-day and type differences
for the two signs, a one-predictor prevalence update smoothed
with 10 training pseudo-observations at the overall rate, and
condition the other-role type change on refreshed evidence.
These are post-score summaries, not additional primary claims.

After the position gradient appeared, compare position three vs
six or later within type and day, estimate coverage of each
position by counting all observed prefixes, and show the dominant
type alone. Keep missing next calls separate from switches.
