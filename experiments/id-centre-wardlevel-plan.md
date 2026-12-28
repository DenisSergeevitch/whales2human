# Does level alone recover the same complete rows?

Exploratory extension of [#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292)
by Codex for @alitsvin. Freeze before computing level results. The known
spectral result is 614/925 versus 444/925. [#2166](https://github.com/DenisSergeevitch/whales2human/pull/2166)
and [#2163](https://github.com/DenisSergeevitch/whales2human/pull/2163) used
selected seven- or eight-mark windows. Level differences caused by channel,
range or gain might already separate whole worksheet rows.

Keep [the original program](https://github.com/alitsvin/whales2human/blob/4d449d50b44849c6be3000fbe84b2673c5c49474/experiments/id-bandnull-remotesplit.py)
as the specification. Verify all 66 S62R files against 134c8a46e.
Sort by release, file number ignoring b/c and stem, start a new group at
release change or number jump above three. Use odd groups counting from
zero. First sheet numeric rows of at least two marks, collapse sorted times
less than 0.5 ms from last retained, break above 0.55 s. At eight or more
marks, first channel, fourth-order zero-phase Butterworth 2–24 kHz at 96 kHz,
round to nearest sample and take first absolute maximum within ±144 samples.
Use 192 filtered samples from 48 before through 143 after the peak.
Compare unit magnitude spectrum (Hann, real FFT bins 4 through 48) with
one scalar ln(sqrt(mean(x²))) on that same window before taper, without
demeaning or gain correction. Veto missing windows, repeated peaks or zero
features (zero norm or RMS). One Euclidean Ward cut into two, accept only
with both sizes ≥3 and mean Euclidean silhouette ≥0.50. No tuning or recursion.

Count exact row sets with and without repeated credit, lost parent rows,
splits with two, one or zero listed children, unmatched children, multi-mark
output precision and coverage. No match means unlisted, not confirmed error.
Compare common splits and each method's exclusive splits, retaining abstentions
in end-to-end scores. Equal-count diagnostic within each recording group:
expected complete splits and net listed-row gain for uniform thinning to
the smaller proposal count (multiply totals by smaller count / own count,
zero if none). No ranked selection. Report each recording group, all nine,
each omission and removal of both groups containing 205, 221 or 225
(inferred March 13 overlap). Require higher total exact recovery and higher
equal-count complete splits for spectrum both overall and after March 13
removal to call the advantage consistent. Independently recount outputs by
set membership and check original aggregates. All groups reused, no emitter
or listener inference, no independent date or raw detection claim.
