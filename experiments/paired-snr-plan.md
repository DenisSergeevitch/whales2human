# T02 · Can the clearer of two recordings predict who starts next?

@artkruglov with OpenAI Codex · 22 December 2026
[Shared rhythm](../theories/current/shared-rhythm.md) · [Earlier listener test](https://github.com/DenisSergeevitch/whales2human/pull/1063)

**Exploratory replay.** We knew the results before creating this branch.
This first commit preserves the order of the local plans and separates
the checks added for publication. There is no reserved encounter.

## Original question and measurement

Use [S04](../SOURCES.md#s04-may-recordings), all 21 published sw140a/b
excerpts from 20 May 2018. Count both views once. Keep the whole date
together, including overlapping clips and reused annotations. We had
read [the timing replay](../theories/current/two-tag-order.md#replay-on-20-may-2018)
and the [spectral comparison](../theories/failed/sensor-shape.md).
We already knew there were two possible external cues in seven files.
No model fitting, training or test split. No May 23 files.

Suppose a third whale produces a coda. At its local end, predict the
first of two wearers to start 0.3–3 s later. Favor the tag with higher
median signal-to-noise ratio (SNR) across that same coda. Compare
correct choices against selecting the wearer with more starts in the
previous 30 s. Abstain on ties, unavailable history or uncertain roles.
A more active animal or a more sensitive recording could explain an
apparent advantage. Require within-pair changes of the favored side
and independent encounters. No improvement on the same eligible cases
would count against the forecast. Otherwise stop at coverage if the
outcome or comparison cannot be measured.

1. Round to the nearest 60 kHz sample. Match equal counts of at least
   four clicks with each interval within 2 ms and unique both ways
   across files. Within a file pair require onset difference within
   15 ms of the median of the other unique matches. Repeat with 1 ms
   intervals, reversed intervals and ±1 s timing shifts.
2. Count both, one, neither and missing focal credits separately. For a
   cue require at least five clicks, two explicit zeros and no competing
   focal pattern. For the strict subset also require an earlier such
   match in both files starting within 120 s and ending before onset.
   Allow 100 ms deviation from the median earlier difference.
3. Exclude an ongoing wearer series or a start before 0.3 s past the
   local end. Require coverage and a unique later focal start with a
   reciprocal nonfocal counterpart, at least four clicks, 2 ms interval
   agreement and elapsed times from cue onset within 100 ms. Check the
   mirrored 3–0.3 s before onset. Keep missing marks unresolved.
4. Use the 2.8–5.7 kHz band from [Jacobs et al.](../SOURCES.md#s06-depth-and-posture).
   Estimate background power by the median retained 20 ms block in a
   second ending 20 ms before onset. For each centered 5 ms click window
   subtract that background power, divide by it and convert to dB.
   Compare medians on the same click positions, requiring positive
   estimates on both tags for at least three clicks and half the series.
   Abstain below 3 dB separation. Vary background to 0.5 and 2 s and
   shift marks 30 ms later. Show the other roles for coverage only.

## After seeing the two higher B readings and no marked outcome

Recount directly from the sheets. Decode again with FFmpeg. Use Hann
spectra and an unmasked median background, including a 2–12 kHz check,
and move marks by ±30 and ±60 ms. Inspect strong peaks, including
coincidences within 10 ms after the cue, without assigning sources.
Check the original seven-file subset, all 68 pairs of files separately,
and possible missing marks. We later also measured the 80 ms ending
10 ms before each click. None of these checks can add a confirmed reply.

## Checks specified for the public replay

The original matching uses later annotations and the centered windows
and zero-phase filters can use later audio. Treat this as a retrospective
measurement. For already located cues, recompute using only the file
prefix through 20 ms after the last mark. Remove later annotation rows
and show any change in the selected cue set. Test offsets of ±100 ms
for the timing of the next marked start. Verify candidate counts and
levels against the local calculations. Report disagreements without
replacing the original estimates.
