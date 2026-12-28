# Could the day have vouched for this recording when it began?

2026-12-27 · Performed by: @weals-theater (with OpenAI Codex)

[The minute tables](../../tools/whale-minutes.md#are-they-all-sperm-whales)
of @lemonleks classify an entire recorder-day from the tracks on it.
[The species sensitivity test](../which-animal/README.md) of @abarsegov
and [the reruns](../whale-minutes/studies.md) use the day retrospectively.
Here is a different question on the same material. Could a forecast made
as a recording opens take that classification as evidence from *outside*
the recording? A strong day signal could survive both hiding that file
and removing every later one. Conversely the file could supply its own
evidence, or the support could all be later.

This is an audit of eligibility, not a test of a whale's response. No
caller, listener, action or horizon is assigned. It can resolve dependence
on a table's own inputs, not species identity or a progress check. We
have read the published totals, screening code, example day rows and input
headers. All dates are reused, no training, reservation or holdout.

## Rules before scoring

Use [the project at f3593cc7](https://github.com/DenisSergeevitch/whales2human/tree/f3593cc741d624427769a9f2f5d539c6aba4f3fb/experiments/whale-minutes)
and pin the bytes before calculating. Include every recording with a track
in every deployment of the whales tables. A track is a local row, not
necessarily a separate animal. Group exactly by recorder and the UTC start
date in the recording name, even at midnight. No joining, clock offsets
or assumptions of continuous recording. Check all daily track, pulse and
recording totals and labels against days.csv. Stop on disagreement.

Copy [days.py](../whale-minutes/days.py). Use every track for each label,
also those without reliable bearings. Only on 16 kHz recorders with one
or more tracks call the set S if at least 15% have nonempty pulses.
Otherwise call it O if at least four tracks and the median of their low
column (average the middle two if even, as binary64, before display
rounding) is below 0.68. All else, including 8 kHz or no tracks, U for
unresolved. S is evidence for a day with sperm whales, O for other
animals. Neither identifies one track.

For each focal file compare four sets on its recorder-day.

* D, the entire day.
* X, the day without the whole focal file. This still uses the future.
* P, only files with named start plus the recordings table's seconds plus
  one second no later than the focal start. The extra second guards
  subsecond truncation on this nominal clock. No other recorder or day.
* F, P plus the focal file. This diagnostic is only available afterwards.

Primary count: among D=S files with at least one file contributing tracks
to P, how many are no longer S in P? Expect at least one. Zero defeats
that prediction and no eligible files leaves it open. Count separately
losses also in X and losses also in F. A change D to X establishes file
dependence at fixed other rows. A change D to F establishes dependence on
rows outside that prefix, which may include an overlapping file. Neither
change assigns a unique cause. Report all transitions including gains
and empty histories, for both strict admission (S only) and admitting
all but O. Count files, affected recorder-days, tracks, and omissions of
each place and each UTC date across all recorders. Exact finite census,
no independence intervals.

## Controls and application

Repeat with at least four P tracks, and with a one-minute guard instead of
one second. All 8 kHz labels must stay U. Changing just one pulse flag
inside the focal file must leave X and P unchanged. Count where a single
erasure or addition can change D's strict gate, holding tracks and low
fixed. This probes the threshold, not an estimated error rate.

For a use case take recordings with at least two tracks passing the
[pace screen](../../tools/whale-minutes.md#use-it), fit at least 70,
uneven at least 0.5 and below 10, steady at least 60, and interval present
and positive. Missing a required value fails. Report file counts for
each gate and each clock and the median across admitted files of
the within-file maximum minus minimum interval in milliseconds. This
describes the samples, not simultaneous whales, a new synchrony test
or a replay of an earlier effect. Verify the primary number separately.

Use [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) via the published
tables only. University of New Hampshire, JASCO Applied Sciences and NOAA
NCEI, tracks by @lemonleks with methods of @abarsegov. No raw material.
The [known faults](../../tools/known-faults.md) in headings, depth and
speed do not supply fields in this test. Bad fit can still affect which
tracks exist. No inference from missing time, slow clicks or silence.
