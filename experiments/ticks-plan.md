# Can a clock that allows skipped beats locate the sixth click?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

At click five, use only the first four marked intervals to place
three 20 ms windows for click six. If some gaps span two or three
beats of a common shorter clock, these windows should outperform
windows based on typical or recent spacing. Irregular rhythms may
make the extra freedom fit past clicks without helping on the next.
[#84](https://github.com/DenisSergeevitch/whales2human/pull/84)
tested timing compensation and
[#586](https://github.com/DenisSergeevitch/whales2human/pull/586)
tested a hidden click. A hit here locates a recorded continuation.
It cannot demonstrate missing clicks, a caller, echo rejection,
a listener or a perceptual beat.

Use [Hersh et al. S02 v2](https://osf.io/download/9hwmj/?version=2)
and separately [Beguš S03](https://osf.io/download/tgn2u/), SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
and `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
Timing and eligibility have been examined extensively on both
archives. No training. Check complete dates and unique (date, grpvar,
coda_number) or (date, codanum). Respect nclicks where given.
Require the first four gaps ≥30 ms. Count issued forecasts and
unavailable fifth gaps separately. Score if a positive fifth gap
is marked. Longer follow-up and final length are hidden.

Fit a period p by minimizing the sum of squared residuals g_i − m_i p
over four integer multipliers m_i in {1,2,3} with at least two ones.
For each vector use p = max(30 ms, sum(m_i g_i)/sum(m_i²)). Break
ties by smaller sum of multipliers then lexicographic vector.
For each rule mark a hit for gap five within 10 ms inclusive of p,
2p or 3p. Compare to the same windows using the arithmetic mean
(all multipliers one), median, and fourth gap alone. The window
budget is identical. Repeat on openings where the fitted multiplier
vector includes a skip. Challenge by shuffling fitted periods among
scored calls in the same date and same quarter-octave band of the
median gap (floor of four times log2 of seconds), 999 times.

Average hits by date then equally over dates. Report date scores,
examples, 10,000 paired date bootstrap draws, each date omission
and independent arithmetic. Reselect the best simple rival on each
resample. Require ≥50 targets on ≥8 dates in each archive. With
support, nonpositive gain in either archive retires the skipped-beat
forecast. To advance require ≥.05 higher accuracy than the best
simple rival in both, positive lower 95% limits and gains after all
omissions, higher accuracy than 95% of shuffles, and positive gain
in the skip subset with ≥20 targets in each. Otherwise inconclusive.
