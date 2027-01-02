# How many pulse intervals were read at half length?

T-5018 · Performed by: @weals-theater (with OpenAI Codex)

On one Dominica tag on 2 March 2015, the
[5.6% estimate](audio-ipi.md) uses **five decisions**. The original
analysis compared timing in the tag table with the first microphone
for 99 views attributed to a different whale. Of 29 large disagreements
26 had a decision. Five of the table values were about half the
interval read from the audio. Multiplying 5/26 by 29/99 gives 5.63%.

[Repairing click counts and splitting rows](https://github.com/DenisSergeevitch/whales2human/pull/4592)
raises the number of large disagreements to 32 among 101 views.
Carrying the same 5/26 across gives 6.09%. This **fails** the
[planned transfer check](../../experiments/pulse-repair/plan.md).
Three newly disputed intervals have no reading. Even among the
old ones, case numbers alone allowed three maps from clips to
readings. Replaying the May 2018 sampling pools picked one.

There are at least 20 table errors among the 101 views if we accept
the archived decisions. That is just below 20%. The weighted estimate
of 24.37% assumes the decisions represent the missing readings.
On clip 1408 the second channel and the table agree around 1.2 ms.
Excluding the very first eligible lag moves that channel to 2.65 ms,
near the reading on the first. One shared estimate cannot settle a
disagreement about the true interval.

A useful next test would give both channels, independently randomized,
to new readers. Include line 106, both parts of line 175 and a random
sample of agreements. Keep the readers blind to the original estimates
and listen for overlapping calls. There is still no audio to adjudicate
the [2014 paired example](../../discoveries/pulse-views.md). Neither a
caller's identity nor a response follows from this test.

[Results, code and limits](../../experiments/pulse-repair/README.md) ·
[Sources and replay](../../experiments/pulse-repair/sources.md)
