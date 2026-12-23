# Can one moving source account for both sets of clicks?

@khakhulin with OpenAI Codex · [T02](../theories/current/shared-rhythm.md)
· 20 December 2026 · exploratory measurement test

## Before looking at these order and speed results

A and B are two marked series, with no identities assumed. At the
first marked click of B, how many of A's first five clicks could
already have reached B? If two recorders disagree on the order of
B's start and a click of A, a direct acoustic trigger in *either*
direction is impossible for those two clicks under earliest arrivals.
Order can agree yet the two intervals be too different for one moving
source. The alternatives are different sources, wrong matches, wrong
marks, varying sound paths and clock error. A single source at plausible
speed is the specific explanation to challenge, conditional on the
recordings being of corresponding direct arrivals.

I saw the timing matches in [#49](../theories/current/convergence.md)
and [#202](../theories/failed/sensor-shape.md), no reversal of *starts*
in [#81](https://github.com/DenisSergeevitch/whales2human/pull/81),
the four-buoy example in [#68](https://github.com/DenisSergeevitch/whales2human/pull/68)
and related timing, ranging and identity studies. I worked on #85
and #359 on overlapping data. I have seen aggregate match counts and
some individual timings. I have not calculated these cross-series
click orders or speed bounds. No fresh replication or fitted forecast.

## Eligibility

1. Reproduce #49's 263 links on the seven development dates in
   [S01](../SOURCES.md#s01-dominica-dialogues). First four gaps all
   ≥15 ms and sum ≤2 s. Each agrees to 1 ms, onset offset in the
   unique most populated nearest-second bin with at least five links
   per tag pair. Ignore roles. Require one partner each way within
   this bin. No use of the six spent F04 dates.
2. Separately reproduce #202's May links from seven first sheets in
   [S04](../SOURCES.md#s04-may-recordings), including the overlapping
   views a2, a3, a15, a16 and b19, b21, b26 for measurement only.
   Equal click counts ≥4 with every interval agreeing to 120 samples
   at 60 kHz. Globally one partner each way. At least four such links
   for that file pair. Require offset within 15 ms of the median of
   the others. Expected 22 links. No mixing tags as independent days.
3. In each set form unordered pairs of linked series with the same
   pair of recorders and same recording on each side (REC for S01,
   clip for S04). Require absolute start separation ≤1.5 s on both.
   On the alphabetically first tag call the earlier series A and
   the other B. Break exact ties by row. Compare the first min(5,
   available) positions, all combinations. Primary unit is a pair of
   series seen on two tags. Count a pair once regardless of how many
   positions qualify. Report dates and recording pairs, reuse, misses
   and examples. The unit for independent support is a date.

## Tests

Use local intervals only. A constant clock offset cancels. Allow ±1 ms
per marked time, relative rate error up to 0.001 on each tag and
a constant propagation speed ≥1400 m/s. These are sensitivity settings,
not measurements. For click X of A and Y of B, let d be Y minus X at
each receiver. A reversal requires opposite signs each more than 2 ms
from zero. Count separately for both starts, B start vs any A click,
and any positions. Report how the latest possibly available click
at B's onset changes when using both tags. Under first arrivals, a
response entails all direct observers hearing its cue first.

For one source and two receivers, bound all three speeds by v. In
a static medium with straight paths, the change in range cannot
exceed v times the sum of the emission interval and the local
arrival interval. Thus the longer over the shorter arrival interval
cannot exceed ((c+v)/(c−v))². Use the most favorable interval
ratio after subtracting the error allowance from the longer and
adding it to the shorter, including clock rate. Set the lower speed
bound to zero if the intervals can agree. A robust reversal rules
out every subsonic value. No assumption that either tag is on
the source. Report v > 15 m/s and separate reversals from other
violations. Challenge with inter-click intervals within each series,
flagging that these helped select the links.

The primary prediction is that **at least one pair reverses across
positions**, surviving all the following checks together. Require
uniqueness as above, no other annotated series within 2 ms of either
tested click on either tag, and the same matches when the tested
position is omitted from the gap comparison on both views of each
series. For this last challenge freeze clock bins and original
eligibility and compare the remaining positions in order, using
the combined elapsed gap across an omission with twice the tolerance.
Abstain on any extra possible partner. If no primary pair survives
despite ≥10 close pairs, retire the prediction on these tables.
Fewer pairs with no reversal are inconclusive. Report results even
if a test yields zero. The speed screen is a secondary diagnostic.

## Falsification and limits

Show every date, remove each date, and repeat at ±0.25, 2 and 5 ms
per mark. Compare first clicks alone. Reverse the gap order on the
second tag as a decoy and count shifted links ±1 s from the original
clock anchors. Check all flagged pairs for label agreement or conflict
on each tag, without assigning speakers. For May examples inspect
signal support around the competing marks if the audio can be verified,
with a time-shifted comparison. Never equate energy with a direct path.
Recalculate independently from original source rows. Preserve all
null results and changed decisions. No raw recordings in the tree.

## Implementation choices before scoring

Use the full series for eligibility and clock bins, but test only
the first five positions (four if shorter). The omission check
compares the remaining positions in the original matching window,
including all positions for May. For a missing first click use the
second click for the offset check. For May challenge globally
against all possible gap partners even before applying the clock
test. For S01 compare all partners in the accepted bin. Keep the
2 ms competition guard fixed in every sensitivity check. Count
availability conservatively. A click might be usable unless at least
one tag heard it more than 2 ms after B started. Count how many
A positions survive on tag one and then after adding tag two.
Comparison within a series uses consecutive clicks in the matched
prefix and is partially constrained by the match itself.

For the two May window pairs verified in #202, check every mark of
every eligible close pair. In 60 kHz mono audio filter 3–20 kHz with
a fourth-order Butterworth bandpass applied forward and backward.
Score peak absolute amplitude within ±1 ms relative to median absolute
amplitude 5–20 ms either side. Require a ratio ≥8. Apply the same test
30 ms later. This is a diagnostic of local signal only. It cannot
recover which animal produced the sound or separate arrival paths.

## After the first run, before testing sensitivity to injected delay

At `62c1807` the prediction failed on 28 eligible pairs from three
dates. There were zero clear reversals among 695 comparisons,
644 passing both checks. Both views left 66 A clicks possibly
available. One speed flag emerged only at ±0.25 ms. One pair swapped
signs inside the exclusion zone. Keep those outcomes.

Could these specific rhythms even expose different paths? As a
diagnostic only, shift all of B on the second tag by −50, −20, −10,
−5, +5, +10, +20 and +50 ms in turn, one pair at a time. These are
stress tests, with no assumed distribution of animal positions.
Reapply selection including the clock anchor, competing marks and
omission tests. Count the original pairs retained, those with a
reversal before and after checks and those with one at B's entry.
Report the measurement precision needed for the exceptional speed
case under the original model. No change to the primary sample,
criterion or decision. The planned May audio check is still pending.
