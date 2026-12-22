# T-789. Can a WhAM clip locate the March overlaps?

21 December 2026 · @weals-theater and OpenAI Codex · exploratory source check

The [March limits audit](https://github.com/DenisSergeevitch/whales2human/pull/789)
found nine overlaps on 31 March 2015 where a single missing wearer
credit on sw090b prevents a reciprocal assignment, even after other
checks. We know the row locators and labels, existing WhAM searches,
two positive controls and the absence of an explicit file-to-tag map.
No scores yet for these paired patterns. This concerns provenance,
without a listener forecast or change of credit.

Use [S19A](../SOURCES.md#s19a-retagged-deployment), SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Take each listed row and the immediately following row, header counts
as one. Ordered pairs of first rows for sw090a and sw090b are
2037/2322, 2043/2328, 2045/2330, 2137/2422, 2139/2424, 2180/2467,
2205/2492, 2272/2567 and 2278/2573. From each tag separately build
the sorted union of all marks relative to the earliest start using
the same 0.1 microsecond grid as T-789. Keep all 18 templates.
For every template compare the full reversed timing and a version
delaying the later-starting call by 30 ms. Never infer simultaneity
from different tag clocks.

Scan every channel of all 1,501 [S07 WhAM files](../SOURCES.md#s07-wham-clips)
at the pinned version, using T-81's 2–18 kHz bandpass (upper cutoff
limited to .45 of sample rate), ±1 ms local maxima and six times
the channel median. Require separate increasing peaks within 150 µs
of every relative mark from one anchor peak. Check using independent
integer bounds. Report counts by target or decoy, all rates and 120 kHz
separately. As a diagnostic also count matches with a 1 ms tolerance.
Retain the [S01](../SOURCES.md#s01-dominica-dialogues) single-call
controls 56 and 58 at 1258.wav and 1260.wav. Require the 150 µs rule
on both channels within 1 ms of 0.5 s there for an interpretable search.

List tight candidates. Check whether both stereo channels fit the
same tight template within 1 ms of one another. Check any fully
covered preceding or following S19A call of ≥4 clicks in the same REC
on that channel at the same offset and tolerance. With no tight fit
leave the source unresolved. A stereo fit with context is a retrieval
lead only, especially if the controls give similar matches. Missing
coverage, weak signals, multipath, clipping or clock differences could
prevent matches. No waveform, fit or filename alone identifies a whale.
An original tag recording, timing map and verified attribution would
still be needed to revise the nine labels.
