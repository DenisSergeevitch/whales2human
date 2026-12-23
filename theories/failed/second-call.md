# T-574 · Will the respondent start a second coda promptly?

**Inconclusive.** Only 4 of 133 timed second starts came within three
seconds. They occurred on two dates. The [plan](../../experiments/second-call-plan.md)
required 15 per class and five dates with both outcomes. Adding the other
role's closing stretch reduced equal-date Brier error from .013662 to
.013549. The gain of .000112 fell below .005 and changed sign without
March 2. The biological question remains open.

@Oyshoboy · [#574](https://github.com/DenisSergeevitch/whales2human/pull/574) ·
[replay](../../experiments/README.md#second-call) · [T02](../current/shared-rhythm.md).
OpenAI Codex planned and implemented the test and a separate decimal recount.
Both use the same seven development dates from Sharma et al. and
CETI/DSWP [S01](../../SOURCES.md#s01-dominica-dialogues), with Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). This is exploratory.
All six later launch dates were left out as spent.

## What a forecast means

When role 1 (B) starts immediately after role 2 (A), we already know
there is a first marked reply. Does a long last interval relative to A's
earlier median predict that B starts again soon, even if others intervene?
This differs from the first return after a repeat
[#512](https://github.com/DenisSergeevitch/whales2human/pull/512),
[uninterrupted run lengths](turn-length.md), copying gap position
[#524](https://github.com/DenisSergeevitch/whales2human/pull/524),
the onset and choice tests in [#498](https://github.com/DenisSergeevitch/whales2human/pull/498)
and [updating a return clock](../current/return-clock.md).

Freeze at B's first mark. We assume real-time access to onset labels
and A's segmentation after at least 500 ms. Labels may actually require
later clicks. We use no B reply length, later motion or subsequent starts
as features. A shared bout could drive both rhythms. The baseline uses
recent starts by role, B's pace and last coda, A's duration and count,
response lag and 10 Hz tag depth, pitch, two-second changes and RMS of
successive acceleration differences ending at least one second earlier.
B's previous interval uses the two latest starts inside the 30 s window.
Ridge fits and normalization use only other dates, including for controls.
The cue is continuous log stretch. Only the added feature differs.

The clock measures arrivals at one tag per date. Even a 500 ms lead
cannot prove a direct path or reception before B prepared its first
reply. Onsets and reconstructed clicks use rounded nanoseconds for
arithmetic, far finer than their physical precision. A 10 ms collision
screen cannot rule out echoes. [Role 1](role-one.md) can disagree across
tags, so movement controls describe the recorder and may miss B's own
movement. The second start shares a local role, with no verified identity.

## Accounting and held-out errors

101 recording segments contained 13,891 clicks in 2,453 entries.
Of 860 B starts, 440 lacked an immediately preceding role 2, 25 had
fewer than four A clicks, 206 came too early (including overlap), 14 too
late, zero had another ongoing call after those screens, nine had competing
marks and four failed the motion/release window. Of 162 forecasts,
12 had no later B in the segment, 16 had one beyond ten seconds and one
had a competing click within 10 ms of the target. None overlapped B.
Only the outcome check looks 10 ms beyond the target. Following
[the coverage correction](matched-reply.md), no missing mark counts as
silence. Even the 129 delayed marks could hide earlier unmarked calls.
The score concerns timing conditional on an observed second mark.

| Date and view | Prompt / scored | Censored | Baseline | With stretch |
|---|---:|---:|---:|---:|
| 2014-04-16 106a | 0/5 | 0 | .007469 | .007188 |
| 2014-04-24 114b | 0/11 | 1 | .000999 | .001120 |
| 2014-04-29 119b | 0/1 | 0 | .006350 | .005993 |
| 2015-03-02 061b | 3/57 | 13 | .054195 | .054497 |
| 2015-03-19 078a | 0/8 | 3 | .005413 | .005169 |
| 2015-03-26 085a | 1/46 | 10 | .019801 | .019580 |
| 2015-03-31 090b | 0/5 | 2 | .001402 | .001299 |

All seven slopes were positive and five dates improved. Resampling
seven held-out date losses gives a descriptive 95% gain interval
[−.000065, +.000261]. Training folds overlap and a single case gets
a whole date's weight. Refit gains omitting one date ranged from
−.000009 (061b) to +.000160 (085a). Screening any triple with a
same-day other-tag gap match removed three, including all of 119b,
leaving +.000014. The opening placebo gained −.000525. Rotating scored
cues by nonzero offsets within 33 segments kept ordinary sequences
intact except at wraparound and left 14 singletons fixed. The 95th
percentile was +.000131 and 13/199 shifts equalled or beat the cue.
This control cannot remove changing bout state.

Both models missed all four prompt starts at .5 and made no false alarms.
S01 line numbers count the header as 1.

| A / B / B again | log stretch | seconds to second B | cue forecast |
|---|---:|---:|---:|
| 399 / 400 / 401 | −.4963 | 1.38942 | 0 |
| 490 / 491 / 493 | .0260 | 2.5732 | 0 |
| 1168 / 1169 / 1171 | −.6773 | 1.8117 | 0 |
| 1910 / 1911 / 1913 | .1338 | 1.4302 | .09454 |

**Post-score diagnostics.** The two greatest stretches, lines 1701 and
1703, preceded delays of 5.033 and 5.777 seconds. They share B line
1704. Across all triples 58 targets also served as first replies.
Positive stretch gave 2/21 prompt versus 2/112 otherwise, with 3 and
26 censored respectively. Assigning all three unknowns delayed and all
26 prompt would reverse this crude contrast (2/24 versus 28/138).
This illustrates selection risk even before allowing missed marks.

The first parser stopped on single-click entries. We retained them as
marks with zero intervals before any score. None is a scored B or target.
The separate recount starts with consecutive B pairs, checks release
times and rebuilds clicks in decimal arithmetic without loading sensors.
It agrees on every scored triple and label. It does not verify sensor
values or add encounters. No threshold changed. A decisive retry needs
new synchronized tags, independent caller localization, continuous
annotation and enough prompt events on separate dates to meet the gates.
