# Do doubled pulse estimates behave like a correctable measurement error?

@weals-theater with OpenAI Codex · 2026-12-21

In S120 compare two-to-one ratios to nearby ratios and shifted rows. Test the vote of a third estimator, a phase reconstruction and local persistence of doubling. Unlike #632 and #773, the target is a particular ambiguity inside a click.

[S120](../SOURCES.md#s120-dominica-pulse-intervals), pinned workbook.
Exploratory. Previous work, including #772 and #773, exposed sample sizes,
selection problems and other summaries. I have not scored these contrasts.
Use only systematic files. Trim name whitespace and reject every name
occurring in more than one sheet/year/protocol/date group across the
whole workbook. Within file keep unique finite arrival times in order,
dropping *all* ties before requiring a phase interpulse interval (P)
of 1.5–4.5 ms and finite positive cepstral (C) and autocorrelation (A)
estimates. Partition from the start. Discard each incomplete tail.
Consecutive marks mean consecutive retained rows. No gap implies silence.

Average eligible comparisons within file, then files within day, then
dates equally. Assess each prediction separately in 2015–16 and 2022–23.
Require ≥100 eligible comparisons on ≥5 dates per period, otherwise
inconclusive. Require every stated margin in both periods, and positive
leads over all stated rivals on omission of any one day. Show date
uncertainty, counterexamples and a separate implementation check. No
independent recordings, raw waveform, named callers, listener, hearing,
response or identity claim. All thresholds fixed now.

Use disjoint sets of 32 marks. A double means larger/smaller in
[1.95, 2.05]. Boundaries inclusive. H1–H3 units are marks. H4 units
are double marks with a next position in their 32.

- **H1.** P and A should form more doubles than expected from the
  marginals. Require an excess of 0.5 percentage points over each of
  [1.75, 1.85], [2.15, 2.25] and mean double rate after all nonzero
  cyclic shifts of A within the set. A broad tail could imitate doubling.
- **H2.** On P/A doubles, C should be nearer P than A by absolute
  difference for at least 65% of marks (half for a tie), beating
  C shifted by one within set by ≥5 points. A central tendency alone
  could favor whichever branch is usually near the middle.
- **H3.** On C/A doubles, reconstruct P without looking at its value.
  Bring A one octave toward C (halve A if larger, else double A).
  Require mean absolute error ≥5% lower than both untouched A and C.
  The vote could be favorable yet the unadjusted C alone suffice.
- **H4.** If geometry persists, a P/A double should herald another
  on the next retained mark. Require ≥3 percentage points excess
  over random ordering conditional on the same set's double count k,
  namely (k−1)/31 at each eligible starting double. Sporadic errors
  could instead have no such persistence.

No reliance on one estimator as physical ground truth. The tests ask
whether the columns support a particular relationship, conditional on
retaining in-range P, not whether measurements recovered a specific echo.
