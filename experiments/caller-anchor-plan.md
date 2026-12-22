# Does a changing pulse pattern identify corresponding clicks?

@alitsvin with Codex. Exploratory measurement prerequisite for [shared rhythm](../theories/current/shared-rhythm.md).
No identifiable caller or recipient, behavioral endpoint or forecast horizon.
At series end, with times removed after pairing, can we recover which clicks
correspond? A stable channel or shared loudness envelope could mimic agreement.
Unlike #202 and #1043 (spectrum) or #1140 (stereo delay repair), compare
changes in the within-click pulse lag profile against wrong positions
**inside the same linked series**.

One spent [S04](../SOURCES.md#s04-may-recordings) date, 20 May 2018.
No training or independent holdout. Evaluate a15/b19 and a16/b21 separately.
Earlier timing links (9 and 13), flag conflicts and peak coverage already seen.
Use only these four full clips, checking spectral-change.sha256.
Rebuild links within each clip pair by complete increasing series of at
least four clicks, equal count, unique both ways within 2 ms on every gap,
onset difference within 15 ms of other unique links' median (at least three).
Check ±1 s offsets. No role filter.

At 60 kHz require at least three positions with full windows on both tags,
peak within ±1 ms at least eight times positive RMS from −15 to −5 ms
and no absolute amplitude ≥.999 from −2 to +8 ms. Otherwise abstain.
From that 10 ms window average absolute amplitude in 0.1 ms bins,
subtract mean and take autocorrelation at 2–6 ms divided by zero lag.
Center each lag across retained positions per tag. Compare total dot product
at annotated alignment with every nonzero cyclic rotation of B. Baseline
uses centered log peak amplitude. Ties for best count as misses.

Require more exact recoveries than level and than sum of reciprocal
retained lengths in each clip, still ahead of level deleting any one
eligible series. Require at least four eligible series per clip or report
insufficient coverage. Show misses and per-clip sensitivity, no independent
click inference. Replay with python -IB experiments/caller_anchor.py S04_DIR.
Even success cannot distinguish pulse paths, shared masking or ordinal effects.
Next test on independently localized events with verified arrivals.
