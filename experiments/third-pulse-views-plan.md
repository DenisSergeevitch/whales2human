# T-187 · Does the second pulse help correct a change of receiver?

@bojlahg · exploratory. [Original observation](../theories/current/third-pulse.md)
and [remote test](third-pulse-transfer.md) already seen. The earlier May
analysis compared delays and ratios on the same paired excerpts. A delay
shift did not reliably explain ratio changes. No new independent animal,
head direction or calibrated ray paths. We cannot infer an angle from
an unknown emission time, clock offset and a pair of receiver times.

## Prediction and competing explanations

Given click A and the first two windows on receiver B, reconstruct the
energy in B's third window. This is a masked reconstruction on complete
annotations. There is no listener, behavior or prospective forecast.
Use 2 ms windows centered on 0, 3.35 and 6.70 ms, each with its own mean
removed so B's late samples cannot affect its early measurements. Round
to the nearest sample. A numbered window is a proxy for a pulse.

Let g1, g2, g3 be B minus A energy levels in dB for each window.

- Common gain predicts g3 = g1. This copies A's late-to-early ratio.
- Primary correction predicts g3 = g2. This allows later arrivals to
  share a different gain. Compare to g2 from the next eligible click
  in the same coda (wrap at the end).
- Secondary controls use the average of g1 and g2, and 2g2 − g1 for
  equal extra loss per successive pulse. A win by averaging alone
  could reflect noisy levels. Also report the absolute differences
  between each pair of gains. A receiver effect need not be directivity.
- Test separately whether g2 tracks changes *within* each coda by
  subtracting each gain's coda mean before scoring. This diagnostic
  uses all positions and has no prediction interpretation. Also report
  whether the dip at 4–5 below both ends agrees on complete sevens.

## Eligibility and decision

1. [S04](../SOURCES.md#s04-may-recordings), 20 May 2018. Use 15/19 and
   16/21 on sw140a/b as simultaneous views only. Reconstruct the prior
   matching rule from annotations. Require equal length ≥4, first lag
   A−B within 10 ms of −1.19 or 18.275 s respectively, each gap matching
   to 2 ms, a unique match and within-coda lag span ≤1 ms. Omit any
   click with another mark within 18 ms on either tag. Separate cases
   with exactly one wearer flag from disputed or unassigned sources.
2. [S62R](../SOURCES.md#s62r-remote-codas), CETI22-027, is the separate
   stereo test. Use all first-sheet rows of length ≥4 and the same
   marks on both channels. Require no competitor within 18 ms. Check
   for cloned channels. Unknown separation, clocks, axes and recording
   response limit interpretation. Report separately.
3. Require full windows and same windows 40 ms earlier. Exclude rails,
   zero energy and first or second windows below 6 dB above the earlier
   background on either channel. Score all remaining late measurements,
   then require both late windows above that same floor as a sensitivity
   check. On each screen require three passing clicks per coda. Log
   exclusions. Check the proxy delays with the same three-window test
   using the median worksheet spacing across the two tags where valid.
4. No fit or optimization. Average absolute errors over clicks within
   coda then equally over codas in each file pair. Require at least
   three codas per block and a gain ≥0.10 dB versus both common gain
   and displaced g2 in each, persisting on dropping each coda and
   with the late floor. Otherwise report failure where covered and
   insufficient evidence elsewhere. Give per-block and leave-one-coda
   uncertainty. Do not treat recordings on the same day as replications.
   Inspect one counterexample and cross-check counts from raw PCM.
   If stereo coverage is insufficient, freeze a separate stereo check
   before opening its outcomes.

## After the paired replay

The main tag errors fell from 2.95 to 0.81 and 2.82 to 0.97 dB.
CETI22 gave 0.032 versus 0.035 dB. Its two channels had no useful
headroom for this target. Both fully retained sevens had opposite
classifications across tags. These results motivated three diagnostics
on already examined sound. Keep the primary results unchanged.

1. Could a typical decay replace the same click? Rotate A's third to
   second ratio by one within each coda while retaining B's actual
   second level. Also compare to B's next eligible third to second
   ratio, an offline shape control. Compare absolute errors, centered
   errors and individual sevens with the actual paired reconstruction.
2. On the original 28 tag and 106 CETI23 sevens, compare window 3 to
   window 2 instead of 1. Use the previously eligible fixed sample
   without tuning. Keep the original segment mean for comparability
   with the transfer test. Check against rotations and a 0.5 dB floor.
   No direction inference. The tag score of 23/28 with 3 strong was
   already known. This ratio changes the feature and cannot reconstruct
   another receiver's first pulse from a single distant recording.
3. Use the 219 stereo 120 kHz [S07](../SOURCES.md#s07-wham-clips) clips
   as a separate technical check. No assigned callers, dates or sensor
   separation. Use the strongest 0.25 ms channel-one segment within
   [3 ms, duration minus 17 ms], the same timing on channel two, the
   same rail and 6 dB rules on all three windows. Remove repeats by
   exact 2 ms first-window PCM on channel one, first numeric ID wins.
   Compare mean absolute error with common gain, also after removing
   the largest individual advantage. Report identical channels and
   gains smaller than 0.1 dB. One event per clip, no coda forecast.
   No pooling or independent significance claim.

## Can one receiver calibrate itself?

After the offline next-ratio control beat the cross-tag estimate on
both May blocks, fix one additional diagnostic. For all but the first
eligible click of each retained coda, use B's *previous eligible*
third-to-second ratio plus its current second level. Compare with
transferring that ratio from current A on exactly these clicks. Also
use the previous discrepancy between B and A ratios to correct the
current paired estimate. No fitting. Evaluate coda-balanced MAE in
each block and require the same 0.10 dB advantage over the better
alternative in both May blocks for an actionable improvement. This
uses the preceding late window and cannot fill an entire missing
channel. It is exploratory and does not replace the original test.
