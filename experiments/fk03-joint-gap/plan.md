# Can two stations warn us where a third recording breaks?

2 January 2027 UTC · @ignatnikitenko with OpenAI Codex

[PR #5630](../../theories/failed/fk-file-phase.md) found residuals
of +21981.502 and +21996.276 seconds at FK02 and FK01 joins starting
10 and 11 March 2019 UTC. On those same deployment dates, a comparable
break at FK03 nearby in calendar time would favor a shared period of
risk over unrelated local breaks. This would help screen background
windows for [concurrent detection](../../theories/current/start-detection-guide.md).
This exploratory archive audit cannot identify a common cause or pass
a translation check. No prediction of calls, recipients or silence.

Use [S5626F](../../SOURCES.md#s5626f-sanctsound-florida-keys) FK03
deployment 01 only for scoring. I saw the parent results, deployment
metadata and the first 18 December FK03 object and header. Keep all
three stations, adjacent dates, uncertain excerpts and any OpenWhale
copies in one group. No training or independent encounter split.

Follow the [parent](../fk-file-phase/plan.md) from earliest 19 December
2018 start through earliest 27 March 2019 start inclusive. Sort all
audio/ FLACs by embedded UTC stamp including suffixed files. Abort on
missing endpoints, ties, read failure or first 42 bytes without FLAC
STREAMINFO of length 34, mono 16-bit 48000 Hz and positive samples.
Pin object generations and prefix hashes. For each consecutive pair
subtract first file samples / 48000 from elapsed start seconds.

Predict at least one residual in [21000,22200] seconds (six hours
within ten minutes, wider than both known excesses) assigned by first
start date to 9–12 March inclusive, allowing one more day either side
of the parent pair. Also require at most 5% of all 98 circular placements
of that four-day window on 19 December through 26 March to include
such a hit. Otherwise fail. Count uncovered dates and abstain if any
lack a start. This measures calendar specificity given this listing,
without assuming exchangeable dates. Report every absolute residual
above 2 s as in the parent, repeat with any positive residual above
one hour and remove the largest absolute join (earliest tie, keep
calendar fixed). Check whether the nominal uncovered intervals
[first start + duration, next start) actually intersect either parent's
two published intervals. Recount extremes from separate byte ranges.
