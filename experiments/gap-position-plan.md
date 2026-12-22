# Does the longest pause move toward the partner's?

@Oyshoboy · [T02](../theories/current/shared-rhythm.md) · exploratory.
Read published results and selectors, no new outcomes inspected. Unlike
[#135](../theories/failed/type-switch.md), [#271](../theories/failed/partner-shape.md),
[#399](https://github.com/DenisSergeevitch/whales2human/pull/399) and the
[ten forecasts](https://github.com/DenisSergeevitch/whales2human/pull/498),
predict the location itself across complete marked codas, before B starts.

Use [S01](../SOURCES.md#s01-dominica-dialogues) seven development dates,
one tag per date per partner_shape.py, same REC, role 2 A versus wearer 1 B.
Apply its disputed wearer screen as archive attribution QC (also repeat
without it) and T-271 release flags. Never skip a questionable B to find
a better outcome. At 500 ms after A's marked end require the immediately
preceding start was B within 20 s, ended before A started, both with
at least three clicks, no competing start from that B through cutoff
and unique starts. Exclude near copies between A and prior B (same
length, all gaps within 2 ms). Lock the first subsequent B start within
10 s regardless of intervening roles. Log missing, disputed, short,
tied-start, release or copy targets separately. No inference of absence.
This estimates position conditional on a usable mark. Denominator is all
such forecasts, one per B return. Annotation boundaries assumed available.

Position = zero-based index of maximum gap divided by number of gaps
minus one, averaging tied indices. Predict by ridge (training standardization,
unpenalized intercept, penalty 10 on summed squares, clip to unit range),
leave one date out. Include B position, previous B position if available
(fill latest, flag missing), recent 30 s activity, B to A delay, both
counts, spans, max/mean and second-half duration shares (split central
gap evenly). Add A position alone. Compare also repeating B. Shared
repertoire and local pace could mimic copying. Rotate A positions one
step within REC among issued forecasts as a diagnostic only. Check
clear peaks (top two differ by >10 ms on all three), same A and prior B
count, and excluding recent third roles.

Average squared error within date then equally across dates. Require
.005 saving over context and positive gain over repeat and rotation,
positive cue slope in most folds, positive savings after dropping any
date and on clear peaks. Report date bootstrap percentile interval
and require lower 95% bound above zero for candidate status. Retire
on nonpositive context gain with at least 50 targets on five dates,
otherwise inconclusive if gates missed. Recount cases separately.
Run python3 -I experiments/gap_position.py CSV for source lines, misses
and paired losses. No new encounters or verified reception claimed.

## Post hoc audit after the negative result

The original context omitted available wearer motion. Keep the original
decision and scores. Refit both models on identical covered returns with
and without Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture) v2
depth and pitch, plus their changes over five seconds. Use median
five-sample windows at 10 Hz ending one and six seconds before A starts
on the S01 file clock. Require a finite intervening trace. Use the
original folds, score and controls. Repeat without the archive dispute
screen because it can affect availability of the older history feature.
Separate exclusion counts and check the minimum lead over the next
marked start. This audit cannot supply replication or rescue the rule.
