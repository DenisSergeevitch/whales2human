# T-615 · Can one competing click move a four-click pulse estimate twice?

21 December 2026 UTC · @weals-theater with OpenAI Codex · exploratory.
[Voice marker](../theories/current/voice-marker.md) needs a pulse
interval attributable to a source. [#615](https://github.com/DenisSergeevitch/whales2human/pull/615)
missed the worksheet target despite frequent odd/even agreement.
[#602](https://github.com/DenisSergeevitch/whales2human/pull/602) moved
individual picks beyond 7 ms. [#628](https://github.com/DenisSergeevitch/whales2human/pull/628)
found 17/70 table matches to a competing gap, with no established
cause. We know those results, the two dates and earlier audio summaries.
No mixtures for this test have been scored.

## Prediction

Moving just one extra click, with all other samples fixed, can pull the
**four-window** pick to both 2.50 and 4.50 ms on at least a tenth of
placements on each date. One middle lag or the donor's own pulse
structure cannot track two disjoint imposed gaps. The other three
windows may instead dominate. Test the interaction between waveforms
directly. This is a measurement after both snippets are available.
No forecast horizon, listener, caller direction, role or behavior
target. The rows could come from the same whale. We know the two
components of our addition, not their direct paths, original source
intervals, echo status or natural overlap rates.

## Select without reading pulse estimates

Use the 27 launch [S04](../SOURCES.md#s04-may-recordings) worksheet
and mono FLAC pairs pinned in inputs.sha256 and may-audio.sha256.
Keep 20 and 23 May 2018 separate. No training or model choice.
Score the 20th and preserve its output before opening the 23rd.
Neither is an unseen biological sample. Drop the extra cross-tag
views per the launch inventory. On first sheets after the header,
round each nonblank time from column 5 on to the nearest 60 kHz
sample (ties to even). Require at least four, strictly increasing.
Drop both sides of any same-date equal-length match in different
files with all successive gaps within 120 samples. Never screen
on worksheet IPI, Focal, or success of a clean estimate.

Take the first four marks. Require full windows [−120,+480)
samples, with no second mark from any row strictly within 600
samples of a selected mark. Reject flat windows and zero peak
magnitude within ±30 samples after subtracting the window mean.
Exclude copies of any identical 600-sample raw window across
otherwise eligible rows, including sign reversal. Report any
cross-date collisions. Pair successive surviving rows within file
in first-mark order (then worksheet row), without reuse. Count any
unpaired last row. Both directions within each pair share one vote.
Files and pairs can share encounters. No resampling of placements
as independent observations.

## Move a pulse without changing its own structure

In each window subtract its mean. Use the earliest maximum absolute
centered amplitude within ±30 samples of the mark. Divide each
component by its own such peak magnitude. For each ordinal position
add the corresponding donor window to the target, placing its peak
150 or 270 samples later. Pad both with zeros, retain every sample
and use floating point without limiting. Repeat with opposite donor
polarity. No phase, level or spacing selected from the scores.
Keep three target windows unchanged for the primary test, taking
each of the four positions in turn. Do not average the polarities
before scoring.

As in #615 take absolute autocorrelation divided by total energy
at integer lags 120 through 300. Sum four curves and take the earliest
maximum. This extends #615's window to preserve both waveforms.
For each placement also use the sum of **signed** component
autocorrelations including lag zero, then take absolute value and
normalize. It must equal the average of the two signed mixture
autocorrelations within numerical error before either operation.
This comparison retains both internal pulse trains and removes only
products between them. Its pick must be independent of the imposed
lag. Check synthetic copies and stop on a failed identity or missing
energy. The comparison requires separate sources.

## Decision and diagnostics

One trial fixes pair, direction, polarity and slot. Require the pick
to be within six samples (0.10 ms) of **each** imposed gap in its
respective mixture. Score both or neither. Average the 16 indicators
per pair, then weight pairs equally per date. The same test on the
sum of component autocorrelations is the primary control. With ≥25
pairs and ≥3 files on each date require at least 10 percentage points
above control on both dates and positive excess after removing any
one file. The threshold asks for a frequent failure, as in #602.
Retire that frequency prediction if any score gate fails with support.
Otherwise insufficient support is inconclusive. One verified change
can still establish possibility. Never pool dates to rescue a failure.

Report hits by lag, both, neither and per-file influence. Additional
checks cannot change the decision. Compare the affected window by
itself, the original four and a constant 3.20 ms. Move all four donors
together and check odd and even sums separately, requiring both subsets
within six samples of each imposed lag and each other at both settings.
Repeat the main and four-donor tests with 0.5 and 2 times donor level,
without pairs touching .999 full scale, and at equal level after cropping
the sum to the original 600 samples and re-centering (rebuild the control
on those same cropped components). Report failures and a row-level
counterexample. Check decisions independently from source. No population
interval from two dates. No threshold search or second confirmatory claim.

Run python3 -I experiments/lag_switch.py DATA 20 --details and then
the same command with 23. DATA contains S04. Use NumPy, xlrd and
SoundFile. Inputs and mixtures stay outside the repository.

## After 20 May and before scoring 23 May

The first scorer at local 8966ea21 gave 121/4288 single-position
successes on 268 row pairs (2.82%, below 10%). The isolated window
tracked both delays in 1228/4288 trials. Moving four competitors
together gave 319/1072 successes, including 209/1072 with matching
odd and even readings. Primary component controls never tracked both.
The detailed 20 May transcript has SHA-256
`8d46c58fe9ea30790e0b347e0c41f1bad2aab02059ff7d75aa27cf935250aca8`.
We read both dates' samples for duplicate screening. No 23 May
mixture scores yet. Keep the original scorer unchanged on that date.

### Diagnostics motivated by the first date

Equal peak levels and precisely aligned peaks could exaggerate
repeatability. [#389](../theories/failed/level-delay.md) found large
level contrasts on these recordings. As a stress test, use addition
only, preserve native levels, align by the supplied marks instead
of local peaks, and crop to the target window before centering. In
each case the target gaps remain 150 and 270 samples. Also change
one assumption at a time from positive addition at equal peaks with
full windows. Count one-position, four-position and odd/even successes,
and corresponding controls. Report the share of native peak ratios
outside 0.5–2 and results excluding near-limit pairs. The strict
combination is still artificial. Marks need not align physical onsets.

For the primary mixtures separate the products at zero lag from the
products at delays 120–300. Try signed mixture numerators divided by
summed source energies and the converse, with absolute values taken
before aggregation. Does changing only the denominator account for
any two-delay hits? Reuse all pairs with no retuning. These follow-ups
are exploratory even on the later date and cannot change the primary
frequency decision. Use the same command plus --checks.

## After both dates and the level checks

On 23 May the count is 11/1312 (0.84%). Four additions together
gave 65/328 and the odd/even check gave 38/328. The 23 May details
hash is `26eeec2adf0f67e031dba162b645295e229b70b08259d3bf71d57fa4a4e0b327`.
Combining native level, mark alignment and a cropped window yielded
46/2144 and 4/656 one-position successes. No decision changed.

**Correction to the interim wording above.** The word “including”
incorrectly treated 209 as a subset of 319. The two tests have the
same denominator but different criteria. A reviewer of our outputs
found the intersections are 208 and 36. Preserve the original counts
and report the intersections and counterexample separately.

### Could one translation do this?

Our four additions deliberately move the donor's four windows
independently. As a post hoc check, take the same pairs and measure
the timing edits that required. We have seen examples and the lag
outputs, not the distribution of required edits. For each row use
the four supplied marks plus their respective local peak offsets
as above. Subtract the other row's four times in order. A single
integer translation of a whole row can put all four peak differences
within six samples of a chosen delay exactly when the spread of
these four differences is ≤12 samples. Report the minimum possible
worst error per pair (half the spread rounded up), count ≤6 and
give the smallest, median and closest example on each date. Repeat
with marks alone. This necessity for reproducing the intended peak
geometry does not test the output scores of a continuous mixture.
No claims about unobserved calls, source motion or repeated echoes.

As a support check use all unordered pairs of rows retained in the
primary pairs within each file, counting each once. Show the same
bounds and total rows with any compatible partner. These overlapping
choices are dependent. Do not select donors from them for rescoring.
Expect few matches because the original rhythms vary. Keep the
original pairings and verdict regardless. Use --checks.

## After the timing bound

No fixed pairing passed the six-sample geometry check. Neither did
any of 12,172 and 2,358 within-file choices. Yet the picker could
track both delays **without** four alignments. Test that alternative
directly on the original 268 and 82 pairs only. This is a post hoc
diagnostic, no new gate. No output for this condition has been seen.

Use the native, positive, mark-aligned, cropped comparison above.
Preserve each donor's four window centers relative to one another.
Align ordinal j to its counterpart plus 150 samples, then plus 270.
For each delay add every portion of any of the four centered donor
snippets that falls inside any of the target's four 600-sample
windows. Include different ordinals. Zero outside the donor snippets,
center again within each target window. This preserves the measured
rhythm but omits the rest of the recording. Never select rows based
on the earlier timing screen.

Use both directions and all four anchors per pair. Compare tracking
by the four-window sum against adding only the anchored snippet and
against moving all four separately. Also use the control without
cross products and count how often odd, even and pooled estimates
all track both delays under the same agreement rule. Report how
many anchors touch another window on either placement, gains and
losses vs the anchor alone, and results omitting near-limit pairs.
We expect fewer joint successes than independently repositioning
all four. This cannot update the original frequency decision. Run
the same scorer with --train (a train of clicks, no parameter fit).
