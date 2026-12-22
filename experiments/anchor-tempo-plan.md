# Does the first day's tempo correction carry across forms?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory after a pilot

**Known before this plan.** The local screen “tempo-calibration”
(item 43, pilot script pacific.py, function tempo, output pacific.log)
used the same [S02 v2](../SOURCES.md#s02-pacific-codas) dates and labels.
On 510 date and form combinations in 20 area and clan pairs, mean
absolute log error was .237942 for one multiplicative shift, .195410
without adjustment and .276288 for an additive duration shift.
The multiplier lost to no adjustment under each clan omission.
No alternative first-day form tied for top count on usable comparisons.
Repeat this known failure. The added test asks whether **agreement
across other forms** supplies a better correction than one noisy form.
No independent observations are reserved.

[#1122](https://github.com/DenisSergeevitch/whales2human/pull/1122)
tested ranks between Dominica units. [#1149](https://github.com/DenisSergeevitch/whales2human/pull/1149)
tested normalized clan contrasts. [#1192](https://github.com/DenisSergeevitch/whales2human/pull/1192)
hid long type frequencies in each area's first year. Here predict
the absolute median duration for another form within one labelled clan.
No caller identity, recipient, reception or action is identified.
Duration may help define the types. Survey composition or local labelling
could mimic shared tempo.

Use the original Hersh et al. Pacific table. Verify the digest. Follow
T-1149 for full dates consistent with year, known area, clan and type,
3–10 clicks, positive intervals, and same-day, same-length later copies
strictly within 2 ms on each gap in file order. Repeat retaining copies.
Print the date inventory. Sum gaps. Use count and code as the form.
For each area and clan use its first retained calendar year together.
For each form take the median duration across all calls in strictly
earlier years in other areas of the same clan. No other current-year
observations in that reference.

At the end of the first observed local date in this area and clan, choose
the common form with most first-day calls, resolving ties by count then
code in ascending lexical code order. Its first-day to reference ratio
multiplies the historical median of every other form with a reference.
Also add the anchor's duration difference instead. For the pilot replay
require a positive additive prediction, repeat the matched-frequency
control if available and disclose exclusions. The target is the local
median of each other form on each later date that same year, conditional
on that form occurring. Weight date and form combinations equally within
each area and clan pair, then pairs equally.

**Additional test after the pilot.** For each target exclude both the
target and the top form from first-day common forms. Require at least
two remaining forms. Use their median log ratio to predict the target's
log duration. Score absolute log error against both no correction and
the top-form multiplier on exactly this support, regardless of additive
validity. Also compare to the mean error from choosing one of the
remaining forms uniformly. Require at least eight area and clan pairs,
four areas and three clans. Otherwise report insufficient coverage.
Expect at least .01 improvement over all three controls, positive after
each single test-area and clan omission. Failure of any comparison
retires this rule on supported data. Preserve the pilot failure.

Report paired area bootstrap bounds (4,999 draws, seed 1192, retain
the pair weighting), per-pair counts, errors and the largest excess
loss. Repeat the calculations separately. These reused surveys and
overlapping reference pools limit uncertainty estimates.
