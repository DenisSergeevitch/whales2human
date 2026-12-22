# F02 · Did the new rhythm start a descent?

The two most promising shallow-water examples looked persuasive in depth alone. Another voice switched from an even rhythm to a split five. At that moment the tagged animal was rising slightly. Twenty seconds later it had moved deeper.

| Development recording | Depth at the call | Change in depth after 20 s | Pitch at the call | First sustained nose-down posture |
| --- | ---: | ---: | ---: | --- |
| 2 March 2015 · row 932 | 6.92 m | +7.10 m | −7.3° | 1.0 s earlier |
| 26 March 2015 · row 1784 | 6.62 m | [+3.09 m](#timing-check) | −16.8° | Already present 10 s earlier |

**Both tagged animals had started tilting down before the new call.** The incoming rhythm cannot explain the start of that tilt. It remains possible that earlier signals or a common activity influenced both whales.

For each event, we picked 20 other times on that tag with similar recent depth, vertical speed, pitch and pitch change. Only 2/20 and 0/20 led to at least a three-metre increase in depth. Those comparisons make the later movement interesting, but the two examples helped determine the target and time window. Matching was imperfect. In the second event the wearer also began a call about 236 ms later.

This is a retrospective case study. The cited dialogue rows use the header as row one. Local role labels can pool animals. No timing comparison here proves the listener heard or acted on a message.

## Timing check

The launch table reported **+4.90 m at 20 s** for row 1784. While checking
alignment for [T-59](cumulative-turn.md) in [#59](https://github.com/DenisSergeevitch/whales2human/pull/59),
we read pressure directly on the [S06](../../SOURCES.md#s06-depth-and-posture)
10 Hz grid. Round ten times [S01](../../SOURCES.md#s01-dominica-dialogues)
`TsTo` to the nearest sample, counting from zero. On sw085a at index 94082,
`p[i+200] − p[i]` gives **+3.09 m**. The original value matches
`p[i+300] − p[i]`, **30 s** after onset. The same [replay](../../experiments/README.md#cumulative-turning)
recovers both starting depths and pitches and +7.10 m at 20 s for row 932.

[The maintainer's check](https://github.com/DenisSergeevitch/whales2human/pull/59#pullrequestreview-6431063615) reproduced +3.09154 m at 20 s
and +4.89811 m at 30 s on row 1784, and +7.10 m at 20 s on row 932.
These are depth changes from S01 onsets, separate from the
[seven observed turns](cumulative-turn.md#movement-check) timed from S19A.
Both cases still clear three metres and both whales were already tilted down.
This check does not reconstruct the 20 matched controls per event.

[Dialogue annotations](../../SOURCES.md#s01-dominica-dialogues) · [Tag measurements](../../SOURCES.md#s06-depth-and-posture) · [Caller result](../../discoveries/dive.md) · [A better listener test](../current/dive-intention.md)
