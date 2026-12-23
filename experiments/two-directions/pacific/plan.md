# Does an angular preference learned in the Atlantic travel to Hawaii?

23 Dec 2026, 03:06 UTC. After ADEON scores, before S08K windows.
Exploratory. HICEAS 2017, NOAA, S08K #1171 release (see sources.md).
#1171 tested alignment, 10 s following and convergence, beat_never_met
assessed shifted and mixed nulls. We ask the more restrictive #1857
development follow-up question (../ade/plan.md). Does giving the
angularly nearer source extra weight beyond both sources together
improve a third's forecast in a different ocean and sensor geometry?
Projected hydrophone delay is ambiguous. This cannot identify
individuals, hearing, proximity or social signalling. Neither site's
data are reserved tests for earlier work. Do not open ADEON holdouts.

## Construction

Use the four #1171 releases and 12 mixed tables, hashes in the repo.
Use beat_pace.follow as provided, order tracks by first detection index.
As in ADEON remove clicks following another within 30 ms (original
predecessor). Same time grid, same windows, same gaps and fractions.
Use grid 60,80,... while t+22 <= last detection. Replace direction by
median projected delay in ms, spread by MAD <=.10 ms, drift <=.50 ms.
In both history windows require distance >=.50 ms (#1171). A nearest
to B, then C farthest from B among separated including from A. C must
be farther than A from B by >=.25 ms in recent window. Ties first
index. Apply ../ade/windows.same past-only echo flag to all three pairs
after selection and exclude flagged. No cherry picking another source.
Use forecast time just after the history, target starts 2s later.
No conditioning on whether the other tracks continue. Use unknown
outcome whenever B fails future quality, measure attrition.

Mixtures as in beat_pace_posthoc.known (1 ms, .1 ms), assign each
track with >=.70 exclusive share of one and <=.10 other half,
using only the 40s past. For a strict negative control require both
A and C assigned opposite to B, and B retains origin on its future
window. Report loosening .10 to .30 and counts before the future
test. Comparisons same day and same whales separated by >=13 min
are not independent. No exchange of messages across superposed times.
The control is imperfect (tracking errors, shared dive). Show all
mixtures too. Weight dates equally, variants pooled within day.

## Forecast and reading

Use identical portable features in Atlantic primary triples and
Hawaii. With timing variables only, features in order are B recent
log gap, variability, fraction, count and their four changes, then
A and C recent log gaps and retained fractions, mean X of A,C.
Use previously defined ridge 10, equal event weights, signed
correction .05 proportional penalty on A change minus C change.
Compare keep pace, own (8), portable scene (13), updated scene J,
and updates K(A only), L(C only). Learn once in Atlantic, evaluate
in Hawaii. Separately leave out one encounter for internal scores
at each site. Report MAE primary by encounter then mean, RMS,
and signed correction. Check July 31 development day separately
and other three days alone. In Hawaii compare all 2^days signs for
interchanging changes, model fixed for transfer. Refit omitting
largest Atlantic event, then repeat with ../ade/online.py past-screened
non-risky Atlantic histories. Strictly descriptive if fewer than 6
independent Hawaii days (already certain), or fewer than 10 disjoint
forecasts each, or one has >40% of rows. A lead worth further testing
requires positive slope, J beating all of hold, own, S, L, K beating
L, J beating S every day and in sensitivity fits, no comparable
gain in mixed control. Stress test approximate echoes by #1171's
ten of twelve interval matches within 1.5 ms, using past only.
Check disjoint forecasts by greedy earliest grid, B order, >=62s.
Print support before scoring. No model selection using Pacific outcomes.
