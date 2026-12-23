# Does an intervening third gap predict a returning wearer's fourth click?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory T02

[Screen of 50](https://github.com/weals-theater/whales2human/tree/7eb9bd11d206e5e6dc20c8011134de4b971425af/experiments/cue-tests)
selected fourth-cross on 72 retained triples over 11 S19A dates.
Only eight targets positive. Brier loss fell from 0.0742798 to
0.0611402, beating a date rotation (0.1068261) and training frequency
(0.1209143) but winning just five dates. These data are spent.
[T-850](https://github.com/DenisSergeevitch/whales2human/pull/850)
tested B's first two gaps before its return and exposed a shared
reference problem. [T-776](https://github.com/DenisSergeevitch/whales2human/pull/776)
tested timing conditional on a predicted sex match. Here the reference
is the previous wearer's own median. We know earlier May analyses.
The stronger comparisons and May scores below have not been inspected.

## Before the fourth mark

Three consecutive starts P, A, B on one recorder, same recording.
P and B carry the wearer role, A a non-wearer role. P ends strictly
before A starts, A ends ≥50 ms before B, both start gaps ≤30 s.
Require four or more marks per call, all gaps positive and the first
three ≥10 ms. Exclude duplicate starts within recording. Check
adjacency before excluding any rows. At B's third click, conditional
on a fourth, predict whether its third gap strictly exceeds the median
m of P's first three gaps. The cue is the same indicator for A.
Neither A's identity, B hearing it, uninterrupted coverage nor an
effect on an unidentified animal's future behavior is established.

- Follow the [S19A screen](https://github.com/weals-theater/whales2human/blob/7eb9bd11d206e5e6dc20c8011134de4b971425af/experiments/cue-tests/handoff.py).
  SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Select by count of known wearer calls (Whale 1, Focal 1, positive
  IDN other than 9999, 3–41 marks with positive gaps, REC containing
  underscore), lexical tag ties. Require these same known IDs at P
  and B and Whale 2, Focal 0, IDN 0 at A. Veto equal-length focal
  copies across same-day tags with every gap difference <2 ms.
- For May 20 and 23, 2018, use the 27 [S04 sheets](inputs.sha256)
  at 60 kHz. Within excerpt require Focal 1/0/1. Veto cross-tag
  copies by the same gap comparison regardless of role and exclude
  sw140b_Coda_27 and sw143a_Coda_8 as in T-850. Same-tag reuse of
  audio across excerpts cannot be excluded. Never pool tag clocks.

## Challenge the shared reference

Repeat the S19A baseline with logs of P's first three gaps, B's
first two, P and A total durations and counts, P to A start
difference and time from A end to B start, all times in seconds.
The primary baseline also uses log m, log ratio of largest to
smallest of those three P gaps, number of P's first two gaps
strictly shorter than P's third, indicator that P's third exceeds
m, and for each observed B gap the indicator above m and absolute
log distance from m. Compare with and without A's cue. It could
merely identify an unusually low m or B's existing rhythm.

Fit ridge with training-row population standardization (SD <1e−12
becomes 1), free intercept and slope penalty 10. Clip predictions
to [0,1]. Hold out whole S19A dates with ≥2 cases, excluding
singleton dates throughout. Fit once on all retained S19A to test
each May day separately. Compare Brier loss also with training
frequency and a substitute cue. For every test triple substitute
each other retained A from that date, recomputing the indicator
against the original P median. Average losses across substitutes
per trial. Hold all other inputs fixed. Report how often this
can switch the cue. This is a retrospective specificity check.
Average cases within dates and S19A dates equally. Report 9,999
bootstrap draws of fixed date gains (NumPy default_rng(3883)),
each date omitted in turn, counterexamples and an independent
recalculation. No selection correction.

Repeat with no reused row, greedily taking the earliest by B start
in S19A, by excerpt name then B start in May. Redo singleton
exclusion, fitting and comparisons. Report this sensitivity even
when too sparse to decide transfer.

Require ≥30 development cases on ≥5 dates with ≥8 of each class,
and ≥10 per May date with ≥2 of each class. In each sample require
at least five cases with a possible cue switch to interpret the
substitute control. Retire if in any supported sample the full
model fails to beat the stronger baseline, training frequency or
a supported donor comparison, or mean added slope is nonpositive.
Keep as candidate only with all three samples and controls supported,
≥1% improvement over the stronger baseline in each, positive gains
against it on every S19A date omission and on disjoint data in all
three samples with the same support floors. Otherwise leave open.
No change of threshold after scoring. Any surviving signal needs
new encounters with validated source assignments and arrival times.
