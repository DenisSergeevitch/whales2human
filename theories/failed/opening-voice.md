# T-684 · Two tags claim the same two calls

**We could not independently identify both callers.** The [length
forecast](opening-memory.md) needs the two earlier calls and the return
to come from the same whale. Three different assignments of the earlier
calls fit every single-wearer label equally well under a simple level
test. Waveform shape and pulse spacing did not settle the disagreement.
Keep the exchange excluded. No labels or forecast scores change.

On 20 May 2018, [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
recorded the following sequence on sw140a clip 16 and sw140b clip 21.
Rows include the header. Lowercase a and b denote recorders and, in
the assignment hypotheses only, their respective wearers.

| Call | Rows a/b | Clicks | Worksheet Focal = 1 | Peak level a minus b | Pulse lag a/b, samples |
|---|---|---:|---|---:|---:|
| H1, older history | 17/13 | 4 | both | +1.1364 dB | 199/199 |
| H2, latest history | 18/14 | 5 | both | +1.6095 dB | 199/196 |
| Q, cue | 19/15 | 5 | a | +5.9997 dB | 194/195 |
| R, return | 20/16 | 4 | b | −13.4899 dB | 199/194 |

This is a retrospective audit of one date, with known labels and
[prior level comparisons](level-delay.md). No held-out encounter.
We used worksheet times to locate clicks. We measured the sound from
the mono FLACs without the worksheet intensity or pulse interval.
The [plan](../../experiments/opening-voice-plan.md) records each step
before scoring it, including the follow-ups prompted by failures.

## A counterexample to using the louder tag

Take the largest absolute sample within ±1 ms of each mark and compare
the two medians per call in digital units. The louder tag was the sole claimant on **11/11** links
(4/4 in clips 15/19 and 7/7 in 16/21). It also picked b on both links
claimed by neither (15/19 rows 2/2 and 6/6). The rule always picks a
side here. These labels are comparisons, not independently known identities.

Add one constant to all a-minus-b levels. All 11 decisions stay correct
strictly between −5.99968 and +2.22646 dB (rounded endpoints). The limits
come from Q and rows 22/18 in 16/21. **Seven of nine double claims can
flip inside this interval.** The examples below were chosen after computing the bounds.

| Relative adjustment to a | H1 | H2 | Q | R | Single claims recovered |
|---|---|---|---|---|---:|
| 0 dB | a | a | a | b | 11/11 |
| −1.35 dB | b | a | a | b | 11/11 |
| −2 dB | b | b | a | b | 11/11 |

Only the last row gives the history needed by the forecast. This shows
ambiguity under a constant gain difference. It does not estimate an
actual recorder error. At either ±6 dB, 10/11 agree. Excluding positions
reaching 99% full scale on either tag leaves 6/6 with at least three
positions, but loses Q. Relative orientation and reflections can also
change received level.

A second possibility is that the flags themselves track local level.
Fit one peak cutoff per recorder in the opposite window to reproduce
its own Focal column. On a15, a16, b19 and b21 this recovers 9/9, 10/13,
6/9 and 12/13 flags, respectively. That is 37/44 vs 29/44 always focal.
It predicts **both** for H1, H2 and even Q. This cannot tell us how
the original annotators decided.

## Can waveform shape settle it?

In the primary test (35743560), compare normalized, signed six-millisecond
clicks on each receiver separately. Take the median best correlation
over all click pairs between calls, allowing ±0.5 ms alignment.
A history needs at least +0.10 for R over Q on both tags. At −0.10
or lower on both, the alternative Q wins.

| History | Tag | Similarity to R | To Q | R minus Q | Range dropping one click |
|---|---|---:|---:|---:|---:|
| H1 | a | .478 | .583 | −.105 | −.124 to −.082 |
| H1 | b | .892 | .394 | +.498 | +.487 to +.525 |
| H2 | a | .294 | .945 | −.652 | −.679 to −.608 |
| H2 | b | .601 | .627 | −.026 | −.041 to −.003 |

H1 gets opposite votes. H2 resembles Q on a but b abstains. H1 and H2
score .560 on a and .551 on b, well below each side's strongest match.
They do not form a stronger third group. Shortening to 2 ms gives H1
margins −.469/+.220 and H2 −.483/+.075. Neither half of the clicks alone
gives a joint decision. Removing near-limit snippets loses all five Q
clicks on a. The strongest apparent pairs also share click counts.

Rebuilding [the timing links](sensor-shape.md) gave 22 unique pairs
(9 and 13) from 177 series and 987 marks on seven sheets. Equal lengths
of at least four, all gaps within 2 ms and an offset within 15 ms of
the other matches' median were required. Shifting one clock by ±1 s
left none. Of 222 linked click views, 23 failed signal support and 44
of the 199 retained reached 99% full scale. At +30 ms none survived.
A separate integer-sample implementation recovered all four margins
within .00001. Projecting each mark from the opposite tag with the
remaining clicks' median offset found the same 36/36 local peaks.
That supports the alignment. Neither direct paths nor emission times
are established on these two clocks.

### Tests outside the disputed sequence

| Method | Correct / wrong / abstained on 11 single claims | Neither claimed but assigned | Relabelings as good or better |
|---|---|---:|---:|
| Opposite-window waveform references | 0 / 0 / 11 | 0/2 | 123/126 |
| Recurring shapes in separate clips | 3 / 1 / 7 | 1/2 | 15/126 |
| Different click counts only | 2 / 1 / 8 | 1/2 | 45/126 |
| Drop near-limit snippets | 2 / 1 / 8 | 1/2 | 45/126 |
| Louder tag | 11 / 0 / 0 | 2/2 | 1/126 |

The primary comparison lacked usable b recordings for both a-only
references in 15/19 (10/8 and 18/14). This blocked the whole 16/21
test. In the reverse direction neither remaining b-only case cleared
both margins. Always choosing the training majority gets 2/4 on 15/19
and either 5/7 or 2/7 on 16/21 because training there ties. The script
now prints both tie choices instead of taking b by row order.

In the follow-up (8dd4af0b), search for the third-best recurring waveform
on the same recorder in a2, a3 and b26, with no reference labels. Of
105 reference series, none matched the duplicate screen and 38 on a,
42 on b had three usable clicks. Requiring .70 and a .10 lead gives
a, a, a, abstain for H1 through R. The method recovers 2/4 and 1/7
single claims and calls 16/21 rows 22/18 **a** despite a b-only credit.
The two sensitivity rows repeat this method. The different-count screen
leaves too few references on a for H2 and Q. Removing near-limit
snippets leaves H2 below the .10 lead and Q without usable clicks on a. No method clears the
eight-correct, zero-error and neither-claim guards together.

The comparison enumerates all 6 × 21 assignments preserving single-claim
counts within each window, refitting where needed. It scores correct
minus wrong and counts ties. These are label checks on correlated calls,
not population probabilities. The gain challenge (1747c01e) followed
the perfect forced-choice score.

## Stable pulse spacing survives wrong pairings

Finally (490ce06c), measure the strongest absolute autocorrelation lag
from 1–7 ms inside each click. At 60 kHz, six samples are 0.10 ms.
Of 222 views, 214 clear the energy-normalized threshold. Of 44 series
views, 41 have stable lags. All four calls above agree across tags
within six samples, yet even Q and R differ by only five samples on a
and one on b. Neither history can separate the templates by 0.20 ms.

| Clips | Actual agreements | Nonzero rotations of b in row order |
|---|---:|---|
| 15/19 | 8/9 | 6–7/9 over eight shifts |
| 16/21 | 12/13 | **12/13 at all twelve shifts** |

Removing near-limit snippets leaves 4/9 vs 2–3/9 and 9/13 vs 9–10/13.
An independent FFT calculation reproduced every primary rotation count.
The lag can reflect the recording path. See the [earlier pulse
audit](../../discoveries/pulse-views.md) on different recordings.

## Replay

Use the [seven S04 pairs of files and Python environment](opening-memory.md#reproduce-the-follow-up).
The [manifest](../../experiments/sensor-shape.sha256) pins all 14 inputs.
The scripts need no other audio, models or manual classification.

```sh
python3 -I experiments/opening_voice.py "$D/S04"
python3 -I experiments/opening_voice_refs.py "$D/S04"
python3 -I experiments/opening_voice_check.py "$D/S04"
```

The [primary](../../experiments/opening_voice.py), [reference](../../experiments/opening_voice_refs.py)
and [independent check](../../experiments/opening_voice_check.py) print
row-level decisions, controls and thresholds. To decide the actual
callers we need an independent source location for each call, for
example synchronized multichannel recordings with measured tag positions
and a check for reflections. The original timing and quiet-period
requirements would still apply.
