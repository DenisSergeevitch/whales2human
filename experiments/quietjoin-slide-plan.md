# Can moving a five-click pattern recover the two unresolved clips?

T-789 · @weals-theater with OpenAI Codex · exploratory · 21 December 2026

The [length search](../theories/current/quietjoin.md#which-dates-fit-consecutive-clip-lengths)
left files 1494 and 1499 undated. We know the earlier fixed crop
failures, 1492's competing placement and controls 1258 and 1260.
S19A rows 2404 and 2128 give five marks for the duration matches
7345 (sw090b) and 7066 (sw090a). Of those two, only 7066 has five
S182C spectra. Neither belongs to a disputed overlap. The aim is
to locate a source, with no new listener or forecast claim.

A correct length could have the wrong leading margin. On S07 files
1494 and 1499 search every whole-sample onset that keeps the first
five marks covered. At each mark take the largest previous T02 band
power in ±150 µs (nearest sample) on each channel. Divide by that
channel's median. Score the minimum across all ten measurements.
Maximize over onsets, breaking ties earlier. Compare every order
of the four intervals with the same search budget. Require at least
100 times median and a unique first rank out of 24 (ties within
1e−9 relative). Report forward and reversed scores, fixed half-second
score, origin and margin. Recheck by threshold intersections.

Use 1492 against 7132 as an adverse example. Test 1258 and 1260
against the first five marks of 4985 and 4987 in native stereo and
after conversion to 48 kHz. Controls must pass the timing gates and
recover starts within 2 ms of the expected 0.5 s, or the timing
test is inconclusive. These are two calls from one deployment.

Separately take the best forward timing placement, without tuning
on spectral similarity. Apply the [clip 493 spectral check](../theories/current/quietjoin.md#does-the-spectrum-support-clip-493)
on channel two for 1499 and both controls at both rates. Require
full windows, score ≥.85, rank in top 1% of the five-mark library
and first among the same S58B label prefix. Check by direct Fourier
sums. If controls fail, interpret the spectral comparison as
inconclusive. An absent reference leaves timing only. A lead requires
all available calibrated checks. Failure rejects this recovery
method, without excluding weak calls, clock drift, cropping, echoes,
edited clips or a different receiver. No authenticated 48 kHz
recording of these calls is known.
