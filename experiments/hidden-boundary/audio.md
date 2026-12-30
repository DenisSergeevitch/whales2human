# Can the available stereo clips check these 16 gaps?

T-4557 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**No window is fully covered.** On the inferred sw061b clock,
the mapped [S07](../../SOURCES.md#s07-wham-clips) samples reach
only 0.506667 of 99.841500 seconds across the 16 possible start
windows. They touch only gap 2 in the original numbering. This
is a **post hoc** check after the [budget calculation](README.md#where-an-independent-check-could-matter)
and separate from that calculation's plan. No earlier threshold
was fitted to audio. The same deployment, 2 March 2015, supplies
all windows.

| Original 2,829-start analysis | Windows | Any sample | Entire window | Covered / required seconds |
|---|---:|---:|---:|---:|
| Essential on sw061b at 239 | 16 | 1 | 0 | 0.506667 / 99.841500 |
| All eligible on sw061b | 32 | 3 | 0 | 2.046250 / 219.793400 |

For successive listed starts t and u more than 10 and at most
20 seconds apart, intersect [u−10, t+10] with the union of available
stereo spans. A full match must include the right endpoint too.
Lengths use elapsed time, with the right edge of a PCM span exclusive.
The time a bridge could start is a smaller requirement than the
audio needed to identify an entire coda. Even an extra ten frames
of assumed availability at every component edge leaves 15 of 16
windows untouched. Adding a second of required context to both
ends still gives zero full matches.

Following [#914](../../theories/current/stereo-caller-label.md)
and [#2366](../s07-grid-cue-coverage/plan.md), pair S19A lines 2–219,
header 1, in order of REC first appearance, numeric Whale and
line, with ascending clip numbers 1204–1422 except 1390.
Its entire second of stereo samples occurs in 1366 starting
at frame 124,500 (zero based). It adds no samples. Require
120 kHz stereo 16-bit PCM and each mapped length within 2.5
frames of (Duration + 1) × 120,000. Place each start at the nearest
frame to TsTo − 0.5 s, ties to even. Process in start then file
order. For each overlap require a unique placement within ±10
frames agreeing byte for byte with the assembled stereo data in
the intersection. Otherwise start a new component at the nominal
time. This yields 148 components. Counting only nominal crops
or using just the annotation durations and half-second margins
gave the same totals to six decimals.

This tests **availability** under the inferred mapping. A label
or alignment error can change the time assigned to an excerpt.
We did not search for unmarked calls, estimate detector sensitivity
or infer silence. Continuous recordings or equivalent independent
annotations with documented coverage would be needed.

## Replay

Use the original [S19A table](../../SOURCES.md#s19a-retagged-deployment)
in `A` as in the [primary replay](README.md#replay), and point
`WAV` to the 219 numbered WAVs from the [WhAM release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be).
Audio by the Dominica Sperm Whale Project, shared by Paradise
and colleagues, CC BY 4.0. Separate S19A table terms unclear.
The [standalone program](audio.py) checks the
[manifest](../stereo-caller-label.sha256), original CSV and all
WAV digests. Only aggregate counts and hypothetical gap ranks
are reported. Run from the repository root using the Python 3.12
standard library.

~~~sh
D=experiments/hidden-boundary
python3 -IB "$D/audio.py" "$A" "$WAV" experiments/stereo-caller-label.sha256 | diff -u "$D/audio.txt" -
~~~
