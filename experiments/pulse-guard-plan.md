# Does disagreement now warn of an unstable phase estimate one mark later?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory

Can the discrepancy between two ways of measuring pulse spacing
warn when a third estimate will jump between marked clicks?
Interference may persist for several marks. A changing mix of
sources or ordinary persistence of phase jumps could do as well.
This is a measurement check for proposed acoustic cues. It does
not infer an animal's identity, a true pulse interval or a response.
[#120](https://github.com/DenisSergeevitch/whales2human/pull/120)
timed a later return. [#126](https://github.com/DenisSergeevitch/whales2human/pull/126)
matched peaks across archives. Here the outcome is a phase jump
within the [S120 workbook](../SOURCES.md#s120-dominica-pulse-intervals).
We inspected headers and example rows before committing this plan.

Use the pinned workbook, sheets 1–7. Within sheet, calendar day
(Excel serial) and trimmed recording name in column D, sort by TOA.
Exclude blank recording names. Drop a date/recording appearing on
multiple sheets. Use adjacent triples with unique arrival times,
both gaps in (0,2] seconds, positive phase estimates throughout
and positive cepstral and autocorrelation values on the middle mark.
Preserve missing rows as barriers when a time is available.
At the middle mark predict an absolute phase change >0.10 ms
to the next mark. Use exact decimal thresholding. Condition on
the next listed mark being close enough. Do not call missing
marks silence.

Baseline inputs are current phase, absolute previous phase change,
its indicator >0.10 ms and log preceding gap. Add absolute current
cepstrum minus autocorrelation in ms. Fit on the earliest two thirds
of eligible dates (round down), hold out the rest. Weight each date
equally and each triple within date equally. Use training weighted
population standardization, dropping constants. Minimize weighted
mean squared error plus .01 summed squared slopes, intercept free.
Clip both forecasts to [0,1] and score date-balanced Brier loss.
Compare to training prevalence and repetition of the previous flag.

Report pooled error and deletion of each date. Challenge overlap by
retaining only triples starting at indices 0,3,6,... in each sorted
recording. For an older-cue control replace the discrepancy with
the preceding mark's, refitting both versions on rows with both.
Rotate current discrepancies within sorted test recordings, zero
offset allowed, 1,999 draws with default_rng(120), fixed models,
add one in the upper gain tail with ties to 1e−12. This checks
local alignment, without preserving all feature correlations.

Abstain below 500 test triples on ten dates with both outcomes.
Retire if cue slope or gain is nonpositive. To warrant testing
fresh dates require ≥1% relative gain, better than both simple
baselines, positive on all date omissions and nonoverlapping triples,
better than the older cue and rotation tail ≤.05. Otherwise
inconclusive. Independently check counts and scores. Repeated
animals, curated recordings and prior analyses restrict inference.
