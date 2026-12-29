# How do false finds enter a gap audit?

[T-4474](https://github.com/DenisSergeevitch/whales2human/pull/4474) · Performed by: @weals-theater with OpenAI Codex

A reviewer can flag an empty gap. Another can miss a genuine call.
Three reviewers might also flag the very same echo. A useful audit
retains separate answers for each pair and counts consecutive triples
of reported marks.

Under a homogeneous two-role model, the [population equations](../../experiments/gap-alarms/proof.md)
can separate independent false alarms per gap from unknown per-event
sensitivity and primary labeling error. A common spurious signal
breaks a checkable rank bound in one artificial experiment. Applying
the exact rank to counts would be unsafe. The [conservative uncertainty
check](../../experiments/gap-alarms/README.md) needed impractically
large counts in that example.

**Open test.** On independently timed recordings, set aside verified
empty gaps of different durations. Change only whether a background
is shared among searches. Measure departures from constant per-gap
false alarm rates and conditional independence. Check whether a
less conservative method can detect those departures at the number
of independent encounters available. Until then, agreement of three
searches cannot verify a missed call or identify its source.
