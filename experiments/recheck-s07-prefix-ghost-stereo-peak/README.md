# Can the stereo filter report a click before its samples arrive?

2026-12-26 · @SeiOkami with Codex · T-2001 follow-up · one spent encounter

**The registered detector error did not occur in the waveform-addition control.** Adding a real stereo click with two delayed copies at 30 dB created **0 of 139** threshold crossings before its known start. The forward/backward detector had the same 4 early crossings with and without the addition, and recovered 137 of 139 additions within 2 ms. The forward-only detector, with the same magnitude response, recovered 138. The registered five-percentage-point prediction fell short at every supported REC omission. [Frozen plan](plan.md)

On the source recordings, replacing the samples after a fixed deadline changed the forward/backward detector's earlier decisions at **211 of 1,271 marked locations**. It changed **0 of 1,271** with the forward-only filter. This measures sensitivity to future audio in the detector's input. The native location of a mark can follow an earlier part of the same real arrival. The two input views in this comparison lack independent onset labels, and the result does not identify which decision is physically correct.

## Known-support additions

The comparison uses the same stereo background before the onset of each addition. It scales the direct and delayed-copy waveforms to matched peak levels within each site and level. Two delayed copies begin 36 and 96 frames after the direct waveform. The analysis gate ends six frames before the first possible added energy. All four arms preserve the input prefix exactly. No forward-only result changed in the prefix, at the registered sample tolerance or the threshold decision.

| Added waveform | Forward/backward early | Forward/backward recovery | Forward-only early | Forward-only recovery |
| --- | ---: | ---: | ---: | ---: |
| Untouched background | 4/139 | 5/139 | 4/139 | 6/139 |
| Direct, 20 dB | 4/139 | 136/139 | 4/139 | 135/139 |
| Direct, 30 dB | 4/139 | 137/139 | 4/139 | 138/139 |
| Delayed copies, 20 dB | 4/139 | 134/139 | 4/139 | 134/139 |
| Delayed copies, 30 dB | 4/139 | 137/139 | 4/139 | 138/139 |

Both filters satisfy the 80% recovery requirement at 30 dB. Every early detection in the added arms was already present at the same site with no addition. No added arm created or suppressed an early decision. These fixed windows, gains and filters bound the comparison. Other onset definitions, waveform shapes and threshold rules can produce different behavior.

The 219 verified WAVs yielded 218 mapped crops, 71 exact overlap links, 148 mapped components and no inconsistent or unresolved links. The 1,310 reconstructed marks collapsed to 1,295 locations. Injection screening recorded 296 background proximity failures, 34 donor proximity failures, 16 partial-coda views, 12 donor rail failures and one weak donor. Another 798 eligible locations shared a component whose first eligible location in annotation order was selected. These are view-level exclusions where a duplicate could be tried. Of 147 selected sites on nine chunks, 139 on six chunks cleared the five-site REC floor. Their counts were 36, 27, 14, 18, 21 and 23. Removing the largest chunk leaves 103 cases with no created crossing. Every deletion-based equal-REC estimate is zero. These chunks all come from one date.

### Post hoc peak-to-gate check

In the original addition, the cut starts 90 frames before the selected donor peak, placing the peak 96 frames after the early gate closes. That gap can attenuate backward ringing before it reaches the gate. To test a shorter gap, we reused the same sites, thresholds, peak levels, echo delays and onset-relative gate. We cut the donor beginning two frames before its selected peak, ramped the first three frames from zero to full amplitude, and kept the original end and end taper. The selected peak then falls eight frames after the gate closes. All 139 original sites remained eligible. Every addition still has a known zero-support prefix through the gate. [Review by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3958#issuecomment-8123273695).

| Shortened addition | New crossings, forward/backward | Recovery, forward/backward | New crossings, forward only | Recovery, forward only |
| --- | ---: | ---: | ---: | ---: |
| Direct, 20 dB | 6/139 | 127/139 | 0/139 | 128/139 |
| Direct, 30 dB | 38/139 | 110/139 | 0/139 | 137/139 |
| Delayed copies, 20 dB | 6/139 | 132/139 | 0/139 | 131/139 |
| Delayed copies, 30 dB | 33/139 | 127/139 | 0/139 | 138/139 |

Both methods still had four early crossings on untouched backgrounds, and none were suppressed. The closer, shortened additions show that the filter can create pre-onset crossings on these backgrounds. Shortening the ramp and removing the earlier donor samples also changes the waveform. This diagnostic establishes sensitivity to a different known-onset input, without isolating the number of frames as the sole cause of the change. The direct 30 dB arm recovered 79.1% with forward/backward filtering, below the registered 80% floor. The registered long-lead result applies to its tested pulse and gate. Natural calls still lack labeled onsets.

## Source-recording comparison

A detector decision is available by the deadline set 30 frames before the reconstructed mark. The tested gate ends 36 frames before the mark. Replacing its future with a constant extension changes which crossings are reported before the deadline. “Full only” and “extension only” count decisions made in only one input.

| Reference shift | Locations | Forward/backward full only | Forward/backward extension only | Forward-only changes |
| --- | ---: | ---: | ---: | ---: |
| −30 frames | 1,271 | 174 | 109 | 0 |
| 0 | 1,271 | 145 | 66 | 0 |
| +30 frames | 1,271 | 63 | 36 | 0 |

At the unshifted reference, 459 locations crossed on the full input and 380 on the extended input with the forward/backward method. The forward-only method crossed on 628 in both views. Within the separate window around the source mark, recoveries were only 199/1,271 and 242/1,271 for the forward/backward and forward-only methods. Even the highest recovery in the shifted comparisons was 619/1,271. Thus this comparison misses the 80% visibility gate and remains a diagnostic of input dependence on selected locations. The native roster excluded 16 partial and 13 rail-limited views at each shift. These are view-level attempts, and later valid duplicate views can retain the location. Independent arrival labels would be needed to score errors on actual onsets.

## Reproduce

Use Python 3.11+, NumPy and SciPy. Tested with Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2, single-threaded. Supply the external pinned S07 WAV directory and S19A CSV in a full checkout. The optional private ledger is used for exact case agreement. Keep it outside the public tree. A sparse local checkout can read the pinned manifest directly from its local base commit.

```sh
python -I -X utf8 experiments/recheck-s07-prefix-ghost-stereo-peak/score.py "$S07" "$S19A" --cases "$PRIVATE_CASES"
python -I -X utf8 experiments/recheck-s07-prefix-ghost-stereo-peak/check.py "$S07" "$S19A" --cases "$PRIVATE_CASES"
```

Add `--review-gate` to the scorer command for the post hoc shorter-cut results. Use a different output path if saving that run's optional private ledger.

The checker independently rebuilds the rational-clock annotations, exact overlap offsets, candidate roster, filter padding and trailing threshold calculations from source files. It compares every gate event frame, the 139-site primary result, the REC deletions and all native shifts. Analysis was performed locally after plan registration and before a public draft. The original prediction and thresholds were preserved. The only setup correction was reading the pinned manifest from the local Git object when it is omitted by sparse checkout, before scores were computed.

One encounter, sw061b on 2 March 2015, supplies all audio and both channels. Field recordings are by the Dominica Sperm Whale Project. S07 is the 2025 Paradise et al. WhAM release `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`, CC BY 4.0. S19A is the DSWP retag by Assayag, Gero, Paradise and Diamant at `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`. Its separate terms are unclear, so this contribution links to the source. Both replays verify the repository's [pinned checksums](../stereo-caller-label.sha256). Credit the inferred annotation join to [#748](https://github.com/DenisSergeevitch/whales2human/pull/748), the overlap method to [#83](https://github.com/DenisSergeevitch/whales2human/pull/83) and the exact alignment recipe to [#2345](https://github.com/DenisSergeevitch/whales2human/pull/2345). [S07 audio](../../SOURCES.md#s07-wham-clips), [S19A labels](../../SOURCES.md#s19a-retagged-deployment)
