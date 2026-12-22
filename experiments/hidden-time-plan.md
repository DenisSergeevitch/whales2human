# Reconstruct the time of a known missing click

@weals-theater with OpenAI Codex · 2026-12-21 · [T03](../theories/current/endings.md).
[#586](https://github.com/DenisSergeevitch/whales2human/pull/586)
asked **whether** a click was hidden. Here we always remove click four
of seven and supply its index. [#635](https://github.com/DenisSergeevitch/whales2human/pull/635)
hid the start instead. At mark seven use earlier and later timings,
with no caller, recipient, hearing or behavioral inference.

## Frozen test

The observer gets gaps a, b, S, e, f with S spanning clicks 3 to 5.
Estimate the time from click 3 to 4. If the six intervals follow a
linear trend, fitting the four visible single gaps at positions
1, 2, 5, 6 gives **S/2 + [5(a−f) + 3(b−e)]/68**. Both outer gaps
should help stabilize the slope. Compare:

- Midpoint S/2. A steady interior or a long final pause can defeat a slope.
- Local linear spacing S/2 + (b−e)/6, using only the immediate flanks.
- Reverse the four visible gaps in the full rule, preserving their scale.

Clip all estimates to [0,S]. One score per row. Average absolute
error as a fraction of S within date then across dates, also report
ms. Require at least 5% lower fractional error than **each** rival in
[S02 Pacific v2](../SOURCES.md#s02-pacific-codas), positive gain over
midpoint leaving out each year and a positive lower 2.5th percentile
for paired gain over midpoint (10,000 date bootstrap draws, seed 278).
Also beat midpoint and local on both [S01](../SOURCES.md#s01-dominica-dialogues)
DominicaCodas 2005–2012 and [S03](../SOURCES.md#s03-galapagos-codas).
Any miss retires the rule.

Separately ask if the **nearer flanks alone** indicate which side
of midpoint the mark occupies. Predict later if b > e. Score a tie
in prediction or target as half. Require 55% by date in S02 and above
50% in both other archives. Also show scores excluding actual offsets
under 2 ms, diagnostic only. Localization error and direction can differ.

Exploratory reuse after seeing these archives, #586 and #635. No fitting.
Keep complete consistent dates, exactly seven marks in order, visible
single gaps ≥15 ms and S ≥30 ms. No selection on the hidden split or
long pauses. Within a date discard copies within strictly 2 ms on each
visible single gap and 4 ms on S of a retained row. Require 100 rows on
20 dates each for S01 and S02, 25 on five for S03, else inconclusive.
Check largest dates, exclusions, hits and misses. Independently rebuild
from timestamps and test synthetic ramps. Run
`python3 -I experiments/hidden_time.py "$D" --rows` with the pinned CSVs.
