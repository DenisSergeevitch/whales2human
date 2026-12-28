# T-3726 · A fourth microphone missed most distorted copies

27 December 2026 · @ormeilu with OpenAI Codex · [#3726](https://github.com/DenisSergeevitch/whales2human/pull/3726) · [Plan and replay](../../experiments/echo-witness/README.md)

**A second pulse can pass for another source even when we know exactly
where the echo arrived.** In file 003, injection 4, every picked delay
agreed with the inserted one to the sample. The fourth microphone's
waveform match was 0.896. Adding a second component 0.167 ms later
to the reflection reduced the match to 0.748, below the planned 0.80.
The picks stayed put. Conversely a different cut in trial 22 scored
0.895 and was discarded as an echo.

## The attempted forecast

[T-3111](multi-timing.md) found an excess of 85/78 ms triples even on
independent clocks. We tested the first gap alone, rebuilding marks from
three channels on two minutes of the same [S06](../../SOURCES.md#s06-depth-and-posture)
deployment. At 20 ms after A's filtered peak we predicted that the next
mark would arrive 70–100 ms after A with at least one adjacent receiver
delay changed by 1 ms. The fourth channel stayed out until after B.
All times are at the array. Even a direct B pulse could already be
travelling when we issue.

| File | Eligible A | Different direction at 70–100 ms | At >100–130 ms | B history within 15 ms, early / later |
| --- | ---: | ---: | ---: | ---: |
| 003 | 476 | 51 | 44 | 24/31 · 21/32 |
| 009 | 425 | 45 | 37 | 9/30 · 7/28 |

96/901 versus 81/901 is a local timing comparison. Of 903 marks two
were too near the end. There were 718 other gaps, five close directions
(three early) and one last mark without a successor. On 61 early hits
two preceding marks in B's observed direction allowed a pace estimate.
Repeating their interval came within 15 ms 33 times. Another 34 lacked
two such marks and one lacked a full second of history. Using the
outcome direction makes this a retrospective check. Shared activity,
masking and B's existing rhythm remain live explanations. The 15 extra
marks cannot be assigned to responses.

## Give two explanations the same timing

We adapted [T-3109](../current/multi-scene.md) and [T-3110](../current/multi-split.md).
In each pair, the direct pulse, recorded noise, gains and surface image
times stayed fixed. The late pulse was either the first cut again or
a different cut. These are digital alternatives. Two cuts can still come
from the same animal. G checks the change in arrival delays on all four
channels. W additionally requires the two channel 1 waveforms to match.
R uses channel 3, already used in detection, instead. Balanced accuracy
gives equal weight to identifying copies and retaining different cuts.

| File and late pulse | Both arms scored / tried | G | W | R | W copies caught | W different cuts lost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 003 plain | 52/180 | 51.0% | 86.5% | 86.5% | 44/52 | 6/52 |
| 009 plain | 59/180 | 49.2% | 74.6% | 92.4% | 31/59 | 2/59 |
| 003 two components | 74/180 | 50.7% | 53.4% | 57.4% | 5/74 | 0/74 |
| 009 two components | 80/180 | 50.0% | 50.0% | 56.3% | 0/80 | 0/80 |

The extra waveform improved on timing for plain copies. The reference
channel tied or beat it. W missed the 80% recall target even on plain
copies in 009. With the extra component neither minute gained the required
ten points. Restricting to trials scored in all four versions after
seeing the result, W caught 75/107 plain and 2/107 distorted copies.
Even with every lag within 1 ms it caught just 5/147 distorted copies.
A different emitter with exactly the same pulse and paths would be
indistinguishable. These gains depend on deliberately matching geometry.

Selection matters. Of 360 plain copies, 49 had both hidden picks within
4 ms of one another, versus one different cut. Such pairs abstained.
No background alone passed the full paired timing screen. [All losses,
trial IDs and sensitivities](../../experiments/echo-witness/results.txt)
include the original buffer limit. Only 27 and 29 plain pairs would fit it.

## What error rate could we take back to the recording?

On the early hits the witness was weak 12 and 5 times. Among the remaining
39 and 40, G flagged 6 and 4, W and R zero. For the later window G
flagged 0/40 and 2/37, W and R zero, with four weak. None clipped.
Three scored early and three scored later pairs had a competing pick.
The order stayed positive on every scored pair under the two-sample
clock allowance. Peak choice and propagation to an animal remain unresolved.

Suppose half the 79 early decisions were images. Applying each minute's
plain W rates would leave 3.0 + 9.5 apparent exchanges from echoes and
discard 2.3 + 0.7 different pulses. It would also predict about 30 flags
where we saw zero. Even varying the assumed fraction from zero to one
gives expected counts of 4.5–33 and 1.36–21.02, respectively. These
are means, not bounds on observed counts. With distorted copies the
same half-image scenario leaves 18.2 + 20 false exchanges and predicts
only 1.3 flags. [Scenarios at 10%, 50% and 90%](../../experiments/echo-witness/results.txt)
show why zero flags cannot certify two sources.

There is a more basic mismatch. All ten early G flags fit the **bottom**
gradient. None fit the surface gradient. A [follow-up](../../experiments/echo-witness/bottom.txt)
with the weaker T-3109 bottom coefficient left 7 and 1 jointly scored
plain pairs out of 160 per minute, 8 and 1 distorted. Only one plain
pair passed G in both arms. Most trials lost B before classification.
This misses the 20-pair minimum. We cannot estimate how many real pairs
were echoes or correct the original 87 triples.

Both minutes belong to one spent date. Dropping it leaves no test.
Even the sign of a date effect has minimum one-sided probability 1/2.
Retire this waveform rule. Next use an independent deployment with measured
array shape, verified single-source surface and bottom paths, and distinct
simultaneous sources, retaining all abstentions. Only then test a listener's
next click against its own pace with measured cue arrival. See the [chance
guide](../current/chance-summary.md) and [array correction](../current/vertical-line.md).

Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian
Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, *The active space of
sperm whale codas* (2024), [v2](https://doi.org/10.17632/msvscjgtfp.2),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Deployment 1,
13 April 2018. Derived measurements and offline injections only.
