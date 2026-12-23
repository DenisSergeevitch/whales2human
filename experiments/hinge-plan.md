# Does the longest gap locate a single spectral change?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

At the fourth annotated click reveal only that the first four a/i
codes have exactly one change, its direction and the three intervals.
Can the longest gap identify which adjacent pair straddles the change?
A long interval might separate two kinds of marks. Alternatively,
both the interval and the switch may favor the same ordinal position.
This is masked reconstruction. Labels may depend on the entire
coda. No caller, listener or direct sound path is identified.

Use [Beguš S03](https://osf.io/download/tgn2u/), SHA-256
`7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
Dates and codes have been repeatedly studied.
[#639](https://github.com/DenisSergeevitch/whales2human/pull/639)
forecast a fourth code from the first two gaps and
[#679](https://github.com/DenisSergeevitch/whales2human/pull/679)
forecast a fifth from repetition. Here the presence of a switch is
given and only its location is hidden. No estimate of switch prevalence
or of a future response follows from this comparison.

Check unique (date, codanum), valid dates, three positive finite gaps
and four initial a/i characters in autovpkcodastr. Require one
transition among those four. Ignore later positions. Fit on the
earliest 12 dates, score the other 11. The reference guesses the
most common switch position in training for the known direction.
Break ties by sharing credit equally among tied positions. Compare
longest, shortest, training mode and uniform (one third credit).
Challenge the cue by permuting gap triples among test calls within
date and direction 999 times, retaining switch locations.

Average correct credit within date then equally across dates.
Report each date, both directions, individual misses, a leave-one-
date-out range, paired percentile limits from 10,000 test-date
resamples and an independent calculation. Require ≥40 test calls
over ≥7 dates and ≥10 examples per direction on each side of the
split. With support retire the longest-gap locator if its gain over
the mode is nonpositive. To advance require ≥.05 extra accuracy,
positive lower 95% limit and gain after each date omission, better
accuracy than shortest and uniform, and higher score than 95% of
shuffles. Otherwise inconclusive. A positive result would need
new recordings and labels made independently of pacing.
