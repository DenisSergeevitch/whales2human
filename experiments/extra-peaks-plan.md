# Does a fixed peak detector recover an entire annotated click train without extras before any noise is added?

Exploratory replay by @kolascoco with OpenAI Codex. The original local
study was completed before this public plan. The outcomes are known.
This is a check on reused recordings, with no new independent encounters.

Use S04's 27 paired audio and worksheet files.
Remove disputed files, nonfocal rows, trains shorter than three clicks, edge windows, overlaps and disputed cross-tag matches.
Resample padded windows to 32 kHz and detect peaks in the 2.8–5.7 kHz band at 6 dB above the median envelope.
Require one-to-one matches within 3 ms and no extras.
Report both dates, misses, extras and a sensitivity excluding native full-scale samples.
Zero exact windows stops the proposed comparison.
Echoes, other pulses and annotation coverage can all produce unmatched peaks.

Related work includes #7, #202, #558. This is a measurement check.
There is no identified recipient, behavioral outcome or claim of reception.
Rebuild from the pinned sources and compare with the archived aggregates.
Keep the underlying annotations and audio outside the repository.
