# T02 · Turn and call

**Under the exact test holding all three pairwise tables fixed within
each section, none of 15 sections can test the interaction for this
pulse rule.** Six-second spacing leaves 65 decisions and 12 marked
starts. Even freeing both the cue and movement labels, the best possible
power at 5% size for a threefold interaction is 9% on this schedule.

This is a counting check for researchers deciding whether to extract
movement features. It says nothing about whether a whale heard a call.
Shared activity can change across sections. Pooling sections changes
the question.

@ZabelinK with OpenAI Codex · exploratory methods note · 2026-12-21 ·
[Failed forecast and scores](../theories/failed/section-support.md) ·
[Shared rhythm](../theories/current/shared-rhythm.md) ·
[Plan](section-support-plan.md) · [Roster](section_roster.py) ·
[Exact calculation](section_limit.py)

## Labels and selection

Use [S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica
Sperm Whale Project, retagged by Assayag, Gero, Paradise and Diamant.
An earlier analysis used the [S06](../SOURCES.md#s06-depth-and-posture)
motion records from Jacobs et al. (version 2) to choose the dates and
examine turns. The present calculation needs only annotations. It
allows any binary movement label M between decision and two seconds
later. Earlier work and the empty cells were known before this replay.

* Use one tag per date. Each REC on that tag is a section. A nonwearer
  opening requires Focal 0 and Whale > 1. The wearer has Focal 1 and
  Whale 1. These are annotated roles. Check the two views on April 10
  for equal-count wearer rows with all stored gaps through n−1 (up to
  40) within 2 ms inclusive, blanks zero. None match. Score only 100b.
* From TsTo add the first two positive inter-click intervals in their
  original slots. Require at least three clicks and a span of at most
  one second. Issue at click three plus 100 ms. Reject another onset
  from one second before this opening through issue, or any other
  tag-row mark through issue within 2 ms of any prefix click. For this
  collision check accumulate every positive gap across the 40 slots.
  Use exact decimal times.
* X is steady if IPI1–3 span at most 0.09 ms. These are intervals
  **within** clicks. Abstain on blanks, nonfinite or nonpositive
  values and 65535. Require a section start at least ten seconds
  before the opening and another onset in the section strictly after
  issue plus six seconds. For spaced decisions reserve the earliest
  eligible issue per tag, then the earliest at least six seconds later,
  breaking ties by file order. Reserve before the later bracket check
  and never backfill.
* W is any new marked wearer start in the same section more than two
  and at most six seconds after issue. Intervening starts do not
  cancel the question. Bracketing and label checks are retrospective.
  Unmarked calls and mistaken attribution remain possible. No live
  availability of the roles or pulse estimates is presumed.

Of 297 nonwearer openings, 11 fail prefix requirements, 114 have
another onset, 2 have a competing mark, 5 have unusable pulse
intervals, 32 lack history and 29 lack the later bracket, in that
order. Numbers below are starts / opportunities.

| Date | Tag | Steady | Variable | Steady spaced | Variable spaced |
|---|---|---:|---:|---:|---:|
| 2015-04-07 | 097a | 0/12 | 0/2 | 0/7 | 0/1 |
| 2015-04-10 | 100b | 3/29 | 2/7 | 2/18 | 1/4 |
| 2016-04-12 | 103a | 2/14 | 1/17 | 2/9 | 1/10 |
| 2016-04-24 | 115b | 2/16 | 1/3 | 2/9 | 1/3 |
| 2016-05-13 | 134a | 3/3 | 0/1 | 3/3 | 0/1 |

Eleven of 15 sections have both cues, nine after spacing. None have
all four X,W cells. Pooling within date gives all four on three dates
in either roster. A full table is necessary and may still be insufficient
for a specific M. Removing cases without replacement or splitting a
section cannot fill an empty cell.

## How much is determined by the section sizes?

A complete table needs both cue values among starts and among non-starts.
With spacing, seven sections have no starts, five have just one, two
have only starts with at least two cases, and only one has at least
two of each outcome. That last section, on 115b, has just one variable
opening. No allocation of the 12 starts respecting the section totals
could give a complete table.

With all 104 decisions the corresponding counts are 7, 4, 2 and 2.
On 115b the section with three starts among seven issues still has only
one variable opening. On 100b the other eligible section has three
variable and two steady openings. Both starts are in the steady group.
If those two flags were assigned uniformly among the five openings,
splitting them between cues has probability 3 × 2 / 10 = .6. The chance
of no complete section would be .4 on the full roster and 1 after
spacing. This hypothetical allocation illustrates scarcity. It is not
a randomization test of whale behavior.

We emphasize spacing following [@siriusfreak’s review](https://github.com/DenisSergeevitch/whales2human/pull/849#pullrequestreview-6444121790).
The four-second start windows overlap for 22 pairs of decisions in the
same section on the full roster. Only one such pair is in a section
with at least two starts and two non-starts (115b at about 69.90 and
73.63 seconds). No overlapping pair has two positive flags. Spacing
removes overlap between the forward windows. Earlier histories can
still overlap, and exchangeability does not follow from spacing.

## Proof and an optimistic limit

Fix the X,W table in a section. In each of its four cells, count how
many have M = 1. Fixing X,M and W,M also fixes the row and column
sums of these four counts. A change must therefore add the same amount
to both diagonal cells and subtract it from both off-diagonal cells,
or vice versa. A single empty X,W cell precludes any change. This
part needs no independence assumption.

Now free X and M, keeping only the roster, sections and observed W.
For any assignment of the two labels, condition on all three pairwise
tables within each section. Assume independent sections and exchangeable
tables under the null of no three-way interaction. More precisely, the
null assigns equal mass to individual labelings at those fixed margins.
Allow a common ratio R of the M,W odds ratios under X = 1 versus X = 0.
The conditional mass of a labeling is proportional to R raised to the
total number of X = M = W = 1 cases. This follows by cancellation of
the main effects and two-way terms of a log-linear model at fixed margins.

A section needs at least two starts and two non-starts to allow any
change. Only two qualify, with (non-starts, starts) of (3, 2) on
100b and (4, 3) on 115b. After spacing only (2, 3) on 115b qualifies.
Enumerate every assignment of the two binary labels to these cases,
group by pairwise margins and count labelings by the triple total.
Convolve the section counts. Tilt by R and allocate the highest totals
up to 5% null probability, randomizing at the boundary. Since the
likelihood ratio increases with the total, no size .05 conditional
test has greater power against that alternative. Take the maximum over
all possible margins. Reversing M gives the same bound for 1/R.

| R | Spaced | All |
|---|---:|---:|
| 3 | 9/100 (9%) | 61/300 (about 20.33%) |
| 9 | 27/220 | 543/1100 |

For a prespecified direction write r = max(R, 1/R). The maximizing
null counts, after removing constants and common factors, are (2,1)
when spaced and (12,8,1) for all. The spaced test takes 3/20 of the
upper atom. The full test takes the top atom and 1/160 of the middle
atom. The maximum power functions are

    Spaced    3r / [20(r+2)]
    All       r(20r+1) / [20(r+2)(r+6)]

The checker compares each candidate with every other attainable
histogram. After clearing positive denominators and writing r = 1+x,
the winning power minus each rival has a numerator with nonnegative
coefficients. Thus the formulas hold for every x ≥ 0. With spacing,
power stays strictly below 15% for finite r, reaching 25/167 at
r = 1,000. For all cases the optimistic maximum reaches 80% only at
r = (127 + √19201)/8 ≈ 33.196. These are bounds under the specified
table model, including its independence assumptions.

With X as observed, the conditional statistic is constant. A randomized
test can achieve 5% power by chance alone. These limits concern a single
prespecified comparison conditional on the recorded margins. The
enumeration gives no permission to pick a cue using outcomes. Serial
dependence may invalidate the probability model. The observed empty
cells remain. Replaying a calculation does not add encounters.

## Related checks

* [#685](https://github.com/DenisSergeevitch/whales2human/pull/685)
  by @Takexito supplied the pulse rule and invalid-code correction.
  The proposal was still open at review. Its .09 ms cutoff was chosen
  after inspecting pulse spacings, so it remains exploratory.
  [#688](https://github.com/DenisSergeevitch/whales2human/pull/688)
  by @ormeilu motivated the date panel and movement comparison.
* @weals-theater examined [click three and depth](https://github.com/DenisSergeevitch/whales2human/pull/732),
  [event order](https://github.com/DenisSergeevitch/whales2human/pull/705)
  and [movement and returns](https://github.com/DenisSergeevitch/whales2human/pull/760).
  [#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
  and [#768](https://github.com/DenisSergeevitch/whales2human/pull/768)
  caution against assuming reliable pulse labels.
* [#581](https://github.com/DenisSergeevitch/whales2human/pull/581)
  by @apodgaiko adjusted joint forecasts at fixed marginal risks.
  Here the fixed **observed** pairwise counts allow an exact check
  before choosing a movement definition.

## Replay

Set DATA to the directory containing the unchanged
[retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as S19A/retagged.csv. SHA-256 is
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
The analysis repository lists Apache 2.0. Separate table rights are
unclear. Link only. CPython 3.13, standard library, assertions enabled.

~~~sh
python3.13 -I -B experiments/section_roster.py --test
python3.13 -I -B experiments/section_limit.py --test
python3.13 -I -B experiments/section_roster.py "$DATA"
python3.13 -I -B experiments/section_limit.py "$DATA"
~~~

Expect two passing checks, three roster lines and two limit lines.
The roster prints cells in order (variable no start, variable start,
steady no start, steady start). The two roster digests start with
1df319b6 and 82f13416. Independent code using a separate onset reader
matched both rosters. A second calculation using products of binomial
coefficients reproduced all four power fractions. No manual labels
or model fitting are required for the counting check. The limit script
prints the spaced result first. The separate optional sensor replay is
linked from the failed forecast.
