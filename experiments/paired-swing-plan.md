# Does a coda heard on two tags precede an increase in the recipient's swing?

T-429 · @vezmenov with OpenAI Codex for design and scoring.
Follow-up to [@lazarevtill's movement test](https://github.com/DenisSergeevitch/whales2human/pull/429)
using the paired deployments in [@Takexito's T-244](../theories/failed/vowel-move.md)
and [the two-tag timing check](../theories/current/two-tag-order.md).

## Why this test

The net angle swept by a listener's body axis was unusually large
before as well as after other-role calls in #429. In my
[recount](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7898856670)
on those same calls the association weakened when the controls
were within a minute. Perhaps both animals were already moving.
Here require evidence on both tags for the same coda. Predict the
**change** in B's swing over eight seconds, comparing nearby moments
matched on both A's and B's motion. A and B have separate sensors.
A within-tag comparison cannot condition on that second trajectory.

Exploratory. All recording dates are reused. I know earlier movement
scores, counts, date offsets and the #429 controls. I have not
computed these pairs or changes. No fitted weights. Score the
April 2014 and March 2015 pairs first, record results, then the
April 2015 pair as a separate spent-date check. The May 2016 pair
has no credited wearer on 133b and can supply no primary case.

## Arrival and clocks

Take the five published clocks from T-244 as fixed alignment
metadata. These use the whole record, including later codas.
Recount their support with S19A. Only the matched local coda times
set sensor origins. Use 119a/b, 078a/c, 090a/b, 091a/b and
133a/b respectively. B is the wearer with Focal 0 on the incoming
mark (a nonwearer attribution). A is the partner credited Focal 1
and Whale 1 for the corresponding mark. Require B's Whale other
than 1. Both tags must have wearer credits somewhere that day.
Never interpret an uncredited call as a known source.

Require 3–41 clicks, all of the first n−1 gaps positive in both
records, same count and each gap within 2 ms. Both first and last
click differences must be within .5 s of the published offset.
Keep only unambiguous one-to-one matches among valid series of
all roles. Discard possible double wearer credits, meaning an A
with this gap match to any wearer on B even outside the offset.
Role, final click and matching are available by assumption from
retrospective tables. This tests a forecast conditional on marks.
No proof of hearing, direct path or an online detector.

Freeze each tag at its own last click plus 1 s. The offset tolerance
leaves room for the other mark to finish. On A use a further
one-second guard for sensor predictors (through its last click
only). On B freeze all predictors at issue. Use the sample at or
immediately before each boundary on the tag clock. Use depth,
pitch and heading from S06, with the early cutoffs of #429,
30 s before suspected releases. Require finite values from
16 s before each predictor endpoint through the B outcome
(A through its predictor endpoint only). In each direction
keep the earliest eligible cue and skip further issues less than
eight seconds from the last retained cue, whether matched to
a comparison or not. Do not look ahead for later calls to
exclude a case.

## Same pair, nearby comparison

Swing is the unsigned angle between the unit body axes from
heading and pitch at two endpoints, in degrees. At B issue
compare the next eight seconds to the preceding eight. The
outcome is the difference of those angles. A larger increase
is predicted after the paired coda. The prior eight-second
swing and depth change of **each** tag are predictors. For a
control move both origins by the same signed whole number of
seconds, 10–60 s in absolute value. Require the same sensor
coverage. Exclude controls with a marked series on either tag
overlapping the preceding three seconds ending at that tag's
own predictor endpoint, including endpoints. Use reported
Duration for that mask. No exclusion for calls in the outcome.
Unmarked time is of unknown acoustic coverage.

For each tag require current depth within max(5 m, 25% of
the magnitude at cue) and vertical speed in the same class
(up faster than .3 m/s, down faster than .3 m/s, or neither)
over the preceding eight seconds. Rank by summed absolute
differences across tags in log(1 + swing), plus absolute
differences in eight-second depth changes divided by 5 m.
Use the lowest distance, break ties by absolute time shift
then earlier time. Abstain if none. No outcome in this choice.
Allow reuse, report overlaps. The comparisons are retrospective
and can be later than the cue. This is a relative prediction
on matched windows, not an absolute probability of a turn.

## Failure and checks

Predict the cued increase wins with probability 2/3 versus
the exchangeable forecast 1/2. Count ties within 1e-8° as
half wins. Score log loss in nats, mean within date then
equal dates. Require ≥15 matches across ≥2 earlier dates,
≥5 later. Otherwise insufficient. If supported, retire the
2/3 rule for no gain on either panel. To stay a candidate,
also require positive gain dropping any one earlier date,
positive gain in each direction pooled over dates and a
larger win share after than for the analogous change ending
at issue on the same pairs. Otherwise inconclusive. The
before comparison includes the matched period and can itself
be affected by matching. Report the signs per date and the
exact date sign-flip tail on gains over chance in win share.
Single dates and overlapping windows preclude population claims.

Compare raw future swing, matching without A motion, restricting
to earlier controls, removing 119b's suspect compass pair,
requiring ≤.1 s clock discrepancy, ≥4 clicks, and matching only
within 30 s. Check non-overlap greedily within each direction
for both B windows [issue−8, issue+8] and count any earlier
cue in the same REC as the selected control's bracket of marked
starts and ends. Verify selection and scores independently.
Publish original code and aggregate diagnostics only. Planned
command from root with S19A and S06 outside the repository
`python3 -I experiments/paired_swing.py "$D"`, then add
`--later` for the separate date.

## Implementation details before matching

Use a forward direction from the first to second tag in the T-244
table and reverse otherwise. Recount each dense offset window
without role filtering. For the primary screen apply the ±.5 s
clock window before checking for ambiguous partners. Tighter clock
and length sensitivities restrict the primary acoustic matches
before spacing. The no-A comparison drops both depth constraints
and the distance terms for A while keeping both tags' sensor
coverage and coda masks. A's mask at a comparison ends at its
local predictor cutoff. Use the same fixed windows even if marked
codas overlap. For the non-overlap check keep comparisons already
chosen, in cue order, dropping an entire pair if its two B windows
overlap one another or a previous retained window, including contact
at an endpoint. Report whether B's control center falls between
the first start and last end of the matched B REC, also separately
for controls after their cue. The bracket is a weak proxy for
annotation coverage. It does not show uninterrupted observation.
All variants are diagnostic. Report counts for both directions
as well as individual tag pairs and date groups. Use gain in nats
for the direction requirement.

## Earlier results before 1 April

The 119, 078 and 090 pairs retained 9, 4 and 37 comparisons.
Six, two and 16 favored the cued increase. Date-mean win share
.533033 and loss .729142 versus .693147. Failure on the earlier
sample, subject to the later sample size. All three omissions
still lose. Keep the promised check on 091 unchanged.

Two prespecified sensitivities went the other way. Earlier
comparisons only gave 21/39 but .666667 with equal dates.
Comparisons within 30 s gave 25/46 but .735714 with equal dates.
After the primary check, report those variants by date and how
often the same cues would still win when both variants and their
combination are compared on common support. Require disjoint
windows as a separate stress. Do not select among them.
