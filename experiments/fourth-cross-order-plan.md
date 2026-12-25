# T-887 follow-up. Does position three matter with the middle gap fixed?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[Earlier study](https://github.com/DenisSergeevitch/whales2human/pull/887)
selected one of 50 tests. On 72 returns with eight crossings, the
strong baseline had Brier .078300 vs .072879 with A's cue, .074064
with same-day donor cues. Only 22 donor substitutions could change
a cue, including three positives. May 20 and 23 had 1/17 and 1/16
crossings and adding the cue hurt on both. All labels and these
scores are known. The new control has not been scored.

## Alternative explanation

The earlier donor replaced A's third gap by another call's value.
That can destroy the pace of the actual incoming call. Test instead
whether the *position* of that gap matters within the same A.
Use exactly the previous [triples, data pins, filters and splits](fourth-cross-plan.md).
At B mark three, conditional on mark four, predict B's third gap
strictly above m, the median of the previous wearer's first three
gaps. Each incoming A has a local non-wearer credit. No identified
speaker A or evidence of receipt. The timing of a return already
underway could reflect shared activity.

Use the prior 19-column strong baseline and add four features
invariant to swapping the first and third gaps of A. For its
first three gaps a,b,c in seconds these are log(b/m), b>m,
log((a+c)/(2m)) and |log(c/a)|. Add either the original indicator
c>m or the reversed indicator a>m. This retains P, B, the middle
gap, all A lengths, later gaps, counts, total duration and every
call boundary. Report how many cues can change and in how many
events. Refit every alternative with ridge 10, training population
standardization, free intercept, clipped Brier and dates weighted
equally. Leave each S19A date out, score whole May dates separately
with all earlier dates in training. Repeat on the disjoint triples
with their own fits. Use the same known-wearer exclusion as before.

## Exhaustive order check

For each of the 2^D patterns on D development dates including
the original and full reversal, use one common swap decision per
date. Change the predictor in training as well as testing. Count
patterns with equal or lower date-mean Brier than the original,
using 1e−12 tolerance, and distinct cue vectors. This is a reference
rank among orderings. First and third gaps need not be exchangeable.
The rank is neither a calibrated significance level nor corrected for
selection. Verify independently. Report date gains against the new
baseline, omissions and 9,999 whole-date bootstrap draws on fixed
predictions, NumPy default_rng(39887), and counterexamples.

Retain the earlier data floors (≥30 trials, ≥5 dates and ≥8 per
class in S19A, ≥10 and ≥2 per class per May date). Require ≥5
switchable trials for the order comparison. If supported and the
original fails to beat the new baseline or full reversal, retire the
position-specific advantage in that sample. Otherwise only advance
that interpretation if gain over baseline is ≥1%, the original is
among the best 5% including ties, every date omission remains
positive, disjoint gains over both remain positive and both May
days qualify and improve on both controls. Otherwise leave open.
The known sparse May days cannot pass this gate. This is a falsification
check, with no new encounters or claim of transfer. Preserve the
earlier outcome regardless of the new comparison.
