# Does allowing delay drift improve the acoustic copy test?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

Use [S08](../../SOURCES.md#s08-hawaiian-array) NOAA HICEAS raw 2017
audio underlying [T-1539](../hawaii-codas-card.md). All 13 zero-based
hawaii-codas.csv rows flagged double (July 31, September 4, October 28).
Prior inspection in that catalogue suggests ~330 ms and ~7–8 ms repeats
on two dates. The flags already select for nearly copied rhythms.
No verified echo or reply labels. Test whether a moving reflection
path explains *waveform* repeats better than fixed delay.

Within each source FLAC, use all qualifying flags and pair each with
one non-double run from the same encounter and file, disjoint target
span, ≥1.55 s history and ≥.05 s trailing room. Rank by absolute click
count difference then absolute start difference then lower index.
Allow reuse, report missing controls. Windows can share earlier audio.
Use integer HHMMSS stem clock, not fractional suffix. Use the two
channels in pair order. Mark times from start plus cumulative gaps.

Bandpass 2–18 kHz, fourth-order Butterworth, zero phase, decimate to
50 kHz. On channel one correlate each 2 ms centred waveform with
all earlier windows 5–1500 ms back, absolute cosine (allow inversion).
On a .1 ms grid choose the earliest lag maximizing median across
clicks of each peak within ±.1 ms. Refine each mark within ±1 ms of
this lag, staying in bounds. Fit a constant (median) and a line
(median pairwise slope vs mark time, median intercept). No selection
by validation channel. Report drift in ms per second.

On the second receiver compute median peak absolute cosine over
marks at each predicted lag ±.10 ms and separately at +10 ms
displaced lags. Set out-of-search predictions to zero before applying
the displacement. Screen as copy-compatible at ≥.55 and ≥.15 above
displaced. Vary radius to .04 and .20 ms. Primary drift gain requires
median paired score improvement ≥.05 on flagged runs, positive after
each date omission, more passing flags than constant and no more
passing matched controls. Otherwise no support. Print per-date and
pooled scores, pass counts and matched IDs. No choice of threshold
after scoring. Generic clicks, selection, multipath and common noise
could all produce similarity even on the adjacent channel. A failed
screen does not establish another whale, an answer or a headcount.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
