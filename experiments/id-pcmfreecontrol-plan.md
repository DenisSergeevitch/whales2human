# Does the unfitted quartet contrast depend on the 2–5 ms band?

Exploratory @alitsvin / Codex after pcmfree 20798006e. #1399's
[shifted-window follow-up](id-pulse.md#exploratory-follow-ups-after-the-primary-report)
already compared 2–5 and 5–8 ms in a supervised classifier with
timing. It failed specificity. Here test only the same-type anonymous
four-clip assignment with no training or timing features. The three
unmixed and seven unrestricted strict cell outcomes for 2–5 ms were
seen. Use one fixed control, 5–8 ms, no search.

Verify #1519's joint digest of all 362 local S07 44.1 kHz mono
16-bit WAVs. Use all 231 #1754 clips, frozen #2144 local anchors.
Reproduce x9–38 to absolute tolerance 1e-12 before computing control
scores or stop. Every window is exactly [anchor−88, anchor+353).
Demean samples, take absolute autocorrelation divided by full energy
(zero for silence), average curves over marks per clip, then maxima
per 0.1 ms bin using floor(lag * 10000 / 44100), bins 20–49
(lags 89–220) and 50–79 (221–352). The same window supports both.
Independently center each profile and L2-normalize, zero for flat.
Require replication of every strict pcmfree cell credit within
1e-12 before scoring the adjacent band.

Use [pcmfree's exact weights, paired contrasts and controls](id-pcmfree-plan.md)
on the identical strict equal-count and valid-type quartets, with and
without mixed original components. Same 1e-10 half-credit ties.
Report support, credit in both bands, difference, duration, equal
name-pair and date-pair means, omitting each date, name and name
pair. Require positive original minus adjacent advantage in both
averages and after all supported omissions in both panels for
descriptive specificity. Reused clips and fewer overlapping samples
at longer lags limit interpretation. No source or mechanism claim.
