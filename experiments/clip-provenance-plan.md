# Can normalized pulses reveal which clip or tag supplied them?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory plan before scoring

Test file memory, recorder classification across files and transfer of that
classification to the other focal label. [#589](https://github.com/DenisSergeevitch/whales2human/pull/589) classified onset roles and [#215](https://github.com/DenisSergeevitch/whales2human/pull/215)
tested caller returns. Here recording provenance is the target, with spectral
and background controls.

Reuse previously inspected [S04](../SOURCES.md#s04-may-recordings) sound and
labels. Use 27 launch clips of 20 and 23 May 2018, reporting dates separately
and excluding alternative views. Round first-sheet marks to 60 kHz samples.
Worksheet rows are anonymous tracks. No reliable caller identity, assigned
recipient, hearing or behavior outcome. Reused rows, recordings and paths on
one day cannot supply independent replication.

For each row with binary Focal and at least four marks take its first pulse
and a background cut centered 40 ms earlier. Require each center >6 ms from
other marks and the background clear of all marks. Locate the first greatest
absolute departure from the mean over ±2 ms and normalize the demeaned ±1 ms
around the selected peak. Require both cuts complete and nonzero. Exclude
both rows of any cross-file equal-length pair within date matching every gap
within 2 ms. Use mean of best three similarities from each candidate file and
role, or all if fewer. Pulse similarity is peak absolute normalized
correlation allowing shifts ±15 samples with zero padding. Controls
substitute background similarity, negative absolute peak-level difference in
dB and negative absolute difference of roughness (sum of squared successive
differences in the unit pulse). Use ties within 1e-9 as half credit.

H1. A waveform signature persists across separated calls within one file. For
each query compare its own file to every other file on the same recorder,
using only examples with the query's Focal label. In the query file require
other rows starting at least five seconds away. Require at least three
examples per candidate and truncate both files to the same count in onset
order. Average wins over available rivals then queries then files. Seek >60%
and a lead over level, roughness and background in each date. Require three
query files and 20 scored queries per date.

H2. A recorder signature generalizes to unseen files within role. On 20 May
only (two recorders), withhold the entire query file. Use the query's Focal
label as the reference label. Average file scores within each recorder,
requiring two eligible files per side with ≥3 examples per file. Prefer the
higher recorder score. Average hits over queries within file, files within
recorder and both recorders equally. Require >65% and a lead over all three
controls. Candidate file labels are supplied. No model training or cross-date
calibration.

H3. A recorder signature independent of the Focal grouping should survive
swapping the reference role. Repeat H2 with only the opposite role in all
candidate files, keeping the query role known. Require >60%, beating
background and level and losing at most five percentage points relative to
same-role performance on exactly these queries. This tests whether the
receiver fingerprint transfers across apparent sources. A failure also admits
unbalanced role coverage or changes of path.

For H2 and H3 use common eligible queries and require two query files and 15
queries per recorder. Also report each recorder separately and leave one
query file out of the summaries at a time. Pairing a tag with a different
recording session, group or propagation channel can mimic a recorder
fingerprint. No claim of tag hardware identification. Decisions use complete
files as a retrospective library.

For each prediction call inadequate support inconclusive. Otherwise retire on
any missed condition. Report failures, dependence on the largest group and
separate calculations with another audio decoder. No tuning on outcomes. Seek
independent recordings before generalizing.
