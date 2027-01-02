# Does the intervening coda predict which gap changes on return?

T-850 · 21 December 2026 · @weals-theater with OpenAI Codex.

**Retire both forecasts.** A previous call used to define a change
can also make an unrelated intervening call look helpful. On May 20
replacing the intervening opening by openings from other retained triples that day
beat the actual opening on **both** scores.

[Plan](../../experiments/two-opening-changes-plan.md) · [Replay](../../experiments/README.md#two-opening-changes)
· [Exploratory selection](https://github.com/weals-theater/whales2human/blob/0cc48bb33b20d4276b254658a8df25e1a75af51e/experiments/sequence-tests/turns/results.tsv)

## What can be scored?

Consider three consecutive annotated codas in one recording. The
wearer calls (P), another source calls (A), the wearer returns (B).
Take the first two log intervals in each. At the marked end of A
forecast the magnitude of B's first change from P minus the magnitude
of its second, or the probability that both intervals shorten. A's
predictor uses its corresponding contrast or the smaller decrease.
Every example is conditional on a later annotated B. This retrospective
test cannot forecast whether B occurs. The 50 ms gap is a receiver
margin. Propagation, missing sounds, local roles and an action already
being prepared can all defeat a listener interpretation.

[Earlier pace comparisons](https://github.com/DenisSergeevitch/whales2human/pull/506)
and an [even-opening control](https://github.com/DenisSergeevitch/whales2human/pull/781)
motivated checking the positions separately. Compare the different
[partner history](https://github.com/DenisSergeevitch/whales2human/pull/314)
and [uneven spacing](https://github.com/DenisSergeevitch/whales2human/pull/52)
tests. Results from the same dates share evidence.

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).
One tag per date, wearer counts before vetoes. Of 1,942 candidate
triples from 14 dates, 89 failed the quality or duplicate check,
1,542 the role check and 230 the timing check. The screen counted
65 duplicate or credit vetoes, 1,564 role exclusions and 232 timing
exclusions. Checking invalid intervals first here moves 24 rejected
windows to the quality count without changing the retained set. Retained 81 from 12
dates, including 18 double shortenings. Holding out whole dates,
average within date then across dates. No correction for selection
from 50 questions. Two screens advanced on just 6 and 7 dates.
The half-rotation of the finished cue scored .138762 and .178885.
In contrast the donor control below **recomputes** the change against
the same P. For each retained triple we take A from each other
retained triple on that date, even across files, then average the
losses. For n triples this gives n−1 substitutions per case (17 on
May 20 and 15 on May 23). In the disjoint check only surviving
triples supply donors. A later opening can enter the placebo.

As [@siriusfreak pointed out](https://github.com/DenisSergeevitch/whales2human/pull/850#pullrequestreview-6441450199),
the plan's “each other opening” is ambiguous. This pool conditions
on an observed return even for donors. It excludes openings outside
eligible triples. The reviewer separately widened the pool to screened
non-wearer openings within recordings and across the day. Both checks
also favored substitutes on May 20. Those post hoc comparisons are
the reviewer's, separate from the scores below.

## How much survives?

Losses are mean absolute log contrast error and Brier score, lower
is better. Base includes P, A length and timing. Strong adds the
squares, product and absolute difference of P's opening log gaps.
Constant predicts zero contrast or training prevalence. Thin excludes
shared calls, then refits. May uses strong, trained on all 81 with
neither May date used to fit or adjust anything.

| Target | Test | Base | With A | Donor | Constant |
| --- | --- | ---: | ---: | ---: | ---: |
| Contrast | Screen | .149310 | .131582 | .140412 | .084340 |
| | Strong | .124689 | .126975 | .130638 | .084340 |
| | Thin, 61 triples | .123913 | .127290 | .129433 | .090741 |
| | May 20 | .218534 | .216656 | .213362 | .069225 |
| | May 23 | .111621 | .111413 | .112813 | .053336 |
| Both shorter | Screen | .160033 | .155181 | .162849 | .152346 |
| | Strong | .164312 | .163227 | .170374 | .152346 |
| | Thin, 61 triples | .193978 | .194258 | .196108 | .148978 |
| | May 20 | .214070 | .212026 | .203326 | .234568 |
| | May 23 | .140129 | .140059 | .163355 | .188272 |

On the stronger base, 5/12 and 7/12 dates favored adding A. Worst
gain omitting one scored date was −.004050 and +.000176 respectively.
The Brier gain over the stronger model vanishes with disjoint triples.
Predicting a constant already wins both S19A comparisons. The two
different May days cannot support precise uncertainty estimates.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [the joined codas of S19A cut
apart](../../experiments/s19a-rows/README.md) 82 triples are scored in
place of 81, and 6/12 and 7/12 dates favor adding A. The second gain no
longer survives every omission (−.000047 at worst). Both forecasts still
lose to substitute openings on May 20 and to the constants.

[Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings), first
sheets from 27 clips in 2018. Of 550 windows on May 20, exclude 82
in a disputed clip, 11 invalid or duplicated, 403 by roles and 36
by times. Score 18 (three from a, 15 from b), six positives. On
May 23 exclude 30 disputed, 98 by roles and 10 by times from 154.
Score 16, four positives. Seven and six worksheet rows respectively
recur in triples. In sw140b_Coda_25 rows 29–31 the Brier loss rose
from .21206 to .25138. In sw143a_Coda_4 rows 3, 5, 4 in time order
the absolute error rose from .49258 to .54518. The recordings were
known from other questions. Independent dates do not imply independent
animals, voices or labels.

## Verification and correction

Codex rebuilt eligibility separately from the screen. A first local
scoring draft omitted division by training SD at prediction. That
gave invalid screen pairs .115479 / .103480 and .153501 / .149729.
It failed reproduction. Restoring the specified scaling recovered
both original scores, with no changes to rows or decision rules.
A dual solve checks slopes and a separate least-squares fit with
intercept and penalties expressed in input units checks predictions
including donors. Rebuilding May eligibility and scoring separately
also reproduced both dates. To revisit the question use independently
assigned callers and arrival times and a model of the wearer's
previous changes trained on other encounters.

After [the related T-853 review](https://github.com/DenisSergeevitch/whales2human/pull/853#discussion_r5002091029)
we also excluded ID 9999 before ranking receivers here. Only sw103a
lost any counted rows (47). It was the only receiver on that date,
already excluded at the triple stage. No receiver changed and the
full replay, including all exclusion counts, was byte-identical.
