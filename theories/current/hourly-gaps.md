# Could a repeated technical break explain a missing start?

T-4954 · [#4954](https://github.com/DenisSergeevitch/whales2human/pull/4954) · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**A fixed hourly schedule cannot reach one critical window if
the listed search marks are reliable.** This is a limit on one
possible source of missing data. The actual recorder settings
remain unknown.

On 2 March 2015 [T-4557](https://github.com/DenisSergeevitch/whales2human/pull/4557)
needs a missing coda start in each of 16 particular gaps to erase
an excess of label changes with only 239 additions. The shortest
required window lasts 1.4731 s. A [DTAG-3 manual](../../SOURCES.md#s4954d-dtag-3-timing-metadata)
describes briefly bypassing all hydrophones to measure noise. We
asked if a ten-second break recurring at about hourly intervals
could overlap that window.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) 342 additions are the fewest, and four gaps have to hold one of them: 2, 6, 11 and 24 in the [numbering of T-4557](../../experiments/hidden-boundary/README.md#where-an-independent-check-could-matter). Gap 9 with the window of 1.4731 s ends a conversation there, and no missing start is needed in it. What this page finds about a fixed hourly schedule and that window stays as it is.

[Hide the hour containing the window](../../experiments/hourly-gaps/README.md#hide-the-target-hour)
and use seven other cycles on the same tag. At a period within
0.18 s of 3600, even allowing one second of jitter per occurrence
and five seconds of clock offset, **each of six cycles** has too
many marks for the proposed gap. A joint fit needs permission for
at least 19 spurious marks in one interruption. The coda list on
its own allows a schedule. The [reusable screen](../../experiments/hourly-gaps/method.md)
checks every period in a continuous interval.

The attempt to [predict future interruptions](../../experiments/hourly-gaps/README.md#can-we-predict-an-interruption)
from three earlier cycles abstained on all six tags, even when we
planted gaps. The search list can constrain a proposed schedule
without telling us which instrument events actually occurred.
A different period, irregular losses, an offset change or a
missed annotation could still explain a gap. We cannot equate
a pause in a list with a pause in hunting or absence of calls.

The next test needs recording logs with start times, sample
counts and audio bypass flags. Check whether missing intervals
coincide with those flags or file changes on more than one date.
Reconcile elapsed times between the deployment and both tables.
[Start detection](start-detection-guide.md) still requires audibly
complete coverage and tests with faint and overlapping sounds.
