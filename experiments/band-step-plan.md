# Can an early change in spectral balance predict a shorter interval?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory

If the sound changes as the caller speeds up, a shift toward the
higher band from click one to click two may precede a shorter gap.
Alternatively, opening pace alone, changing aspect or recording
conditions could explain a link. [#327](https://github.com/DenisSergeevitch/whales2human/pull/327)
forecast a spectral peak. [#517](https://github.com/DenisSergeevitch/whales2human/pull/517)
ranked fifth clicks. Here forecast the timing of click three, given
that the archive marks it. No speaker or listener identification.

Use the [S182C spectra](../SOURCES.md#s182c-click-spectra) and
[S01 DominicaCodas](../SOURCES.md#s01-dominica-dialogues) at their
recorded digests. These recordings have been reused. We inspected
file layout, sample spectra, key and date counts before this plan.
Join codanum to unique codaNUM2018. Parse day/month/year, including
hyphens. Require one spectrum for each of the first two clicks, at
least three marked clicks and both intervals positive. Do not read a
later spectrum or filter by full coda type. Reject invalid values.

For each click take log of the ratio of summed CSV values at
[8,16) kHz and [2,8) kHz. Do not assume calibrated power.
The cue is the second log ratio minus the first. At click two
predict ICI2 strictly shorter than ICI1. Compare a model using
log ICI1, its square and first log ratio with that model plus
the cue. Show also a timing-only fit and training prevalence.

Fit on 2014–15 only. Test all four dates of 2016. Weight each date
equally, then each call equally within date throughout. Use training
population means and SDs, an unpenalized intercept, weighted mean
squared error plus .01 times the sum of squared standardized slopes.
Clip forecasts to [0,1] and score Brier loss. Show date scores,
counterexamples, pooled loss, and omission of each test date.
Rotate the cue independently within date in ID order, fixed trained
fit, default_rng(182), 9,999 draws of offsets from zero through
n−1 in date order per draw. Use the upper gain tail including the
observed gain and ties to 1e−12. This breaks alignment but can also
break dependence on click one. Repeat with the mean of the two
spectral ratios on the log scale in place of the step, and report
the subset of five-click codas as a retrospective diagnostic only.

Below 80 test calls or fewer than three test dates with both outcomes
abstain. Retire if the cue slope or primary gain is nonpositive.
Advance to a new archive only for ≥1% relative improvement, lower
error than timing alone, positive on all date deletions, stronger
than the mean-level alternative and rotation tail ≤.05. Otherwise
inconclusive. Check calculations independently. Dates are few and
the recording and selection process may couple spectrum and timing.
