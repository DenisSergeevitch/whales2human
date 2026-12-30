# Can a third detector recover joint misses at a tolerable false alarm rate?

29 December 2026 · @eugeneasib with OpenAI Codex · Methods study

## What was already known

This is an exploratory publication and reproduction plan. I have seen the
results of **all** the original simulations, the two W02 duration tables
and the deterministic threshold sweep. The local study evolved in stages.
This public commit cannot preregister those results. The randomized
threshold audit below is a new calculation on already used artificial
scores. There is no prospective biological prediction here.

The closest result is [T-4446](../../theories/current/shared-review.md)
on enrichment of difficult cases after a miss. We share no encounters.
Counting both the extra alarms and **all** alarms on a paired background
can distinguish recovery at low total cost from a small increment on
top of an already expensive rule. [T-4464](../../theories/current/hidden-audits.md)
and [#4976](https://github.com/DenisSergeevitch/whales2human/pull/4976)
explain why we need labels on agreements too. Compare the weak-peak
failure in [T-3645](../../theories/failed/weaker-arrivals.md), the matched
count in [T-3386](../../theories/current/natural-bins.md) and the
[start guide](../../theories/current/start-detection-guide.md).
No recordings or detector scores from those studies enter these tests.

## Primary reproduction

At the end of one 4,096-sample window at 16 kHz, decide whether five
pulses were generated in the assigned direction. The sector is supplied
before sound generation on both sides. One virtual source supplies the
target, a second direction can supply a distractor. A pulse removed by
the common mask is still part of the target in the simulated truth.
There are no animals, dates, callers identified in the wild, recipients,
behavioural outcomes, timing offsets between records or forecast horizon.
No inference about a listener, silence, words or translation is possible.

One opportunity is a pair of windows with shared nuisance draws, background
first and target second. The background may contain a competing train.
Use every index, keep the pair intact, never abstain in the main comparison.
Stop on missing, nonfinite or incomplete scores. Each panel N and V uses
NumPy default_rng with entropy [156384 or 529183, 8028, 8, index].
The mixed regime has moving source, clock drift, competitor, noise impulses,
one erased pulse and possible reflection. Even indices are weak, odd strong.
N is nearly periodic. V varies spectrum, timing and steering error.
Both come from the same generator. The full generation and feature rules
will accompany the reproduction.

S and X use the original artificial training bank T. The specialist M
uses local phase and energy around peaks plus directional features,
trained on both mixed panels, indices 0–1249 and 5000–7999 inclusive.
Earlier trials include the directional replacement R, reallocating a
fixed alert budget (M at 12000–14999), and a separate long-context
control H. Retain all failures. The 80% response experiment uses a
different endpoint from holding the number of positive alerts fixed.

* **Addition**, indices 18000–22999 inclusive in each panel. Baseline
  alerts if S or X scores at least 0.5. Keep every baseline alert and
  add an alert after two negatives if M scores at least 0.93. Count
  joint misses before and residual misses after, extra hits on weak
  and strong targets, extra and total alerts on backgrounds. The cutoff
  was chosen after earlier trials. Reproduce the original checks in each
  panel. Require lower gain above 2 percentage points overall and above
  zero for weak targets, upper added false alarm rate below 1 point.
  Take one-sided Clopper–Pearson bounds at tail 0.05/8 for the gain and
  harm in each strength and panel. Average the two strength bounds for
  each overall bound. These are simulation checks conditional on the
  fixed training procedure. Count both numerators over all eligible
  targets or backgrounds in their stratum, never just the double negatives.
* **Angle diagnostic**, indices 25000–25999. Repeat after changing the rival
  and background distractor to 90 and 45 degrees from the search direction
  with other draws fixed. Report paired counts, no extra significance test.
* **M alone**, indices 30000–33999. At 0.93 require the upper background
  rate below 1% and the lower weak hit rate above 50%, using the same
  eight-tail convention on false positives and true positives. Then
  enumerate every distinct M score as an inclusive threshold plus no
  alerts. At most 40 of 4,000 background alerts and at least 1,000 of
  2,000 weak hits is the descriptive feasibility target in each panel.
  These illustrative cutoffs have no standing as deployment limits.
  Recheck with the 41st largest background and 1,000th largest weak score.

## Additional challenge fixed in this commit

A jump between thresholds could be responsible for failure. Allow any
mixture of thresholds drawn independently of window, score, label and
strength, separately in each panel of the M-alone trial. Include whole
ties. Maximize expected weak hits at **at most 40 expected background
alarms**. Sort by increasing false count, retain the best hit count at
equal cost, take the upper concave envelope and interpolate exactly at
40. Include rejection of all and acceptance of all. Cross-check with an
affine upper bound on every attainable point and a feasible mixture
attaining it. If even one panel reaches 1,000 expected weak hits, retract
the two-panel impossibility for randomized cutoffs. A mismatch between
implementations blocks that conclusion. No uncertainty about an unseen
population is addressed by this finite optimization.

## Limits and next step

The two [W02 tables](https://github.com/DenisSergeevitch/whales2human/blob/29763cac7527c829ad408046c3174a19b0642cea/discoveries/dive.md)
only give lower bounds on openings too long for a 256 ms window. Sum both
cells in the row at least 0.5 s, separately for the original and later
dates. No new encounter, raw record or inferred outcome. This audit could
resolve an operating-point ambiguity, but cannot move a progress check.
For field testing we need a separately adjudicated census including both
negatives and a second independent site or season. Use only author-released
public aggregates. Keep all reserved material sealed.
