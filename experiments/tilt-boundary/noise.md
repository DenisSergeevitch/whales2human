# Could weaker clicks pick up enough background to create the gain?

**The observed pre-click backgrounds produced little gain in the six
mixtures.** Even allowing arbitrary phase with the same noise power cap
left May and stereo above the bound. Remote was inconclusive under that
stronger test. A pre-click window cannot certify the noise during the click.

[Review by @crimeacs with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/3904#issuecomment-8123283537)
suggested the fourfold-gate bound and simulated noise with varied
levels and colours. We used the original audio to measure the local
background for each selected click. This is a separate check on the
same annotated overlaps. [First follow-up plan](noise-plan.md)
74659e33a4, then [interference guard](phase-bound.md) 7697de0a7d
after seeing the first results. @bojlahg with Codex, exploratory.

## Same comparisons before and after subtraction

In recording order P, R, Q the marked pair is P and Q. Gain is
the absolute tilt difference of Q and R minus that of Q and P.
Positive means P is closer despite being earlier. Keep the
[original marks, gates, sources and exclusions](README.md), the
same 552 triples and equal weighting first within target coda, then
over codas in a file, then over files (REC chunks in stereo).
For every band and channel subtract pre-click power B from measured
power Y before computing tilt. Both use the same mean removal and
Hann window. The mono background is 32 ms earlier and the stereo
background 10 ms earlier. All results below are in dB except counts.

| Set | Triples / codas / files | Raw → corrected | P closer after | Positive files | Corrected leaving one file out |
| --- | ---: | ---: | ---: | ---: | ---: |
| [May](../../SOURCES.md#s04-may-recordings) | 155 / 109 / 12 | 5.8896 → 5.8927 | 132 | 12 | 5.374–6.237 |
| [Remote](../../SOURCES.md#s62r-remote-codas) | 211 / 138 / 14 | 3.0296 → 3.0770 | 173 | 13 | 2.759–3.413 |
| [Stereo](../../SOURCES.md#s07-wham-clips) [difference](../../SOURCES.md#s19a-retagged-deployment) | 186 / 93 / 7 | 1.1020 → 1.1022 | 133 | 7 | 0.973–1.229 |

May 20 and 23 separately gave 5.961 and 5.688. Requiring Y ≥ 10B
in every cell of all three clicks left 151, 159 and 185 triples with
corrected gains 5.932, 3.228 and 1.108. Excluding any stereo triple
touching a listed [overload](../coda-two-listeners/letters.csv)
from [@crimeacs, #3608](../../theories/current/coda-two-listeners.md)
removed 19, leaving 120/167 wins and 1.107 across seven chunks.
The flags cover only the annotated subset of clips. Other clipping
may survive. Files can share a date. All stereo clips reuse one tag.

## A common waveform at different levels

Take the actual Q waveform as a common template within each triple.
In each channel scale it to match each position's estimated signal
power summed over the bands. The amplitude multiplier is
sqrt(sum(Y−B) at position / sum(Y) at template). Add the position's
recorded pre-window in samples, with both stereo channels together.
Repeat with its polarity reversed and with P or R as template. The
template carries its original contamination, common to all three
positions up to scaling. No simulated clipping or selection of new
triples. A scaled copy alone has identical tilt at all positions.

| Set | Q plus / minus | P plus / minus | R plus / minus | Triples failing a second fourfold screen, in column order |
| --- | ---: | ---: | ---: | --- |
| May | 0.0033 / −0.0058 | −0.0027 / 0.0003 | −0.0161 / −0.0244 | 0, 0, 1, 0, 3, 3 |
| Remote | 0.1364 / 0.1274 | 0.1292 / 0.1536 | 0.0624 / 0.0844 | 10, 9, 8, 10, 12, 12 |
| Stereo | 0.0032 / 0.0043 | 0.0026 / 0.0025 | −0.0135 / −0.0099 | 0, 0, 0, 0, 1, 1 |

The last column counts diagnostics. Every mixture kept the original
denominator. These six cases do not sample all possible alignments.

## How large could a spurious gain be?

Assume the three clicks have identical underlying tilt and that the
noise power in each band and channel during a click is at most B.

* **Additive power.** The gate Y ≥ 4B gives clean power in [Y−B, Y].
  The largest displacement per log power is 10 log10(4/3) = 1.2494.
  Each contribution has one sign, so a high-minus-low tilt moves by
  at most 1.2494, and two tilts can separate by at most 2.4988.
  Subtracting two channels doubles the pair limit to 4.9975.
* **Arbitrary phase.** Adding waveforms can create cross terms.
  With the same cap on the noise norm, the triangle inequality gives
  clean band power between (√Y−√B)² and (√Y+√B)². This covers any
  phase relationship in the windowed Fourier coefficients.
* For each click take the smallest possible clean tilt using the
  lower endpoint for numerator cells and the upper for denominator
  cells. Swap for the largest tilt. Subtract this interval from
  measured tilt to bound the error. The largest distance between
  the Q and R error endpoints bounds their measured separation
  under equal clean tilt. Gain cannot exceed that separation because
  the P error is subtracted. Average these per-triple bounds with the
  original weights. This bounds what the null can generate, **not**
  the amount to subtract from a gain when true tilts differ.

| Set | Gate alone, additive | Measured B, additive | Measured B, arbitrary phase | Observed |
| --- | ---: | ---: | ---: | ---: |
| May | 2.499 | 0.023 | 0.514 | 5.890 |
| Remote | 2.499 | 0.428 | 5.786 | 3.030 |
| Stereo | 4.998 | 0.0024 | 0.227 | 1.102 |

The additive bound uses the measured windows. The mixtures replace the
signal and include interference, so their gains need not fall under
that bound. Remote's larger arbitrary-phase bound does not establish
that noise caused its gain. A louder transient during the click can
invalidate either bound. Level as a predictor, changing recording
geometry, different sources and selection by annotation remain open.
No new independent encounters or evidence about recipients.

## Replay

Follow the [input and software instructions](README.md#run). Run
measure.py, score.py and check.py first. Keep the same private O.

~~~sh
python experiments/tilt-boundary/noise.py "$M" "$R" "$W" "$T" "$O"
python experiments/tilt-boundary/check_noise.py "$M" "$R" "$W" "$T" "$O"
~~~

The first program writes private noise.csv and prints the summaries.
The second shares decoded samples, flags and locators, then uses
periodograms, explicit enumeration of endpoint combinations, an
alternative scaling of each mixture and a separate aggregation loop.
Expect 552 checked triples. Codex wrote both paths. This checks
arithmetic on the same recordings. No separate analyst repeated
the audio test.
