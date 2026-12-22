# Do overlapping tracks share a gain change or move toward each other?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory plan before scoring

Separate simultaneous level changes, spectral co-movement and a lagged
correction toward the intervening pulse. [#587](https://github.com/DenisSergeevitch/whales2human/pull/587) grouped overlapping clicks,
[#589](https://github.com/DenisSergeevitch/whales2human/pull/589) classified role changes and [#708](https://github.com/DenisSergeevitch/whales2human/pull/708) tested shared tempo. Here we measure
modulation across rows in the same mono recording.

Reuse previously inspected [S04](../SOURCES.md#s04-may-recordings) sound and
labels. Use 27 launch clips of 20 and 23 May 2018, reporting dates separately
and excluding alternative views. Round first-sheet marks to 60 kHz samples.
Worksheet rows are anonymous tracks. No reliable caller identity, assigned
recipient, hearing or behavior outcome. Reused rows, recordings and paths on
one day cannot supply independent replication.

Collect all pairs of different rows in a clip with at least four marks each.
For each pulse find the earliest strongest absolute departure from local mean
over ±2 ms, use that peak in dB and normalize the demeaned ±1 ms around it.
Use squared successive differences summed over the unit pulse as a
frequency-sensitive roughness measure. A pulse must be >6 ms from all other
marks, fully covered and nonzero. Keep intervals between consecutive usable
endpoints that are also consecutive original marks, with duration ≤600 ms.
Consider only adjacent marks within each row, never bridge missing pulses.

H1. Shared changes in received gain should move levels together. Join
intervals from the two rows with strictly alternating endpoints ABAB or BABA,
in either orientation. Compare signs of endpoint dB changes. Require ≥60%
agreement and ≥.05 advantage over pairing each first-row change with every
other eligible second-row change within the same row pair and orientation.
Use all joins, requiring ≥2 per orientation to give a rotation control. A tie
on either side earns half.

H2. A shared change in frequency content should align roughness increments
even without a common level change. In the same joins keep only opposing
nonzero level changes. Score roughness signs as in H1. In the control compare
with every other second-row interval whose level change also opposes this
first one, retaining the matched join only where such a rival exists. Seek
≥60% and ≥.05 over this level-conditioned control. A common angle or changing
background can mimic co-modulation.

H3. A pulse arriving between two other clicks could predict convergence
toward its level. For each alternating chain t1(A), t2(B), t3(A), t4(B),
forecast t4's dB at t3 +3 ms by moving one quarter of the way from t2 toward
t3. Compare mean absolute dB error against holding t2 and moving a quarter
toward t1 (the previous A level). Require at least 5% lower error than both.
Use every alternating chain in either direction. Selection on the later
endpoint and its quality makes this a conditional test. It cannot detect
whether another click will come.

Average comparisons within each unordered row pair then pairs equally.
Primary sample 20 May, where [#636](https://github.com/DenisSergeevitch/whales2human/pull/636) showed substantial overlap. Require ≥20
pairs across ≥3 files per prediction. Report 23 May separately regardless of
support, requiring the same rule there if it reaches that support. Also show
the largest file removed separately for each endpoint and opposite binary
Focal labels only. Do not count dependent joins or rows as independent. No
training. Same-path echoes and uncertain role assignments may align tracks
even without separate whales.

For each prediction call inadequate support inconclusive. Otherwise retire on
any missed condition. Report failures, dependence on the largest group and
separate calculations with another audio decoder. No tuning on outcomes. Seek
independent recordings before generalizing.
