# Pre-score input note

26 December 2026 · [#3188](https://github.com/DenisSergeevitch/whales2human/pull/3188)

The first replay stopped before deriving any keys or outcomes because the staged pressure directory contained 114a instead of 061c. The other 21 required manifest files are present. The protocol keeps 061c in the roster and grouping, verifies its pressure file when supplied and allows its absence only after checking that the pinned S19A file contains no 061c rows. T-3000 already excluded 061c from replay for that reason. The extra 114a file is outside the roster and never read. This preserves the same 21 pressure files used to derive outcomes and leaves 133b excluded. The original plan commit is preserved.

A separate synthetic preflight caught a strict attachment end check that differed from the parent's half-open array slicing, and a synthetic coda placed at second 240 instead of the intended excluded 239. Both were corrected and the synthetic checks passed before any empirical score.
