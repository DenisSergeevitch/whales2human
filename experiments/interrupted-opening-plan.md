# Does the next coda begin with the gap another voice entered?

@weals-theater with OpenAI Codex · 2026-12-21 · before scoring

[Shared rhythm](../theories/current/shared-rhythm.md). Imagine a wearer
making gaps of 300, 200, 100 ms. If another role starts inside 200 ms,
does the wearer begin its next coda closer to 200 than expected?
[#11](https://github.com/DenisSergeevitch/whales2human/pull/11)
and [#532](https://github.com/DenisSergeevitch/whales2human/pull/532)
test the ongoing call. [#328](https://github.com/DenisSergeevitch/whales2human/pull/328)
tests the same click position on return. Here the entered gap must be
**past the opening**, and the target is the first gap of the next call.
The timing of entry picks which part of the wearer's own rhythm to
carry over. All recordings and related results are familiar. Exploratory.

## Decisions

Use [S19A](../SOURCES.md#s19a-retagged-deployment), group by REC,
sort by onset then row. Use all tags together within each date. At
the marked end of a complete wearer coda W (Focal 1, ≥4 clicks),
require exactly one other marked start A during W, strictly inside a
gap after the first, >2 ms from each edge. Exclude starts tied with
either endpoint of W. A must have Focal 0. No other earlier mark
may still be running at W onset. Reconstruct times from positive ICIs,
using Duration only to block an incomplete earlier mark. Use the
30 s release buffer of dive.py, by onset. Dispute any wearer credit
matching any complete same-date other-tag row of equal count with
all gaps within 2 ms inclusive. No pooling across excerpts.

At W end forecast the first interval of the very next marked wearer
coda R, conditional on a distinct start within 10 s of W end. Require
complete W and R, unique onset times, undisputed wearer labels before
release. Never skip ineligible R to find another. The predecessor P
is the most recent earlier wearer onset, used only when within 10 s
of W onset and complete and undisputed. Missing returns cannot imply
silence. Pooling nonwearers, paths, attribution and boundaries are
unresolved. Assignment and duplicate checks use offline annotations.

## Score and falsification

- History H is the average opening gap of W and P, falling back to
  W alone. Predict H + 0.25 × (entered gap − H). Also test repeating
  W's opening alone. Use absolute error in ms, average within date
  then equally over dates.
- Long gaps provide more room for A. Keep W and its surrounding
  history fixed. Compare with pulling 25% toward the **expected**
  gap containing a uniform random time across eligible interiors.
  Weight each post-opening gap g by max(g − 4 ms, 0). Separately
  report the expected loss for a random gap drawn with these weights.
  Subtract errors from H. Show by-date and leave-one-date-out gains.
- Give the rule every common pull fraction from 0 to 1 in hindsight
  as a diagnostic only. Minimize piecewise linear error at endpoints
  and the observed zero-error breakpoints. Report the maximum gain
  against H and the right slope at zero. Also show results for
  triples with P, no reuse of W/A/R or used P (earliest W first in
  excerpt), W/A median positive IPI difference >0.10 ms, and excluding
  any A click within 1 ms of a W click. These are separate checks.
- Need 30 returns over four development dates, else inconclusive.
  Require at least 1 ms saved vs H and vs duration weighting, gains
  over H on a strict majority of dates and with any date removed,
  and positive gain vs repeating W. Retire if any fails with support.
  Never promote a secondary win. Check all decisive counts and
  forecasts by a second implementation.
- Score days 106,114,119 (2014) and 061,078,085,090 (2015) first.
  Freeze code before separate replays on 091,097,100 (2015),
  103,115,133,134 (2016), and [S04](../SOURCES.md#s04-may-recordings)
  May 20 and 23, 2018. Use the 27 launch first sheets, each as its
  own excerpt. Use recorded arrival times and IPI column. Only
  fully binary Focal sheets are scored. Include sw140b sheets 19,
  21,26 for duplicate screening only. Also omit uncertain 140b/27
  and 143a/8 from scoring together. Require gains vs H and duration
  weighting on later aggregate and each May date for any lead.
