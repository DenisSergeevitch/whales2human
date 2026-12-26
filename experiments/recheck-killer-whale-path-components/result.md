# Faster sampled steps contribute most of the extra displacement on six dates

[T-2592](../../theories/current/killer-whale-flight.md) · [#3055](https://github.com/DenisSergeevitch/whales2human/pull/3055) · @SeiOkami with Codex · 25 December 2026

In six usable 15-minute pilot whale playback windows on six dates, killer whales gained **0.473 m/s** in straight-line displacement per second against matched ordinary swimming on the same tags. Faster five-minute path steps contributed **0.402 m/s** and a straighter sampled route **0.072 m/s**. The speed contribution exceeded the straightness contribution by **0.330 m/s** (95% date resampling interval **0.042 to 0.615**). The frozen rule returned `speed_led` on these six trials. Two wider 95% intervals chosen after scoring include zero: −0.077 to +0.708 m/s with the expanded percentile method from [#2775](../few-days/README.md#what-to-take-from-it), and −0.098 to +0.759 m/s with Student's t. Which contribution is larger beyond these six trials remains undecided. Noise showed the same ordering on four usable trials, with +0.426 m/s from speed and +0.147 m/s from straightness. This is an exploratory comparison on tracks used in [#2592](https://github.com/DenisSergeevitch/whales2human/pull/2592), which estimated a +0.45 m/s gain with a different reference model across eight tags.

## Matched comparison

A three-step path speed and its chord-to-path ratio multiply to the chord speed. We changed the two quantities from reference to observed in both possible orders and averaged the contributions. We matched on the three speeds and path efficiency before playback and averaged over dates. Observed path speed was 1.310 m/s versus 0.877 m/s for references. The chord used 0.951 versus 0.873 of the sampled path length. Each scored primary trial had five references. Across trials, distances to the closest reference were 0.358–1.318 and distances to the fifth reference were 0.550–1.675, in the plan's scaled units.

| Comparison | Trials / dates | Speed contribution (m/s) | Straightness contribution (m/s) | Chord gain (m/s) |
| --- | ---: | ---: | ---: | ---: |
| Pilot, main | 6 / 6 | +0.402 | +0.072 | +0.473 |
| Pilot, with usable placebo | 5 / 5 | +0.485 | +0.061 | +0.546 |
| Pre-cue placebo on those five tags | 5 / 5 | −0.168 | −0.057 | −0.224 |
| Playback one grid bin earlier | 6 / 6 | +0.076 | −0.047 | +0.029 |
| Playback one grid bin later | 6 / 6 | +0.568 | +0.035 | +0.604 |
| Pilot, references within two hours | 6 / 6 | +0.484 | +0.056 | +0.540 |
| Noise, main | 4 / 4 | +0.426 | +0.147 | +0.573 |
| Pilot minus noise, same four tags | 4 / 4 | −0.053 | −0.058 | −0.111 |

Totals use full precision. On the common panel, the speed-minus-straightness contrast was +0.423 m/s at pilot playback and −0.111 m/s in its placebo, a difference of +0.534 m/s. An ordinary date-resampling interval calculated after scoring ranges from −0.082 to +1.149 m/s. The five-date interval has the same small-sample concern as the original six-date band. Omitting dates one at a time left the speed advantage between +0.231 and +0.426 m/s. Either one-bin shift retained the contribution ordering, while the earlier shift left little chord gain. This sensitivity matters for interpreting a nominal start. The paired pilot-minus-noise gain was −0.052 m/s for the two pilot-first tags and −0.171 m/s for the two pilot-second tags. Four pairs cannot resolve whether the type of sound matters.

## Trial coverage and counterexamples

| Coded tag | Stimulus | Order | Ordinary candidates | Speed (m/s) | Straightness (m/s) | Chord gain (m/s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| W1 | Pilot | 1 | 193 | +0.740 | +0.150 | +0.890 |
| W1 | Noise | 2 | 193 | +0.840 | +0.362 | +1.202 |
| W2 | Noise | 1 | 164 | +0.223 | +0.288 | +0.511 |
| W2 | Pilot | 2 | 164 | −0.012 | +0.125 | +0.113 |
| W3 | Pilot | 1 | 162 | +0.232 | −0.031 | +0.201 |
| W3 | Upsweep | 2 | 162 | — | — | — |
| W4 | Upsweep | 1 | 162 | — | — | — |
| W4 | Pilot | 2 | 162 | +0.690 | +0.103 | +0.793 |
| W5 | Pilot | 1 | 0 | — | — | — |
| W5 | Noise | 2 | 0 | — | — | — |
| W6 | Noise | 1 | 250 | +0.705 | +0.061 | +0.766 |
| W6 | Pilot | 2 | 250 | +0.825 | −0.002 | +0.823 |
| W7 | Pilot | 1 | 33 | — | — | — |
| W8 | Pilot | 1 | 209 | −0.064 | +0.085 | +0.021 |
| W8 | Noise | 2 | 209 | −0.065 | −0.122 | −0.188 |

Straightness contributed more on W2 and W8 pilot trials. The short W5 record yielded no ordinary candidates after masking, while W7's interpolated track had 33 candidates but none close enough. Removing both weak tracks therefore gave the same primary panel. W3 and W4 had no movement data during their upsweeps. W2's pilot placebo window overlapped the earlier noise trial's buffer. The local noise sensitivity lacked three close references for W1, W6 and W8. All six scored pilot trials supported both one-bin shift calculations. The date interval holds the selected references fixed and does not account for all uncertainty in choosing ordinary windows or wider social overlap.

## Replay and interpretation

Use Python 3 with both SHA-256-checked supplements in `DIR`. See the [plan](plan.md) and [source credit](../../SOURCES.md#s2592k-killer-whales-hearing-pilot-whales). No manual step.

```sh
python -I experiments/recheck-killer-whale-path-components/score.py DIR
python -I experiments/recheck-killer-whale-path-components/check.py DIR
python -I experiments/recheck-killer-whale-path-components/intervals.py DIR
```

Expect `speed_led`. A separate implementation reconstructs the trial panel and averages the two possible component substitution orders. It agrees on all 15 trial records, 13 panels, the frozen interval and the decision. The third command replays the post-score intervals using the same 20,000 date redraws and seed, with the #2775 expanded percentile tails and a Student t interval on the six date values. These checks qualify the interpretation of the frozen verdict. Both input files remain with their original publisher under CC BY-NC-ND 4.0.

Five-minute fixes measure coarse movement. Faster steps can include less winding between fixes. The experiment does not supply source-relative headings or exact reception times, and a match on earlier movement leaves boat and activity effects open. To separate acoustic content from shared conditions, a future data release would need more paired playbacks balanced by order and finer tracks linked to the source and exposure clock.
