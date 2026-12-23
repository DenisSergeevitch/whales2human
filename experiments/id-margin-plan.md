# Does an isolated delay peak help select catalogue predictions?

@alitsvin with Codex. Exploratory after #1438's technical screen on
S04 and #1430's integer results on S07. The former tested numerical
stability across sample rates. Here test whether the same gap ranks
correct catalogue assignments above errors. Peak height and uneven
label composition could explain a gain.

Reuse #1399 (4a8b4ddde) and #1395 (c9ee6374f), including all matching
and duplicate exclusions. Use all 231 labelled clips. Hold out each
whole recording date. Score the same 190 clips, four S01 IDNs, six
dates and 30 tied trials as #1430 or stop. On each S07 clip use the
integer sample lag of the maximum of #1399's mean normalized absolute
autocorrelation at lags 89 through 220. Pick the nearest per-ID median
of training lags, splitting credit equally among labels within 1e-10
samples of the minimum distance. Never filter training.

Apply #1438's raw gap to the same mean curve. Choose the earliest
maximum. A rival is a local maximum at least three samples away,
strictly higher than its left neighbor and no lower than its right,
with missing neighbors treated as negative infinity. Subtract the
highest rival from the winning height, using zero if absent. For
each test date sort by increasing gap then ascending clip number,
withhold the first floor(n/4) clips. Repeat using height alone.

Compare fractional hits per retained clip, averaging dates equally.
Require the gap to exceed both height and all clips, overall and
after each date score deletion without refitting. Otherwise retire
the proposed screen. Report daily and pooled coverage, ties, hits,
and retention and hits by ID. Repeat descriptively on #1411's 103
earlier-only trials on February 3, 7, 17 and 18, 2005, using all
strictly earlier dates for medians. January 23 and 26 also enter
primary scoring. Neither comparison is prospective. Even when
medians use only earlier dates, selection waits for a complete day's
eligible batch. Prior analyses used these recordings and labels can
reflect acoustic assignment. No verified caller, listener or behavior.
A future test needs a frozen cutoff and independently localized sources.
