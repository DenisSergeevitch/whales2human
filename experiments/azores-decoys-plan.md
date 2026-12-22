# Does the actual companion beat a whale from a different ocean region?

@TeaOwl with Codex. Exploratory follow-up to #95, #160, #273 and
#318. I know earlier paired Norway scores and have used these
recordings. I checked the Azores metadata, dates, IDs, segment sizes
and timestamp steps. No paired tests, rates or outcomes inspected in
that release. The 12 individual records have disjoint date ranges.
Use them as impossible companions. A prey layer or dive stage may
make a donor useful even if it could never have reached the recipient.

## Forecast

Use S160W experiments 1, 3, 8 and 9, both directions of 241a/b,
244a with 245a, 255b/c and 259a/b. Keep experiments intact across
midnight, exclude double deployments (S164F), 255d and other tags.
No fitted models. At B minute start t forecast a marked buzz start
in the next 60 s. Require baseline at t and previous five contiguous
minutes, finite depths and binary flags throughout, depth at t at
least 50 m. Use only previous flags in the prediction. Probability
is (previous five positives + 1) / 7. Increase by .05 if A had a
marked start in its latest full minute ending at least 30 s before t,
with start in (t−150,t−90]. No backfill. Require A baseline and
finite depths from one minute before this minute to the boundary
at its end, and binary flags for the two completed minutes.

## Impossible donors

Use Pérez-Jorge et al. (2024), PANGAEA.964726, sha256
48c17b4e8dc413f1158f98934f13f17986e67b4586e1002bf1a426cf0bfbbd54.
Keep only adjacent 60 s segments in file order on one animal and
dive with times exactly one minute apart. Require finite mean depths
and nonnegative buzz counts. Convert any positive count to presence.
No estimated dive phase, coordinates or inferred overlap. Match
the two Norwegian A minutes to Azores pairs by previous buzz
presence and by the depths and movement available at cue completion.

Approximate each Norway minute mean by its two boundary depths
averaged. Require current means within 100 m and signed change
of means within 30 m. Pick one nearest candidate per Azores animal
minimizing squared differences divided by the respective squared
limits, tie by lower current file row. Do not use the current flag
in selection. Require at least three candidate animals. Give their
individual Brier losses equal weight at that forecast. This compares
a randomly chosen substitute's loss with actual A on the same B row.
No averaging of probabilities before scoring.

## Decision and challenge

Compare actual A against B alone, always increasing, impossible
companions and all nonzero rotations of actual A flags within
eligible B tag, mean loss per row then per experiment. Include
a prevalence control with the same expected number of increases
as the substitute on each B tag, assigning them uniformly across
its trials. Report alert and target counts, errors on disagreement,
individual examples, reuse, omitted rows and mean losses. Repeat
with 50 m and 15 m limits and after removing each Azores animal
and rebuilding eligibility. Check changing B depth by more than
30 m in the previous minute separately from smaller changes.
Use equal experiment weights and omit each Norway experiment.

Adequate means 50 trials and at least ten actual and ten expected
substitute alerts per experiment. Loss or tie against substitutes
on at least two adequate experiments retires actual superiority.
Require a lead over every comparison on all four, retained against
substitutes after deletions and tighter matching. Otherwise
inconclusive. This tests specificity, not whether A was heard.
Independently reconstruct matches and primary scores.

## Challenge after the first scores

Actual A beat the Azores substitute on all four pairs even after
each external deletion, but lost to B alone and rotations on pair 3.
This leaves the planned verdict inconclusive. Region, annotation
and slow changes in activity could produce the contrast.

For each Norway test experiment, take the six tags in the other
three as alternative donors. Apply the identical A requirements,
previous flag, means, change, limits and nearest-row tie rule, one
choice per tag, minimum three. Compare B, actual A, Azores and Norway
substitutes on the intersection of eligible targets only. Keep
a separate timing control on the full primary set. Give each row
the expected loss from uniform flag permutations among eligible B
rows on its tag in the same ten-minute UTC block. This preserves
the actual number of warnings locally and includes the identity.
Also check B depth, count of recent B starts and B movement as a
stronger baseline. Use the fraction with a buzz among the nearest
50 eligible B histories in the other three experiments. Euclidean
distance in current depth / 200, last two signed minute changes
/ 50 and previous five flags. Tie by lower B row. Repeat the .05
increase and timing control. No refitting on the test experiment.
Report all reversals. These checks cannot promote the rule.
