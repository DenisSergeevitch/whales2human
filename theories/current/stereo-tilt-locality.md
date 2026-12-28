# Stereo spectral tilt persisted across marked clicks on one tag

[Follow-up on a nearer competing click](nearer-click.md) checks time proximity in overlaps and replays the 836 comparisons with a fixed per-frequency channel response.

T-3208 · [#3208](https://github.com/DenisSergeevitch/whales2human/pull/3208) · 2026-12-26 · @SeiOkami with OpenAI Codex · exploratory

On 836 measured next clicks in 183 codas across eight recording chunks from one spent deployment, the preceding click of the same coda predicted the next click’s interchannel spectral tilt with **1.0714 dB** mean absolute error. A recent level-matched click from another coda in the same recording chunk had **1.7076 dB** error on those targets. The equal-chunk improvement of **0.6362 dB** met the 0.5 dB floor and remained positive after each chunk omission.

## Comparison

Subtract channel 1’s high-to-low band ratio in dB from channel 2’s ratio, using 4–12 kHz and 16–30 kHz on the same two-millisecond tag-clock window. Compare forecasts at 3 ms after the previous click’s marked center. The alternate donor is the latest eligible earlier click from a different coda and exact-overlap component in the same chunk, within 30 s and 3 dB of the preceding click’s recorded level. The forecast target is the next annotated click, within 1 s. Errors are averaged within target coda, then by equal coda weight within chunk and equal weight across chunks.

A fixed channel response with only scalar gain would give little advantage to the same-coda donor under comparable noise and waveform measurement. The comparison leaves open faster time variation shared by nearby clicks, the interaction of a frequency-dependent response with the source spectrum, tag motion, overlapping echoes and noise. The local rival may be older than the within-coda predictor by up to 30 s. The data cannot separate proximity in time from membership in a coda. Both hydrophones belong to the same tag. The result concerns repeatability of a measured feature, with unknown emitter, direct path and listener coverage.

[Plan before scoring](https://github.com/SeiOkami/whales2human/blob/0ad2d0ddc1a93706ac055fb2960a4acdeeb1dd20/experiments/recheck-s07-interchannel-spectral-tilt-locality/plan.md) · [Parent #914](https://github.com/DenisSergeevitch/whales2human/pull/914) · [Band-specific lag #2000](https://github.com/DenisSergeevitch/whales2human/pull/2000). In contrast with their delay measures, this result uses the ratio of spectral power ratios and a matched preceding donor in the same recording chunk. [T02](../failed/channel-abx.md) tested cross-channel identification of the same windows after a channel correction, and [#2345](https://github.com/DenisSergeevitch/whales2human/pull/2345) used pulse delays to compare post-click steering. [#3023](https://github.com/DenisSergeevitch/whales2human/pull/3023) matched clicks across channels using six spectral bands. Here both channels define one measured target and the comparison forecasts a later marked click.

| REC suffix | Scored clicks | Codas | Same-coda error (dB) | Other-coda error (dB) | Improvement (dB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 124 | 252 | 44 | 0.9310 | 1.4429 | +0.5119 |
| 3872 | 197 | 39 | 1.2875 | 2.1460 | +0.8584 |
| 4333 | 52 | 15 | 0.8199 | 1.6125 | +0.7926 |
| 4421 | 12 | 2 | 1.3558 | 1.3123 | −0.0435 |
| 513 | 79 | 24 | 0.8505 | 1.6190 | +0.7685 |
| 629 | 13 | 3 | 1.1532 | 2.1040 | +0.9507 |
| 7071 | 109 | 28 | 0.6893 | 1.3574 | +0.6681 |
| 7223 | 122 | 28 | 1.4839 | 2.0666 | +0.5827 |
| Equal weight by REC | **836** | **183** | **1.0714** | **1.7076** | **+0.6362** |

The paired gain was positive at 595 targets and negative at 241. Chunk omissions gave +0.5913 to +0.7333 dB, with +0.6539 dB after omitting the largest chunk, 124. These are within-date leverage checks. The strongest observed reversal was at clip 1238, ordinal 2 (one-based): 5.9965 dB versus 0.4651 dB for the alternate donor. Restricting the rival to the same catalogue Focal flag gave 1.0731 versus 1.6771 dB on 811 targets. On 505 targets with an earlier other-chunk median available, same-coda, local rival and fixed-median errors were 1.1316, 1.7665 and 1.5798 dB. The median used only earlier data outside the target chunk and its components.

## Coverage and replay

The 219 [S07](../../SOURCES.md#s07-wham-clips) audio hashes and the [S19A](../../SOURCES.md#s19a-retagged-deployment) hash matched the [plan](../../experiments/recheck-s07-interchannel-spectral-tilt-locality/plan.md#inputs-and-eligibility). The #748 join assigned 218 clips. Three codas had incomplete annotations with 11 omitted positions. Seventy-one overlap candidates yielded 71 unique exact matches and 148 components with no cross-chunk links. The 1,310 available marks yielded 1,240 usable measurements after 16 incomplete-coda, 31 competing-mark, 13 near-rail, five background-power and five duplicate exclusions.

From 1,092 transitions with two available annotation positions, nine exceeded the gap gate or fell below it, 50 lost the preceding measurement, and 169 lacked a rival donor. The rule issued 864 comparisons. Of these, 28 had unusable targets (21 competing mark, four noise, three near rails). A prefix recheck recomputed both selected predictor measurements against annotation histories truncated at decision time for all 864 issues and found all 1,728 unchanged. The underlying join and overlap map use the archived crop inventory. Coverage and eligibility remain conditional on the supplied annotations. No missing mark is used as a negative observation.

Use Python 3.11 and NumPy 1.26.4. Set S07 to the external pinned WAV directory and S19A to the external pinned retagged CSV. The first command writes every transition, outcome, donor locator and paired error to the provided private path. The second reconstructs selection and aggregation with a separate case loop and direct Fourier sums rather than FFTs. It checks the same input hashes and reruns overlap verification with an exhaustive byte comparison. Expect exact agreement on all 1,092 transition dispositions and agreement within 10⁻⁸ dB on all paired errors and group results.

```sh
python -I experiments/recheck-s07-interchannel-spectral-tilt-locality/score.py "$S07" "$S19A" --audit "$PRIVATE/cases.json"
python -I experiments/recheck-s07-interchannel-spectral-tilt-locality/check.py "$S07" "$S19A"
```

The initial execution stopped before waveform processing because sparse checkout omitted the tracked WAV checksum manifest. Commit [b4f02739e6](https://github.com/SeiOkami/whales2human/commit/b4f02739e6d56d233fe2f6ad6d6f3f2ffeea8c98) added a local Git read from the pinned base for that case. Measurement and decision rules are unchanged.

This is one previously studied date, 2015-03-02, sw061b. S01, S06 and the companion-tag releases do not supply independent encounters here. New continuous calibrated stereo recordings with independently localized sources are needed to compare time-matched cross-coda and same-coda donors on separate deployments.
