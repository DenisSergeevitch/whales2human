# Is a recording day shared across call lengths?

@weals-theater with OpenAI Codex · 2026-12-21 · [T02](../theories/current/shared-rhythm.md).
Hide all five-click rows of a day, including their count. After
observing its longer calls, can their departures from past dates
recover the missing group? #625 tested the first day of a season,
#680 and #690 tested clan and site libraries, #743 set forecast
width on individual calls. Here four competing day-level mechanisms
predict different properties of a fully masked length class.

Use pinned [S01–S03](../SOURCES.md#s01-dominica-dialogues) catalogues,
S01 DominicaCodas 2005–12, S02 v2 primary, S03 separately. Require
complete consistent dates, 5–10 marks, every gap ≥15 ms. Drop later
same-day same-length rows within 2 ms inclusive on each gap of any
retained row. Split by S02 location or S01 clan. S03 one series.
Only score groups with ≥3 fives and ≥3 longer rows and three earlier
such dates in the series. Conditioning on support can bias frequencies.
No future date, type label, IDs or coordinates. Raw lengths and date
support seen, no tests yet. Exploratory reuse. No claim of identity,
source separation, hearing, continuous coverage or a listener.

For each quantity let A be the five-click summary and B the six to ten
summary. Forecast A today by its three-date past mean plus half of
today's B minus its own three-date past mean, i.e. add
0.5 × (B today − B mean). Compare no update, repeating A on the last
date and the same update using last date's B in place of today's.
Use the same three immediate qualifying past dates, irrespective of
year. Average groups within date then dates equally.

- H1. Common motor pace shifts the median log first gap. Score
  absolute log error.
- H2. Shared final emphasis shifts the fraction with last gap ≥1.3
  times penultimate. Score squared error of that fraction.
- H3. Mixing tempos changes their dispersion. Predict the mean
  absolute difference between log first gaps over all unordered
  pairs within each length class. Score absolute error.
- H4. A shared tendency to stop after each click shifts the fraction
  ending at five among all 5–10 rows with the fraction ending at six
  among 6–10. Clip H2 and H4 forecasts to [0,1], H3 to nonnegative.
  H4 uses squared error. This concerns the distribution truncated at ten.

For each H independently require ≥5% lower loss than every rival in
S02, still better than no update without each year and without GAL,
and better than no update in S01 and S03. Require 30 dates in S02,
ten in S01, five in S03 and ten in each Pacific omission. A supported
miss retires the H, missing necessary evidence otherwise inconclusive.
Report 10,000 paired date bootstrap draws (seed 813), dates per area,
counterexamples and independent calculation. Overlapping histories
and changing clan composition limit inference. Replay
`python3 -I experiments/date_transfer.py "$D" --rows`.
