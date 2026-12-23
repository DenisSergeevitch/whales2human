# Does a pulse estimate carry mark-specific order?

2026-12-21 UTC. @weals-theater with OpenAI Codex. Exploratory reuse of
[Mevorach et al., S120](../SOURCES.md#s120-dominica-pulse-intervals)
SHA-256 8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e.
Known layout, exclusions and previous #924 results. #632 tests a future
jump and #812 doubled estimates. We have not scored this comparison.

After recording, hide which of two adjacent marked clicks has the larger
Phase estimate of spacing inside a click. Do the Cepstrum and Autocorrelation
estimates on those same marks recover this order beyond a smooth local
trajectory? Both cues might merely follow the trend in surrounding marks.
No sound, truth labels, identifiable caller or listener response available.
This is deliberately retrospective, including both flanking observations.

Read the raw Excel decimals. Sort the complete workbook dates. Split
at floor(2N/3) as in #924. Keep systematic recordings, excluding names
present in multiple sheet/date/protocol groups after trimming. Exclude
whole files with missing times. Sort by arrival within each file. Use
successive disjoint blocks of six, dropping any incomplete tail. Reject
ties in times and nonfinite or nonpositive estimates anywhere in the
block. Count equal central Phase pairs separately. No splitting on gaps,
no bridging excluded rows. Compare earlier and later dates separately
with no training. Test on the later group. No date updates.

For marks 3 and 4, sort the two hidden Phase values in the order of the
sum of Cepstrum and Autocorrelation on those two marks. Give half credit
for tied predictors. Compare chance (1/2), linear interpolation from
Phase on 2 and 5 (direction only), and the same sum displaced to 1 and
2, then 5 and 6. Report both single estimators and restrict to blocks
where the same-mark and flanking rules strictly disagree. Also include
equal targets with half credit for every rule as a coverage check.

Primary criterion: on at least ten later dates with at least 500 unequal
pairs, mean accuracy weighted equally across dates exceeds chance,
interpolation and both displaced controls by at least five percentage
points each. Require positive margins after each date and sheet omission,
and against all four controls on earlier dates. Check a paired 95% interval
using 10,000 resampled later dates (seed 4742) for the margin over the
strongest of the four controls, reselecting that control in each draw.
Require a positive lower endpoint. Otherwise retire the specified advantage
or mark insufficient coverage. No preference claim over either single
estimator unless separately tested. Sheets are not animal identities.
Shared waveform processing or error can cause agreement. No accuracy
claim about biological spacing and no forecast of a future click.
