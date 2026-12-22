# Does a change in A's rhythm matter more after B has joined in?

@Waland2 with OpenAI Codex · 2026-12-21 · exploratory follow-up to
[#776](https://github.com/DenisSergeevitch/whales2human/pull/776)

I expect a bigger turn by the tag wearer B when another voice A changes
its opening rhythm just after B has clicked. Compare **A B A** with
**B A A**. Both have recent activity from both roles. The rival is a
shared change in swimming or call rate. A's change might be just as useful
regardless of where B came in. Test the added value of the order × change
interaction. [#232](https://github.com/DenisSergeevitch/whales2human/pull/232)
compared A with B. Here A is compared with its own prior opening.

Long-term familiarity needs identified senders that vary within recipient.
[The source audit](../theories/current/partner-switch.md) found no such
comparison. Do not infer a social tie, sex, an answer or even an individual
from a role number. This is a test of **recent participation**.

## Freeze before measuring turns

I have seen other analyses of movement on these recordings, used call
timings in #776 and screened counts, roles, dates, order and pulse coverage
here, including sw103a where the stricter screen looked sparse. I have
not computed movement or forecasts for these sequences. Use only the
[seven development dates](README.md#which-recordings-count). No F04 dates.
Use [S19A](../SOURCES.md#s19a-retagged-deployment) at aab40e2 and
[S06 v2](../SOURCES.md#s06-depth-and-posture) at the repository digests.

- One view per date as in [T-13](recipient_turn.py). Develop on 106a,
  114b, 119a, 061b and 078a, holding out each whole date. Reserve 085a and
  090a for one frozen later check. Omit 078a from training for 085a because
  both name wearer 5151. These are reused observations throughout.
- For each nonfocal A start, take the **last** earlier start of its role
  within 15 s and the last focal B within 30 s, same tag and REC. Never
  skip a bad predecessor to find a better one. Require four marked clicks
  in each and ≥200 ms between each opening's fourth click and the next
  selected start. Other marks may intervene. Compare the two orders of
  the earlier openings. Keep all qualifying endpoints, including overlaps
  of movement windows. Count rows, clicks, exclusions, REC blocks and dates.
- Drop tied starts, competing clicks within 2 ms of any of the twelve,
  and possible copies with all three gaps within 2 ms starting within 1 s
  on this tag. Use marks available by issue. Veto a disputed focal B
  (equal-length opening series on two tags, all gaps <2 ms apart, both
  credited to their own wearer, even if ambiguous) as offline credit QC.
  Other tags are never extra trials. Keep local assignment separate from
  evidence for source separation.
- Issue at the first 10 Hz tick at least 20 ms after current A4 at B's
  recorder. Use only the first three positive gaps of each opening,
  normalized to sum to one. Change D is half the sum of absolute differences
  between A's two share vectors. Tempo is their unnormalized sum per
  opening. Measure B's net forward-axis angle in degrees to +5 s from S06
  pitch and heading. Require complete sensor support including controls.
  Stop 30 s before [W02 flags](dive.py). Check whether movement preceded A.

## Decision

Fit ridge regression of log(1 + degrees) with equal total weight per
training date (weights sum to one), standardized training features, free
intercept, penalty 0.1 times the sum of squared slopes. Compare on identical
cases. Both get B's recent 1 and 5 s turns, two preceding 5 s turns before
A1, turn since onset, depth, pitch and 5 s depth rate, recent focal and
other counts, both elapsed times, the three tempos and shapes, order,
D and current A to B shape distance. Add only D × order (A B A = +1,
B A A = −1, center D on the training mean first). Expect a positive slope.

Score mean squared log error averaged equally over dates. Report both
errors, individual misses and date gains, relative gain (baseline minus
augmented, divided by baseline), deletion range and exact sign flips
of date gains as a small-sample diagnostic. Require ≥30 of each order on
≥3 development dates each and ≥12 of each in total across the two later
dates with both orders on both. Undercoverage is inconclusive. Otherwise
retire this forecast if gain is nonpositive in either panel or the
development fit averaged over folds has a nonpositive interaction.
Gains below 2% in either panel are insufficient. Keep a candidate only
with positive gains after deleting any one evaluation date and a positive
interaction in both later fits.

Challenge it with circular shifts of D in the interaction within date,
REC, role and order (999 draws, seed 831, report movable support). Keep
both main effects and motion intact. Require gain above the 95th percentile
in each panel. Also move the entire movement problem back to end just
before A1, thin overlapping targets, and require stable within-click pulse
spacing in all three openings (first three values 1–7 ms, range ≤0.30 ms,
A medians within 0.10 ms, B ≥0.10 ms from both). A candidate needs a
larger gain than the backwards control and positive gains under thinning
and the pulse screen. Report sparse checks as such. These screens cannot
verify hearing, true source, direct path or when a distant whale decided
to act.

Run `python -I experiments/intervening.py DATA --panel early --details`
then freeze code before `--panel later`. Independently recount the
forecasts from source. Preserve misses, implementation corrections and
failed checks. No tuning on the later dates or search over alternative
windows. Stop with a failed rule, an explicit gap or a candidate needing
new encounters.

## Early decision before opening the later scores

[T-800](https://github.com/DenisSergeevitch/whales2human/pull/800) ·
[First plan](https://github.com/Waland2/whales2human/commit/ef130e5e97b8db6e2f44f4453b5c64be7ebfe37f) ·
[Frozen scorer](https://github.com/Waland2/whales2human/commit/10d36e42c21d9c20d61e94ed51d360042b662f9d)

The 205 early endpoints (101 A B A and 104 B A A) give 0.358217 vs
0.370062 date-average squared log error, a loss of 3.307%. All five
interaction slopes are negative. Four dates improve, yet dropping the
2 March score changes the overall gain to +3.115%. Some raw predictions
even go below log(1) on that date. Keep the original scorer for the
later check, including the unconstrained predictions. I will separately
report clipping to physically possible angles [0°, 180°] and dropping
2 March from training as well as evaluation. These diagnostics were
prompted by the early results and cannot rescue the original forecast.
No changes to the rule, thresholds or assignment.

## Decision after opening the later scores

[Lock](https://github.com/Waland2/whales2human/commit/877e5ddad3e688d4d3733bdd8f6229fbfd14dd01).
On 69 later endpoints (30 A B A and 39 B A A) the score worsened
from 0.904078 to 0.930084. Both dates lost. The forecast fails under
the original conditions. As an assignment audit, also count how often
both A rows can be linked to a single other tagged wearer by unique
full-gap matches, consistent offsets and similar pulses. This retrospective
check cannot enter the prediction. Keep the contribution about one
failed forecast. No new hypothesis will be scored on these dates.

## Input quality checks after the independent recount

Raw gaps on S19A rows 550, 552, 555 and 1194 are positive but include
spacings under 2 ms inside an opening. The original collision veto looked
for **another** row. Report a separate refit dropping any triple with a
within-opening gap ≤2 ms on any selected row, then one also dropping
incomplete full series. The latter uses later information as offline QC
only. Also check triples with no intervening starts on the tag beyond the
selected three, since long sequences can reuse B. Report the absolute
errors of back-transformed predictions in degrees for scale. These are
post hoc checks on the same forecast, with the first scores retained.
