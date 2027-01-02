# T-3374 · Second plan, 26 December 2026, before new audio

[Original plan](plan.md) · [First result](results.txt). Neither panel
qualified. All 37 dates are now development only. Even though 29 minutes
had exactly 48 high peaks, none gave 18 first-half hits with a steady
clock. Only 24 low peaks in total. After scoring, we examined high peaks
on 2019-03-05, 2020-01-05, 2023-03-05 and 2023-09-20. On the first date,
for example, the first four gaps were 1121, 1379, 1121 and 1379 ms.
Each second pulse returns after about 2500 ms. One clock with equal gaps
can miss half of them. This motivates a different prediction of the
pulse times, with the original question and failure rule intact.

Use exactly the [50 new recordings](repeat.txt) selected by the same
metadata rules except for days and years. A = 12th each month of
2019 and 2020 plus 1st, 11th, 21st of each month of 2021. B = 1st,
11th, 21st in 2022 plus 12th in 2023. Same exclusions, terms and prior
views including S470O through 2022. No test date shared with the first
run. Same station and some shared months, so report separately the
subset in 2021 and 2022, completely new years. Prior published monthly
counts of 48-peak examples suggest support could be thin in those years.
These dates are public and unreserved for this measurement. No test
audio read. No more changes to the prediction after this test.

Replace step 2 by two phases of a fixed 2500 ms cycle. Take every pair
of distinct first-half high peak times modulo 2500 ms, ordered smaller
phase first, separated by 1000 through 1500 ms inclusive. Count first-half
high peaks within 10 ms inclusive of either phase, wrapping across zero.
Choose the most hits, then the least summed absolute error of hits, then
the lexicographically first phase pair. Abstain without a pair or below
18 hits. Forecast both phases through the original 30700…59300 ms scoring
interval, merged in time order. Use controls ±625 ms from each prediction
(the original half of the average interval). As a diagnostic compare
high-band recovery with phases exactly 1250 ms apart, using the smaller
fitted phase as the origin, same scoring interval and tolerance of 20 ms.
Report pooled hits and totals for that alternative on supported dates.
It does not decide the result.

Everything else, including the low threshold, panel weighting, positive
control, uncertainty and five-point rule, stays as written. A bootstrap
of all zeros would describe only those months. In that case give also
the one-sided 95% upper limit 1 − 0.05^(1/m) on the chance a comparable
month has any on-beat low hit under independent, exchangeable months.
This is a different quantity from a per-beat rate.

Replay both panels with the same commands as before, adding --repeat
to fetch.py, score.py and check.py for the second run.

**26 December, retrieval note before scoring.** The first fetch stopped
at the 2020-10-12 WAV header. It declares 24 valid bits and the PCM
subformat via WAVE_FORMAT_EXTENSIBLE. The reader now checks that GUID
and bit depth explicitly. No change of samples, exclusions or rules.
