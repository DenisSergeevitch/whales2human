# Which step makes two readings of the same click differ?

T-5018 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory diagnostic after [the original replay](plan.md). Channel
two has eight apparent agreements (within 0.10 ms of the table) with
archived decisions from channel one. Three of the eight have at least
one error against that reference. Inspect all three, on S07 clips
1322, 1388 and 1408. On 1408 the interval from channel one is about
2.65 ms, from channel two about 1.21 ms with low confidence. The
channel-two mean envelope autocorrelation has its winning local maximum
at sample 144, the first allowed integer. Its interpolated location
is below 1.2 ms. A change in which part of the click is picked could
also change the result. The original results and locations are known.

Repeat all six mean curves by an alternative implementation of the
2–40 kHz filter, analytic envelope and autocorrelation. Require
agreement within 10⁻⁶ in normalized correlation and identical winning
samples. Report maximum sample difference between anchors within each
clip. On the same marks calculate both channels at the anchor samples
from channel one, then from channel two. Separately retain the original
anchors but omit lag 144 in the **initial** peak search only. Keep
the original guard and per-click refinement. Show the outcome of
dropping each click in 1408 in turn with and without that lag.
Report any guard activations and missing estimates. If the original
contrast on 1408 disappears with common anchors, do not attribute
the change to the initial search alone. If omitting lag 144 fails to
bring channel two into the 0.08 ms or 3% tolerance of the archived
point, that single change is insufficient for this example.

Apply the one-lag diagnostic on every original clip and channel too.
Compare how many decisions against the same archived judgments it
would change, retaining the actual first sample, roles and cases,
and all abstentions. A recording used to select this sensitivity
analysis cannot validate a new estimator. No search over cutoffs,
new reading, claim about one pulse spacing being true or change to
the first pass. See [the source record](../../SOURCES.md#s07-wham-clips).
