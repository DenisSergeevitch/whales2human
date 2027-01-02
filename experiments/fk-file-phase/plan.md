# Why did the two stations' file boundaries move apart?

2 January 2027 UTC · @ignatnikitenko with OpenAI Codex

[PR #5626](https://github.com/DenisSergeevitch/whales2human/pull/5626)
compared file starts in six-hour blocks. On the same Florida Keys
deployment, a short file could move later starts without losing hours
of audio. An unexplained interval at a join would challenge that reading.
This exploratory audit resolves which file boundaries deserve waveform
checks before pairing concurrent background for [start detection](../../theories/current/start-detection-guide.md).
No translation check, caller, listener, detection or absence claim.

Use [S5626F](../../SOURCES.md#s5626f-sanctsound-florida-keys) deployment
01, both stations, one group including any OpenWhale excerpts. No split.
I saw the parent report, endpoint names, two first December 19 headers
and the [CI clock result](../../theories/failed/channel-clocks.md).
No FK entry found in known faults. Retain the compromised FK01 period
because this tests timing only.

List all audio/ FLAC names at each station from the earliest UTC start
on 19 December 2018 through the earliest on 27 March 2019 inclusive,
ordered by filename timestamp. Abort on ties, missing endpoints,
failed reads or unexpected STREAMINFO (require positive sample count,
mono 16 bit 48000 Hz). Pin generations and first 42 bytes by digest.
For each adjacent start difference d in seconds compare absolute
residuals against 21600 s (one file per parent block) and the preceding
sample count divided by 48000. Report signed sums as well, subtracting
FK02 from FK01, including any difference in number of joins.

Predict duration explains every join within 2 s inclusive, allowing
1 s timestamp quantization plus 1 s margin per six hours, and reduces
the largest absolute error at each station. One violation fails.
List every miss, worst residual after dropping its UTC start date and
repeat with 1 s alone. Rotate durations one file forward cyclically
within station among joins to check whether location matters. This
is a census of listed boundaries. Even exact agreement cannot establish
synchronization or rule out compensating clock and recording errors.

Replay with python3 -I experiments/fk-file-phase/check.py --fetch
and independently recount the worst boundaries from byte fields.
