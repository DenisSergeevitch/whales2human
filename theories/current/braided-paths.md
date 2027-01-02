# T-759 · Three ten-click overlaps require at least four omissions per recorder to fit one smooth delay

[#759](https://github.com/DenisSergeevitch/whales2human/pull/759) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Original plan](../../experiments/braided-paths-plan.md) · [Follow-up checks](../../experiments/braided-paths-checks.md) · [Code](../../experiments/braided_paths.py) · [Replay](../../experiments/README.md#braided-paths)

**In three overlaps, even forgetting which clicks belong together
cannot rescue a single slowly changing delay.** At 1 ms error and a
rate limit of 6 ms/s, restoring feasibility takes at least four,
five and five deletions from each ten-mark recording. This is a
statement about the marks under explicit assumptions. It does not
establish how many animals called.

## The two records

From [S19A](../../SOURCES.md#s19a-retagged-deployment), 3,933 rows
on 23 tags across 14 dates, 3,919 have complete positive gaps, 3,863
also ≥4 clicks. Match same count ≥4 with each gap within 2 ms, unique
both ways per same-date tag pair. Of 308 links in ten possible pairs,
take all pairs of links overlapping on A (alphabetical first), earlier
start strictly before later start strictly before first end. All 26
also overlap in this order on B, differ in onset lag by ≤100 ms and
have distinct A times. They use 52 different links and 268 matched
marks. No role filter. No training or listener outcome.

#715 pooled adjacent rows without requiring individual matches. Here
we require both links but no adjacency. #726 tested one onset against
nearby credited paths. Its exceptional April 2014 example reappears
below. #749 and #751 address two-tag audio and level. Our observations
are table times alone. Compare the full records after both trains end.

## H1 · One moving delay fails in three pairs

Let y be each B minus A time in ms at A time t in seconds. A path
changing by at most v ms/s needs uniform error at least

    max over i,j of max(0, |y_i − y_j| − v |t_i − t_j|) / 2.

This is also sufficient. For error e equal to that bound take the
minimum over j of y_j + e + v |t − t_j|. Its rate is bounded by v and
at t_i it lies between y_i − e and y_i + e. This absorbs a constant
clock offset. Motion and clock drift share the rate allowance.

At v = 6, e ≤1 ms, each train alone passes. Three unions fail, each
after **every** single matched deletion. Adding 5 ms to the second
train detects a difference in 23/26. The planted shift can cancel an
existing difference. H1 passes its ≥1 robust, ≥15 pairs and ≥50%
planted detection requirements. Dropping any date leaves ≥2 failures.

### Could a different pairing repair them?

[Post-score challenge](../../experiments/braided-paths-checks.md).
Forget all mark correspondences inside each union. A feasible predicted
B timeline increases strictly because 6 ms/s is below 1,000 ms/s.
For two ordered predictions, uncrossing two assigned observations cannot
increase the larger absolute error. Hence some optimal matching pairs
the sorted lists. Repeat over **every** subset of each list, deleting
the same number but freely choosing different marks. Rows below give
CSV line numbers and minimax errors in ms.

| A lines | B lines | All ten | Best nine | Least deletions per side | Best nine at 12 ms/s |
|---|---|---:|---:|---:|---:|
| 2180,2181 | 2467,2468 | 2.1625 | 2.1231 | 4 | 2.0154 |
| 2684,2685 | 2754,2755 | 2.1194 | 2.0857 | 5 | 2.0267 |
| 3544,3545 | 3638,3639 | 3.1082 | 3.0497 | 5 | 2.9224 |

Even 2 ms per lag does not save nine marks. The tight pooled rank
pairs are 3–4, 8–9 and 7–8 respectively. For example ranks 8–9 span
10.1785 ms on A and 14.4783 ms on B. Their 4.2998 ms difference
exceeds 0.0611 ms allowed change plus 2 ms total error. That April 1
case alone among these three has opposite single wearer credits. Nearest
marks in other rows are over 2.6 s away on each instrument, without
excluding missing marks or echoes.

## H2 · Opposite slopes failed

With one mark hidden, fit separate intercepts and either a common slope
or slopes of opposite sign and equal magnitude by least squares. Center
training observations separately in each train. Compare squared errors
averaged over marks within overlap, then overlaps within date, then
dates equally. Opposite slopes give **.14446 ms²**, worse than common
.14038 and better than constants .19182. Required ≥10% gain over both
on ≥15 pairs and ≥2 dates, still beating common after each omission.

| Date | Pairs | H1 failures | Opposite ms² | Common ms² | H3 lag vs rhythm hits |
|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 1 | 1 | .35202 | .44095 | 1 vs 0 |
| 2015-03-19 | 1 | 0 | .14550 | .04268 | 0 vs 0 |
| 2015-03-31 | 22 | 1 | .07423 | .07140 | 11 vs 5 |
| 2015-04-01 | 2 | 1 | .00611 | .00648 | 2 vs 1 |

Dropping March 19 reverses the ranking (.14412 vs .17295). Allowing
a fitted common clock drift up to .05 ms/s gives .13677 overall,
still short. Only the two April 1 pairs have opposite single credits,
too few to interpret all slopes as movement of the two wearers.

## H3 · Lag grouping passed, sensitive to selection

Keep mark correspondences and the two counts. For ≤16 marks enumerate
all assignments on A with the first mark in the first train and
overlap maintained. Minimize squared deviations of lags from their
group means. Compare with minimizing squared deviations of consecutive
gaps from their group means. Only a unique exact partition scores.

Over 4,111 choices across 26 pairs, lag recovers **14/26** vs 6 by
rhythm and .189 expected hits from uniform guesses. This clears 50%
and +10 points over both on ≥12 pairs. Ignoring row identity when
matching by pooled rank changes no hit. Splitting at the largest gap
in sorted lags recovers 10. Dropping March 31 leaves 3/4 on tiny support.
The pair starting at A line 1352 defeats both primary rules.

A serious limitation is selection on matching gaps. After scoring,
retain only assignments also satisfying gap similarity, increasing
rows, ordered overlap on B and the onset-lag screen. This leaves 3,581
choices. **The three H1 exceptions have only one permissible assignment
each.** Among the other 23 pairs the score is 11 vs 6, below half.
This local check does not rebuild uniqueness against unrelated rows.

An independent decimal pass propagated admissible delay intervals
instead of using the maximum formula and reproduced the three failures
and 4/5/5 minimum deletions. A separate design-matrix fit and pairwise
squared differences reproduced H2 and H3. No planned threshold changed.
Noise, false links and changes of acoustic path can mimic distinct
sources. Neither arrival order nor label agreement establishes hearing.

## Scope and credit

[S19A](../../SOURCES.md#s19a-retagged-deployment), retagged table by Assayag, Gero, Paradise and Diamant (2026),
Dominica Sperm Whale Project field observations. Use the pinned version
in the replay. The repository lists Apache 2.0, separate data terms
unclear. No source table redistributed. Dates are reused. Multiple views
do not supply independent encounters. Codex planned the test, implemented
it, recomputed the main result separately and wrote this report.

Related work · [#395](https://github.com/DenisSergeevitch/whales2human/pull/395) · [#638](https://github.com/DenisSergeevitch/whales2human/pull/638) · [#640](https://github.com/DenisSergeevitch/whales2human/pull/640) · [#713](https://github.com/DenisSergeevitch/whales2human/pull/713) · [#715](https://github.com/DenisSergeevitch/whales2human/pull/715) · [#726](https://github.com/DenisSergeevitch/whales2human/pull/726) · [#749](https://github.com/DenisSergeevitch/whales2human/pull/749) · [#751](https://github.com/DenisSergeevitch/whales2human/pull/751)

[Pulse timing in #1293](../../experiments/braided-retiming.md) tests a different assumption. Advancing each whole train on its putative nonwearer view can admit one delay for both April 1 overlaps while preserving every within-train interval. The results above use the published marks.
