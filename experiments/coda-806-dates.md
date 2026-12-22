# Date sensitivity for T-806

Retrospective review check, 22 December 2026. The maintainer supplied the
main estimates, the dominant date and example intervals before this rerun.
Retain every [planned](individual-history-plan.md) forecast, threshold, row
and weight. Use primary exclusions. No time order is available within REC.
H1 and H2 use Brier losses, H3 uses absolute error in seconds, H4 uses
products of deviations in the observed five-click rates.

Calculate per-date vectors after averaging within codes, or within
recordings for H4, then within units and within dates exactly as before.
Give dates equal weight. For each H draw the original number of dates with
replacement 100,000 times using Python random.Random(80600 + H).choices
over chronologically sorted date vectors. Resample the same dates for
all methods within a test. Take the 2.5% and 97.5% percentiles with
linear interpolation at (N−1)p. Report the means of each series and the
paired gains. Positive favors own history for H1–H3 or same-recording
products over zero or delayed products for H4. For H3 divide the difference
by the rival mean absolute error inside each draw. Include the
equal-weight peer control for H1–H3. Retain forecasts and histories
when deleting or resampling target dates.

Show every H4 date, both products, positive date counts and the
contribution of 7 February 2005. Compare the same averages with that
date omitted as a target. These descriptive, unadjusted intervals
measure sensitivity to this archive's observed date mix. Repeated
individuals, common unit conditions, label construction and shared
historical libraries can induce dependence across dates. They limit
interpretation as population confidence intervals. No new pass rule.
