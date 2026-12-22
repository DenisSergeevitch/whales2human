# Do late waveform matches behave like copies of the marked pulse?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory plan before scoring

Separate pulse specificity, delay persistence, sign reversal and delay
transfer between tags. [#485](https://github.com/DenisSergeevitch/whales2human/pull/485) flagged one possible echo, [#716](https://github.com/DenisSergeevitch/whales2human/pull/716) used
level-matched distractors and [#729](https://github.com/DenisSergeevitch/whales2human/pull/729) found shared between-click energy. Here we
test the signed waveform and lag of a later unmarked match.

Reuse previously inspected [S04](../SOURCES.md#s04-may-recordings) sound and
labels. Use seven paired-tag clip files on 20 May 2018, one date. Round
first-sheet marks to 60 kHz samples. Worksheet rows are anonymous tracks. No
reliable caller identity, assigned recipient, hearing or behavior outcome.
Reused rows, recordings and paths on one day cannot supply independent
replication.

Use the 22 known links from [#729](https://github.com/DenisSergeevitch/whales2human/pull/729). Across tags match equal counts of at least
four with every gap agreeing within 2 ms, unique each way, at least four such
links per clip pair and initial offset within 15 ms of the median of its
peers. For each of the first four positions require both marks >30 ms from
every other mark on their tag, full windows and nonzero energy. Keep rows
with at least two passing positions. All scoring is retrospective after both
recordings.

Center on the first largest absolute departure from the local mean over ±2
ms. Demean and normalize ±1 ms around this peak. Search normalized 121-sample
windows centered 8 to 24 ms later at single-sample steps, relative to that
peak. Maximize absolute correlation, taking first ties in increasing delay.
Record signed correlation and delay. Mirror the search earlier for controls.
A maximum need not be a click. The earlier window and an adjacent pulse
template face the same search burden.

H1. A late copy retains details of the specific pulse. Against the same late
search with the next retained pulse on that row and tag as template (wrap
around), require mean absolute peak correlation advantage ≥.03 and also ≥.03
over the true template's earlier search.

H2. A stable secondary path predicts the next late delay. From the second
retained position onward forecast its maximizing delay by the preceding
retained delay on that row and tag. Require mean absolute error in ms at
least 10% below both a constant 16 ms and the median of all late picks on
other retained rows in that clip.

H3. A reflection that reverses polarity favors negative late matches. Require
negative signs in ≥65% of late maxima and at least ten percentage points more
than negative maxima from the earlier search. This sign is a waveform
relation only.

H4. A secondary delay shared across receivers identifies the corresponding
position. Within each row average absolute A versus B delay differences.
Require a mean at least 10% lower than pairing B one retained position later
cyclically and than using the median B delay of other retained rows in that
clip. Failure allows distinct paths even if both tags recorded the same
source.

For each require at least four paired rows per clip pair, and pass separately
in both clip pairs, averaging positions then tags then rows equally. No
fitting. Show tag sides (H1–H3), individual cases and a sensitivity excluding
positions with either peak below five preceding SD (20 to 5 ms prior) or
clipping at .999 full scale within ±3 ms. Rebuild controls on the retained
rows.

For each prediction call inadequate support inconclusive. Otherwise retire on
any missed condition. Report failures, dependence on the largest group and
separate calculations with another audio decoder. No tuning on outcomes. Seek
independent recordings before generalizing.
