# Does a clearer opening deserve more weight?

@SergeyRolich with Codex. Exploratory [T02](../theories/current/shared-rhythm.md)
follow-up to [#5](../theories/failed/latest-gap.md) and
[#389](../theories/failed/level-delay.md). I saw earlier aggregate
failures and examples and checked file availability and digests.
I have not scored this rule. [S04](../SOURCES.md#s04-may-recordings)
on May 20 and 23, 2018 is separate from my Norwegian tests, reused
within this project. Hold dates separate, fit nothing.

If a clearly received rhythm helps the tag wearer match the caller,
weight its first gap more when both clicks stand out. A stable wearer
rhythm or shared activity could do as well. Use the 27 launch clips,
first sheet only, rejecting nonbinary sheets and disputed 140b 27.
Focal 0 is A, 1 is B. Screen B credits against all other same-day
tags including omitted overlapping views (same count ≥4 and every
gap within 2 ms). Treat conflicting B calls as unusable in audit,
never skip forward to a cleaner target. No proof of hearing.

At 1 ms after A click two, require the latest B start within 10 s,
with both first clicks before A starts. Use one forecast per B history,
first qualifying A by decision time. Require both A marks and both
prior B marks to have no other mark within 2 ms by decision and
RMS in ±1 ms ≥6 dB above the median RMS of ten preceding 2 ms
blocks ending 1 ms before each mark. Use raw samples at 60 kHz.
Verify the same on target B offline. Measure cue clarity as the
weaker A excess. Repeat A screen 30 ms earlier as a noise check.

Predict first gap of the next marked B starting within 5 s of
decision, conditional on observable return. Compare repeating B
against moving 10% toward A if clarity ≥15 dB and 2% otherwise.
Also compare always moving 6%. Average absolute error in ms within
date then equally across dates. Report all misses and exclusions.
Require ≥5 scored per date, both clarity classes pooled or inconclusive.
Retire if no average gain against B or worse on either date.
Candidate only if ≥1 ms gain, beats constant mix and 95th percentile
of 999 within-clip circular shifts of clarity labels (seed 528,
zero allowed), and gains remain positive excluding clipped A windows
(absolute sample ≥.999), starts within 100 ms and likely echoes
(A gap within 2 ms of prior B gap), jointly. Otherwise inconclusive.
Give both date gains, leave-one-clip range, manual or independent
source recount. Run python3 -I experiments/arrival_level.py DATA.
