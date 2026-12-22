# Implementation choices before listener scores

Complements the [original plan](long-return-plan.md). The development and
alternate views follow F05. The 10 Hz S01 check uses 091b, 097a, 100b,
115b and 133a by file availability and non-focal prefix counts. The
133b and 134a files are labelled prh13. No 10 Hz choice for day 134.
I checked file names, annotation counts and field formats and replayed
the original 45 caller decisions (42 vs 43). No listener outcomes yet.

* Use seconds in 100 ns ticks (nearest, including for S19A) and round
  the pre-call speed samples to nearest as in W02. Count time since
  the last sample ending a five-second shallow run. Require finite
  pressure and pitch where used. Keep the W02 release flags, otherwise
  use the file end. As a conservative check also show the subset with
  a later observation >10 m after the full forecast window. This check
  can itself favor long trips. It cannot certify attachment.
* Count a single exact S19A prefix match with Focal = 0 as agreement.
  For a descriptive voice check, take the median of IPI1–5 in ms
  (positive, excluding 65535, at least three values) and compare with
  the median of these medians on that tag's S19A focal openings of
  ≥5 clicks (at least five reference calls). Report differences >0.10 ms
  separately, following the scale in [#71](https://github.com/DenisSergeevitch/whales2human/pull/71)
  and [#76](https://github.com/DenisSergeevitch/whales2human/pull/76).
  These retrospective labels and pulse estimates may share evidence.
  Neither certifies a source. Subset checks keep the original predictions.
* For rotations take all combinations across mixed blocks up to 100,000,
  otherwise 9,999 random combinations with seed 211 plus the observed.
  Count ties against the cue. Diagnose how much of the sample can
  change. Sign flips and deletion operate on dates. Unscored dates have
  no weight. For historical neighbors break ties by tag then row.
  The isolated and alternate selection checks redo training, while
  both later samples use only the original development library.
* Report accuracy and Brier differences separately. For the two binary
  predictions, even a perfect switch between them can only repair rows
  where movement was wrong and sound right. Count those rows and their
  date-weighted contribution as an upper bound, never as a fitted result.
