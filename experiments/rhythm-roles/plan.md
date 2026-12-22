# T02 · Length, joint timing and entry

2026-12-22 · @Nafarion with OpenAI Codex · Exploratory. Follow up
[#1275](https://github.com/DenisSergeevitch/whales2human/pull/1275).
That study already reported full-length identity scores. We saw
these recordings for other outcomes and inspected tag/type coverage.
No fresh replication. [#189](../../theories/failed/identity-reply.md)
tested one response latency, #446 audience size and #1260 common gaps.
Here ask whether extra timing marks help identify a caller and whether
the two frequent five-click forms have different exchange roles.

## First · Does adding clicks help on the very same calls?

Use the S01 historical catalogue and [#1201](../id_verification.py)
filter (2005–10, including its duplicate rule). For 6i, 7i, 8i and
9i separately, fix names present on two or more dates. Rebuild the
#1275 nearest mean log-gap profile by holding out every call on the
test date, averaging training calls within date then dates per ID.
Euclidean distance, split ties within 1e-10. Given the completed
type and roster, compare full calls to the first five clicks. Repeat
for every prefix from two clicks up, the last five, and all subsets of
four gap positions (same subset in training and testing). Positions
may matter more than length. This is retrospective masking.

Balance decisions within each name/day, then dates per name, names
per type and types equally. Require 100 calls on eight dates, a gain
of five points over the first five, positive vs last five and average
four-gap subset, and positive vs prefix in at least three types.
Rebuild after deleting each date or unit and restrict to within-unit
contests. Also compare mean rank of the true name. No inference from
unmatched accuracy across types.

## Second · Does 1+1+3 predict a coordinated return?

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) one view per
S01 development day (106a 114b 119b 061b 078a 085a 090a) and 103a
separately. Exclude the three incomplete REC as in #1260 and collapse
zero intervals. Local labels within an excerpt only. Use guy_coda_type
among clear five-click forms and check decision_tree_coda_type.
No spent dates. No independent identity, silence or hearing claims.

At a fixed two seconds after A starts, require five visible clicks
ending strictly before issue, no sixth visible, no new A, and choose
B as the most recent other starter in the last eight seconds. Require
unambiguous latest and previous starts for each role within 16 s of
issue. Mask later marks. Score only completed five-click cues with
both first subsequent starts observed within eight seconds after issue.
Censor ambiguous endpoints and ongoing series. Test whether those
two returns are within 500 ms of each other. Compare A = 1+1+3
with other named five-click cues. This tests coordination of marked
starts. Other actions are beyond this endpoint.

Use held-date ridge least squares (training scaling, penalty 10,
unpenalized constant, clip to probabilities). Context uses both
prior start periods, B recency, absolute latest start separation,
A span, A and other activity in eight seconds and whether B has
already entered since A. Add the A type flag. Require higher observed
alignment for 1+1+3 by five points on dates with both classes,
a Brier reduction of .005 vs context, and a win vs cycling the flag
one case within excerpt and A role at test time. Shared pace and
activity can mimic a cue. Require 100 forecasts, four mixed dates
and at least 20 of each class. Report exclusions by class.

## Third · Does 5R1 mark entry?

In the same excerpts, compare completed named five-click series
with a distinct other start in the preceding eight seconds. At A
onset call a first appearance in that REC or a return after no A
start in the previous eight seconds an entry. Other eligible starts
are continuations. Exclude tied starts. Test whether 5R1 occurs more
often at entries than at continuations, averaging within dates then
across dates. Also require the effect against continuations of the
same role in the same REC, averaging paired differences over entries
then dates. Report first appearances and returns separately. Require
at least 30 entries on four mixed dates, 15 with matched controls
and an excess of five points vs both. No inference of introductions
from catalogue boundaries.

For both timing tests use the supplied labels retrospectively, then
change annotation column, shift non-1 times ±2 ms with reselection,
drop both FORK days, delete any date and check later dates separately.
Also diagnose transfer to [S04](../../SOURCES.md#s04-may-recordings)
May sheets after #272 exclusions by nearest five-click type centroid
(mean log gaps by type on eligible historical S01, including types
with sparse IDs). Check the same proxy on S19A before interpreting it.
Use S01 development dates' S19A training for later predictions.
Positive gains must survive supported sensitivities. Insufficient
primary coverage is inconclusive, missed gates retire the fixed rule.
Sparse checks leave generalization open. No biological discovery claim.

Use [pinned sources](../onset-sources.tsv) and [hashes](../inputs.sha256).
Run `python3 -I experiments/rhythm-roles/run.py "$D" --details` for
locators, scores and misses. Independently reconstruct key counts.

## Additional diagnostics after the primary tests

Full calls got 51.27% vs 46.65% on the opening and 57.53% on
the last five. Joint return Brier worsened from .239769 to .243012.
5R1 gained 6.71 points at entries but only 3.04 with local controls.
No change to the rules or verdict. Check three alternatives on the
already studied recordings.

* A single type or caller may drive the closing advantage. Omit each
  type and each candidate ID, rebuilding profiles and reporting gains.
* Coordinated movement could differ from coordinated vocal returns.
  Reuse the existing [joint settling](../../theories/current/joint-quiet.md)
  selection and pitch flags for three development dates only. Exclude
  April 1 before joining pitch. Require five clicks and agreement of
  the two supplied guy_coda_type labels, compare 1+1+3 to other named
  five-click marks within day. Both pitch traces must vary at least
  20% less at 2–4 s than in the two seconds before onset (strict
  inequality as in the original). Show ±12 s controls, −4 s precheck
  and sample shifts. Require at least three mixed dates with both
  classes represented at least five times each for interpretation.
  Otherwise report the precise support gap.
* Test whether conditioning on five clicks drives entry prevalence.
  Repeat the eight-second comparison on all starts regardless of
  type, using exact five-click 5R1 as the outcome. Also restrict
  first appearances to preceding eight seconds with two or more
  other starts. Do not count unannotated animals as absent.

All three diagnostics are exploratory. No replication claim.
