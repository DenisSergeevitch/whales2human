# T02 · A pause before two transients failed to predict the next wearer mark

[@weals-theater, #829](https://github.com/DenisSergeevitch/whales2human/pull/829)
· [plan before scoring](https://github.com/weals-theater/whales2human/blob/0357f7a5e537c13b0b20040b59a77c0a880bfc01/experiments/pulse-reset-plan.md)
· [replay](../../experiments/README.md#two-transients-after-a-pause)

An annotated start can look useful before there is enough sound to recognize
it. [#794](https://github.com/DenisSergeevitch/whales2human/pull/794) saw
opposite gains on two May dates and lost many hits waiting for a third click.
Can a pause before two audible transients help in time? The answer for this
rule was **no**. The pause raised forecast loss even after dropping any
one test recording.

## What was available

We reused Gubnitsky, Mevorach, Gero, Gruber and Diamant's
[S04](../../SOURCES.md#s04-may-recordings) sheets and mono recordings.
This is exploratory. Both dates and their outcomes were already known.
Unlike an event-triggered forecast such as
[#737](https://github.com/DenisSergeevitch/whales2human/pull/737), the
clock ticks every 200 ms, including when no new opening is annotated.

At t, ask if a Focal=1 row starts in (t,t+200 ms]. The most recent such
start must be 1 to 8 seconds old. Prior wearer marks are supplied, even
though a human annotator could have used later context. Only the new
waveform features use strictly elapsed audio. Count a pair D if consecutive
detected transients are 50–300 ms apart, the first 200 to under 800 ms old
and the second already reported. R adds a gap of at least 400 ms from the
preceding detection. The **second** can arrive right at t. A separate
check requires 20 ms margin. The detector needs 610 ms before the first
member can qualify, so some early clocks have limited observable history.

Of 27 launch clips, eight lacked complete binary roles and two had disputed
labels (sw140b 27 and sw143a 8). This excluded 359 rows. The remaining
17 clips had 399 rows, 228 wearer starts and 2,243 marked clicks.
The detector logged 15,379 crossings including noise and possible echoes.
Of 9,991 grid points including zero, 17 lacked the full horizon, 599
preceded any wearer mark and 4,602 were outside the age range. No requirement
for a subsequent mark. Absence of a new row does not establish silence.

| May 2018 | Files | Ticks | Starts | Any pair D | After pause R | Older R | Other-role opening | R and opening |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 9 | 2,648 | 107 | 84/2,176 | 10/115 | 7/115 | 28/206 | 2/8 |
| 23 | 8 | 2,125 | 69 | 45/1,439 | 9/275 | 9/260 | 9/91 | 0/7 |

Fractions give starts per flagged clock. Only seven May 23 clocks had both R
and a Focal=0 opening aged 200 to under 800 ms. All nine hits under R and
all nine hits under the labelled cue that day occurred on disjoint clocks.
These are window overlaps, without matching transients to individual calls.
One pair can flag several clocks.

## Same clocks and outcomes, different forecasts

H includes wearer rhythm and click history. B also sees recent transient
counts, levels and ordinary pairs. Z uses the exact R process one second
earlier. Fit one date at a time. Lower log loss in nats per 1,000 is better.

| Fit → score | H | B | B + Z | B + R | Gain over B | Range dropping one test clip |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 → 23 | 124.063 | **122.380** | 122.546 | 123.845 | −1.465 | −2.147 to −0.849 |
| 23 → 20 | 155.975 | 154.601 | **154.477** | 154.922 | −0.321 | −0.671 to −0.051 |

The planned minimum was +1 on May 23 with wins over H and B+Z. The
training slope on R went from +0.564 to −0.315 on reversal. No threshold
was changed. In sw143a clip 4 at 16.600 s the pair at 15.980 and 16.043
s raised the estimated probability from 24.43% to 33.85%. No new wearer
row began in the horizon. The biggest loss was unflagged. At 65.400 s
in clip 5, the refit reduced 5.82% to 5.01% and row 15 began.

| Guard | May 23 ticks / starts | Gain | Reverse gain |
| --- | ---: | ---: | ---: |
| No wearer click in last second | 1,694 / 67 | −1.823 | −0.466 |
| Later entry brackets horizon, retrospective | 1,692 / 53 | −1.667 | −0.154 |
| Thin to at least 1.2 s apart | 387 / 13 | −1.149 | −1.483 |
| Require second by t−20 ms | 2,125 / 69 | −1.434 | −0.314 |
| Supply both fits with other-role opening | 2,125 / 69 | −1.325 | −0.361 |
| Omit sw140a 15 and 16 on May 20 | 2,125 / 69 | −1.134 | −0.150 |

The last check removes both clips with competing waveform credits in
[#202](https://github.com/DenisSergeevitch/whales2human/pull/202) and
#794. We keep all views from a date together. File omissions measure
influence only. Two reused days cannot estimate between-encounter precision.

## What one recorder can mistake for a pair

After scoring, a synthetic check placed four samples 4 ms apart with
halving amplitudes from 12,000 at 700 ms. The direct cluster alone gave
one detection at 701 ms. Adding an inverted quarter-amplitude copy after
8 ms still gave one. At 80 ms it gave detections at 701 and 781 ms and
set R at 1,000 ms even with the 20 ms guard. This demonstrates an ambiguity,
without estimating how common those paths are in the field.

OpenAI Codex implemented the test for @weals-theater. An independent
implementation used separate event searches, order statistics and a
Levenberg–Marquardt score-equation solver. All 2,125 primary labels, flags
and per-clock gains agreed within printed precision. Both implementations
used SciPy filtering. Truncation checks passed. A separate streaming check
at 1 and 2 s in all 27 clips also preserved detections when the future
was replaced by a loud tone. These checks reuse the same recordings.

The caller, the recipient's actual hearing time and concurrent motion are
unknown. A fresh series might be the wearer's own continuation or a change
in noise. Test future cues against independently localized arrivals and
pre-existing movement on new continuous, synchronized tags before making
a claim about a listener.
