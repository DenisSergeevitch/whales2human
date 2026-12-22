# T-912 · Did the three clicks reach the recorder before a new bank?

**No verified example.** Five sound clips support the timing of
the marked clicks. The wearer was already ascending before all
five openings. None passed the posture check for scoring a bank.
A whale could still roll while ascending.

@SergeyRolich with OpenAI Codex · [#912](https://github.com/DenisSergeevitch/whales2human/pull/912)
· [T01](../current/dive-intention.md)
· [advance plan](https://github.com/SergeyRolich/whales2human/blob/36bb9a6c89627fb5fbec76f02665fdc45faf2012/experiments/arrival-bank-plan.md)
· [decisions](../../experiments/arrival-bank-plan.md)
· [replay](../../experiments/README.md#t-912--arrival-and-bank-onset)

## What we could check in sound

The [#2 index](../../experiments/recipient/wham.csv) links five
[WhAM stereo clips](../../SOURCES.md#s07-wham-clips) anchored on
nonwearer series to one stretch of 061b on March 2, 2015. These
placements were inferred partly from click timing. The release
does not supply the clip-to-deployment clock. This is a consistency
check, with no independent validation of that link.

At 120 kHz use a fourth-order Butterworth bandpass from 2 to
18 kHz forward and backward. On each channel take the weakest
of three absolute peaks within ±0.5 ms of the annotated clicks.
In all five clips it exceeded every result from displacing the
triple by ±5, 10, …, 50 ms. All 30 peaks were within 26 samples
(0.217 ms). Two channels measure the same event. The peaks could
include reflections. No sound path or independent caller position
was available.

| Clip | S01 line | Click three after first, s | Rise before first, m | Highest absolute pitch in window |
| --- | ---: | ---: | ---: | ---: |
| 1414 | 206 | .718 | 2.68 | 61° |
| 1415 | 207 | .724 | 2.90 | 62° |
| 1416 | 211 | .824 | 2.94 | 78° |
| 1417 | 213 | .795 | 2.87 | 82° |
| 1418 | 215 | .842 | 2.52 | 85° |

Post hoc, [pressure](../../SOURCES.md#s06-depth-and-posture)
fell over the two seconds ending 0.3–0.4 s before the first
mark, allowing for the ±0.2 s alignment check. Even the raw
roll angle departed by over 5° before each first mark, but
roll near vertical is hard to interpret. Two rows (207, 213)
were too close to prior decisions. The remaining three failed
the pitch screen. These clips cannot establish an onset after
arrival, or what the wearer perceived.

## The wider annotation test

Use five dates separate from [#798](https://github.com/DenisSergeevitch/whales2human/pull/798)
and [#906](https://github.com/DenisSergeevitch/whales2human/pull/906).
All have prior research use, including [#37](../current/entry-motion.md).
One tag per date, no training or new confirmation. Require a
nonwearer in [S01](../../SOURCES.md#s01-dominica-dialogues)
and one [S19A](../../SOURCES.md#s19a-retagged-deployment) record
with matching tag, start and first two intervals, nonfocal and
role other than one. In 2016 only S19A applies. The annotations
share sources. No stable caller identity follows from a role.

At the third mark within 1.5 s, discard competing marks within
2 ms and completed two-gap copies within 2 ms per gap starting
within one second, using marks through the decision. Keep decisions
at least six seconds apart before testing sensor coverage. Use
the #37 release cuts, from the sample at or before two seconds
before click one through five seconds after the first sample at
or after click three. Require finite pitch and roll with absolute
pitch below 60° throughout. This retrospective quality screen can
remove later turns. Require roll within 5° of its initial value
through decision. Count a bank if three consecutive subsequent
samples at 10 Hz lie at least 10° from that initial value on
the same side. This detects a threshold crossing. Smaller shifts
could have begun before the cue.

Compare the identical window 15 s earlier on the same wearer,
also stable through its decision. Match local activity only
through proximity and initial roll stability. Controls can
contain calls. Shared dive phase, differences in prior speed,
and annotation quality can still explain a contrast.

| Tag and date | Series / clicks | Wearer | Prefix | Label | Competing | Spacing | To motion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 106a · Apr 16 2014 | 107 / 717 | 50 | 0 | 2 | 1 | 25 | 29 |
| 114b · Apr 24 2014 | 50 / 251 | 28 | 0 | 0 | 0 | 10 | 12 |
| 061b · Mar 2 2015 | 1284 / 7164 | 413 | 2 | 12 | 43 | 438 | 376 |
| 085a · Mar 26 2015 | 436 / 2466 | 203 | 4 | 1 | 4 | 103 | 121 |
| 103a · Apr 12 2016 | 134 / 659 | 47 | 0 | 0 | 2 | 37 | 48 |

The clearest example of dependence is 085a. After S01 line 1650,
the bank began at sample 11980 + 31 = 12011. The earlier comparison
for line 1655 counted a bank at 12128 − 150 + 33 = 12011.
The apparent success against one control and miss against another
involve exactly the same change. Even different threshold times
can reflect one movement. We weight dates equally and show sensitivity
to removing each date instead of treating windows as independent.

| Tag | Outside coverage | Pitch or missing | Prior roll | Control quality / prior roll | Pairs | After / earlier | Both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 106a | 19 | 10 | 0 | 0 / 0 | 0 | – | – |
| 114b | 0 | 11 | 0 | 1 / 0 | 0 | – | – |
| 061b | 0 | 98 | 168 | 5 / 52 | 53 | 11 / 9 | 4 |
| 085a | 0 | 5 | 66 | 0 / 23 | 27 | 6 / 5 | 3 |
| 103a | 0 | 45 | 3 | 0 / 0 | 0 | – | – |

## Decision and next test

**Inconclusive.** Of 586 selected openings, only 80 provided a
stable pair. Two dates qualified, below the planned three. There
were 17 banks after the opening versus 14 earlier, including seven
pairs with both. The equal-date excess of 3.74 percentage points
missed the planned five. Dropping 061b left 3.70 points and dropping
085a left 3.77. These annotation comparisons include no qualifying
waveform checks. They cannot establish a response.

Reselecting at −0.2 and +0.2 seconds yielded +4.51 and +4.66
points across 83 pairs each. On 061b alone the later alignment
reversed the difference (11 vs 12 in 56). A 30 s control yielded
+12.38 points on 75 pairs, showing sensitivity to comparison time.
A second implementation reconstructed the motion codes for all
586 decisions and controls from the selected source rows, including
the shared onset and the independent pressure calculation. It shares
the selection and the assumed file clock.

On at least three new dates, require continuous synchronized audio
and orientation, locate the caller independently with a second
tag or array, separate direct from reflected arrivals and bound
the relative clock error. Require stable posture through the latest
plausible arrival and motion beginning after it. Match prior speed
and pitch as well as roll. Repeat the five-point comparison and
retain the earlier controls. Recording a direct sound at the tag
would still leave perception and causation open.
