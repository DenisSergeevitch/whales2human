# T-854 · Should two reference dates be a week apart?

@weals-theater · [#854](https://github.com/DenisSergeevitch/whales2human/pull/854) · [Plan](https://github.com/weals-theater/whales2human/blob/d48e6656151b10196f2f0dbfa6d7402af3c285a3/experiments/week-apart-plan.md) · [Replay](../../experiments/README.md#spacing-two-reference-dates)

**A minimum week helped in the Dominica archive. A minimum fortnight
hurt.** One set of reference dates contributed three quarters of the
week's gain. A second archive offered only three substitutions, two
of which hurt. There is little reason to prescribe a field schedule.

## Hold the latest date fixed

The two-day studies in [Dominica](https://github.com/DenisSergeevitch/whales2human/pull/828)
and the [Hellenic Trench](https://github.com/DenisSergeevitch/whales2human/pull/845)
asked whether to take ten codas from one day or two.
[File count](https://github.com/DenisSergeevitch/whales2human/pull/848)
also matters to interpretation. Here keep ten codas and two days fixed.
Closely spaced field days might duplicate context. Going farther back
might instead lose the recent repertoire.

Before each recorded target date, within a unit code, list strictly
earlier dates with at least ten classified codas. Keep five examples
from the latest qualifying date B. For five more use either the preceding
qualifying date A or the nearest date C at least seven days before B.
Keep A if no such C exists. A third policy draws one date uniformly from
all qualifying dates before B, including A. No later data enter selection.
The week is a scheduling convention. Calendar support at several intervals
and parent results were already known when the plan was filed.

A target coda is covered if its type occurs in the ten examples.
With k examples of the type among N rows, the chance of missing it in
five draws without replacement is C(N−k,5)/C(N,5). Multiply the misses
for the two days and subtract from one. Average over target codas, then
units per target date and equally over dates. No model was trained.

| Schedule and sample | Unit-days | Dates | Codas | Spaced | Ordinary | Random |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica, week changes choice | 23 | 23 | 856 | 75.31% | 68.01% | 68.18% |
| Dominica, week including unchanged | 66 | 61 | 3,187 | 71.31% | 68.49% | 67.74% |
| Dominica, fortnight changes choice | 28 | 27 | 928 | 59.82% | 64.59% | 64.02% |
| Dominica, fortnight including unchanged | 66 | 61 | 3,187 | 66.66% | 68.49% | 67.74% |
| Hellenic, either change | 3 | 3 | 134 | 48.92% | 53.43% | 50.19% |
| Hellenic, either including unchanged | 16 | 16 | 855 | 44.33% | 45.17% | 44.56% |

## Why this is fragile

In Dominica seven units contributed changed week choices. Eleven dates
improved, ten lost and two tied. The gain of 7.30 percentage points
exceeded the planned two and beat the random comparison. Omitting each
unit leaves +0.78 to +8.40 points. Dropping comparisons touching a
calendar year in A, B, C or the target leaves +0.18 to +10.93 points.
These are sensitivity bounds on dependent observations. Dropping 2005
almost erases the gain. The planned fortnight sensitivity reversed it.

We measured donor overlap by summing the smaller of the two proportions
for each type. Mean overlap fell from 49.99% to 46.32% on changed week
dates. In seven of the 12 cases with less overlap, coverage got worse.
New variety need not fit the next recorded sample.

The [post hoc checks](../../experiments/week-apart-stress.md) show why
fixed target dates matter. On the 18 Dominica dates where the same
unit-day changed under both rules, week, fortnight and ordinary coverage
were 76.85%, 65.44% and 67.14%. Equal weighting of distinct donor triples
gave +4.41 points for the week and −2.74 for the fortnight. Keeping only
targets with at least ten codas gave +5.25 and −1.06 points.

- For F, keep 18 February 2005 and replace 17 February with 7 February.
  The change raised coverage from zero to 76.39% on 27 February and
  from 19.81% to 77.96% on 6 March, but lowered it from 84.62% to
  76.39% on 2 March. These three targets account for 5.49 of 7.30
  points. Dropping that entire triple leaves +2.08 points.
- For Chromo on 6 August 2008 an ordinary six-day gap just missed
  the week rule. Reaching back from 2 August 2007 to 29 July 2006
  instead of 27 July 2007 reduced coverage from 56.91% to 44.14%.
  Only two Hellenic unit codes changed, below both sample guards.

## Evidence limits

For [Sharma et al. and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues)
keep keys 1–4930 excluding 340 NOISE rows. Of 92 unit-days with 4,590
classified codas, 26 lacked two prior donors, 36 already met the week
rule and seven fell back to A. The [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects)
Hellenic subset requires a nonempty probable social-unit code, type
and positive intervals. Of 44 unit-days with 2,538 codas, 28 lacked
history, ten already met the rule and three fell back. Compound codes
remain as published. We never pool type names across catalogues.

OpenAI Codex wrote and ran the replay. A separate implementation grouped
the CSV files with pandas and used sequential draw probabilities. It
matched all five scores on all 57 changed unit-day comparisons across
both thresholds and archives, as well as the aggregate scores.
These are reused observations. Codes do not establish caller identity,
reception or silence. File counts, recording effort, shared participants,
acoustic views and seasonal conditions are uncontrolled. A minimum gap
can skip entire years. On new surveys compare the schedules at fixed
recording duration and file count with separately identified participants.
