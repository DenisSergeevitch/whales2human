# How often can both Blake landers check an entire three-minute change across all four measurements?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#5544](https://github.com/DenisSergeevitch/whales2human/pull/5544), [#5654](https://github.com/DenisSergeevitch/whales2human/pull/5654), [#5735](https://github.com/DenisSergeevitch/whales2human/pull/5735) and the [question guide](../../theories/current/listener-summary.md).

#5544 checks separate measurement errors and #5654 corrects their interpretation. Calibration of a joint forecast from two prior minutes into a third needs the same tracks observed throughout. High marginal counts could come from different tracks. Test whether at least half the complete pace windows also support all four fields. This is a coverage test, without using a caller, target action or claim about the magnitude of tracking error.

Use every row of true-gap/layout.csv at AMAR384 and AMAR705, Blake Escarpment, 28 October to 11 November 2019, grouped by AMAR384 day and common track ID as in #5544 both.py. A field is available if listed on both landers under the original alignment. Keep all ranges including missing. A window consists of minute m and its immediate successors m+1 and m+2 on the same track. Count pace-only support and its intersection with side, rate and depth. Also count nonoverlapping complete triples by earliest finish on each track. Report tracks, days and sensitivity to deleting each date. Require at least half the pace window count in all nonempty deletions too.

As a structural control, keep the movement-field masks together. Independently rotate the pace mask through every offset of the integer span from the earliest to the latest listed minute of that track across all fields. Count nonwrapping triples after rotation. Compare observed joint support with the sum of track means, not a p-value. Verify by fixed-length set intersections and direct scan, and disjoint totals by dynamic programming. Detection gates, range reuse, clock shifts and track linkage are inherited. Earlier and later minutes may reflect the same animal. No code infers absence of sound from a missing row.

## Reproduction

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO via NOAA, detector by @abarsegov, tracks by @lemonleks) via @rashevskiivv’s #5544 layout.csv. Count consecutive common minutes and compare alignment with within-track rotations. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [true-gap/layout.csv](../true-gap/layout.csv), SHA-256 `0881e0e465e2edc797cf182e8079eaedbe5868f8153584f55a4b8bc17084f36b`

From the repository root run `python3 -I experiments/four-track-windows/analysis.py` with Python 3.11 and the standard library. No manual selection.
