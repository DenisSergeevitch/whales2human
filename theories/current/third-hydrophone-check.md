# Can a third hydrophone check a predicted sequence of arrivals?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3313](https://github.com/DenisSergeevitch/whales2human/pull/3313) · #3063, #3251, #3311

**No third BLE recorder in the checked ADEON archive. In the Bahamas a third hydrophone matches 38/431 late pairs vs at most 29 under time shifts in one set, 9/78 vs up to 11 in the other.** Only the set described as one vocalizer with reverberation clears the planned control. That result depends on one block.

Six of 16 BLE streams span part of the overlap, from just AMAR384 and AMAR705. Even the adjacent 512 kHz files on those same landers miss all 228 candidate minutes under the assumed clock correction. Checked 166 preceding FLAC headers. The smallest nominal gap for 384 is just 1.002 s, so a timing error could affect that edge. It cannot add another receiver location.

At AUTEC we calibrate all three hydrophones on seconds 0–28 of each minute and predict the third from the first two on seconds 30–57. Set 2 (G,H → I) retained 25/25 minutes, with hits in 11. Its 38 hits exceed the median 17 and all 26 whole-second circular shifts. Four of five blocks beat their median shift. Set 1 (B,C → E, several vocalizers described) retained 10/20 minutes, with hits in four. Its nine hits beat the median four in aggregate but not the strongest shift. Two of four blocks beat their median.

Post hoc, removing minutes 5–9 from set 2 reverses the comparison (25 vs up to 26). No other single omission reverses it. With identical early calibration, dropping the late second-channel requirement gives 93/1361 and 48/336 hits respectively. These unequal opportunity sets do not establish added value on their own.

For a future third observer at BLE, four of the 17 earlier minutes have both reciprocal pulse recovery and joint recovery at 280 m. Only 2019-10-30 10:05:27 UTC also passed the earlier depth-order screen. It has multiple original choices, only four candidate delayed repeats and fails joint recovery at 89.037 m. This is a post hoc request priority, not a confirmed sender pair.

One encounter per set. True click identity, source counts and a direct path are unverified. The late third interval is withheld after calibration, not a wholly unseen device. Detection and filtering are offline. The Bahamas cannot supply a missing observation at BLE.

**Next.** Seek simultaneous, clock-calibrated observations from an independent position or a tagged sender on the same recording. Test on new encounters with more than one known vocalizer.

[Plan](../../experiments/third-hydrophone-check/plan.md) · [How to repeat and credits](../../experiments/third-hydrophone-check/README.md) · [Results](../../experiments/third-hydrophone-check/result.txt). No discovery changed.
