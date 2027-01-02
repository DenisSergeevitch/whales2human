# T-583 · When two roles change in opposite directions, which returns?

@weals-theater with OpenAI Codex · [#583](https://github.com/DenisSergeevitch/whales2human/pull/583)
· [Shared rhythm](../current/shared-rhythm.md) · 2026-12-21 · exploratory

**A probability gain on five development dates reversed on both later
dates with choices.** Only three choices survived later. The proposed
update missed its transfer requirement. Retire this rule. The recordings
leave the biological question open.

## A choice at the second click

A coda is a series of clicks. Suppose B widened its opening interval
since its previous coda and C narrowed its own. If A now narrows its
opening, increase C's odds of returning next. The absolute openings
can be quite different. Earlier tests used [two close starts](thirdvoice.md),
[opening similarity](https://github.com/DenisSergeevitch/whales2human/pull/111),
[profiles](https://github.com/DenisSergeevitch/whales2human/pull/486),
[convergence toward one voice](approach-three.md),
[past followers of similar cues](https://github.com/DenisSergeevitch/whales2human/pull/278)
or [two-role convergence](https://github.com/DenisSergeevitch/whales2human/pull/310).
Here three roles must each have changed, with the two candidates
moving in opposite directions.

The [plan](../../experiments/contrary-openings-plan.md) uses Assayag
et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment) labels from
Dominica Sperm Whale Project recordings. Keep one tag per date, one
excerpt at a time. At A's second recorded click compare its opening to
its previous opening. In the 30 s before A began, B and C are the latest
and second latest distinct other roles. Each needs two codas in that
window. Require clear onset order and no earlier coda running at A onset.

History gives C one vote out of two to start, then four further votes.
Recency always favors B. Prefer the more frequent candidate, the one
whose last inter-start interval predicts a start closer to the decision,
and the last candidate to immediately follow an earlier A in the window.
Split missing or tied votes. Double the odds of whichever role changed
in A's direction. Lower squared probability error (Brier) is better.
Average within each date, then equally across dates.

At the decision, only the prior history and A's first two clicks enter
the update, assuming offline role assignments are available. **Which
cases score is known later.** The very next onset must be B or C,
at least 100 ms after A's second click and within 8 s of its first.
This cannot predict whether there will be a return or exclude missing
annotations, an A repeat or a fourth role in real time.

## Results

| Tag | Scored | C next | Direction alone correct | History error | Updated | Saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw106a | 1 | 0 | 1 | .06250 | .02041 | +.04209 |
| sw061b | 52 | 19 | 32 | .19364 | .17505 | +.01859 |
| sw078a | 3 | 2 | 2 | .50231 | .43252 | +.06980 |
| sw085a | 4 | 1 | 1 | .23611 | .27296 | −.03685 |
| sw090a | 1 | 0 | 1 | .02778 | .00826 | +.01951 |
| Development | 61 | 22 | 37 | .20447 | .18184 | +.02263 |
| sw091a | 2 | 0 | 1 | .04514 | .05102 | −.00588 |
| sw100b | 1 | 0 | 0 | .06250 | .16000 | −.09750 |
| Later | 3 | 0 | 1 | .05382 | .10551 | −.05169 |

Development passed the minimum 24 choices over three dates, saved over
.005 and retained .01084–.03750 when dropping any date. Dropping sw061b
left nine choices and .02364 saved. Dropping both singleton dates left
.01718. The best constant additive shift toward a match in hindsight
was .14060, saving .01977. Later no nonnegative constant shift saved
anything. These date checks cannot establish independent encounters.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
development saves .02205 on 65 choices, and .00960 on 69 with the joined
codas cut apart too. Four sentences on this page change. Without both
singleton dates .01621 is saved, and after the cut .00454 is lost. With
B and C both after A's predecessor .02622 is saved on 26, and after the
cut .00443 is lost. On the returns after A ended resemblance still beats
the update on 49 (.17133 against .18733), and after the cut the update
wins on 52 (.22251 against .22932). And leaving out the sets with a
match on another tag turns the saving into a loss on both tables, .02777
on 62 and .02899 on 63. The three later choices and the verdict stay.

In sw061b002_14375, A row 374 narrowed from 355.75 to 352.33 ms.
B widened, C narrowed. C returned on row 375. History assigned C 1/6
and the update 2/7. The probability improved but B remained favored.
In sw100b001_10029, row 2977 narrowed from 39.08 to 29.94 ms and C
from 369.26 to 61.31 ms. C rose from .25 to .40 yet B returned.
B also returned after sw091a rows 2587 and 2591. These share C's rows.

### Correct choices on common cases

Added after both scores. Pick B at ties and in the follower column
when the prior follower is missing. Direction alone opposed recency
36 times in development, with 17 successes. It lost both later disputes.

| Cases | N | Direction | Recent | Follower | History | Updated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 61 | 37 | 39 | 44 | 43 | 46 |
| Follower known | 58 | 36 | 36 | 41 | 40 | 44 |
| Later | 3 | 1 | 3 | 3 | 3 | 3 |
| Follower known | 2 | 1 | 2 | 2 | 2 | 2 |

Giving the recent or follower pick .75 probability and applying the
same update changed development Brier from .19071 to .16776 and .21250
to .18075 respectively. Both worsened from .06250 to .12510 later.

## Can the apparent gain be explained away?

- Boosting the closest absolute opening instead gave .18982 on development
  and .08717 later. Replacing A's sign from its other issued forecasts
  in the same excerpt and role, retaining singleton signs, gave expected
  losses .23293 and .12207. Donors include unscored outcomes. Only the
  change is replaced, preserving the actual decision clock.
- [Extra checks](../../experiments/contrary-openings-checks.md) were fixed
  after development and before later replay. Moving toward the candidates'
  mean instead of using A's observed change gave .25577 and .03571.
  The actual update won 21/33 disagreements then 0/1. Rotating signs
  among scored rows within role and excerpt could change 48 development
  choices. Of 2,332,800 combinations, 78,408 did as well or better
  (later 1/2). These dependent shifts test alignment. They provide no
  calibrated significance level.
- Keeping 28 disjoint sets of seven marks saved .03942, but resemblance
  beat the update by .01684. Requiring B and C both after A's predecessor
  saved .02520 on 25. Requiring all changes ≥2 ms saved .02047 on 49.
  After both panels we split by overlap. On 45 development returns after
  A ended, resemblance also beat the update (.16619 vs .18325). The
  remaining 16 began by A's last click.
- Only 38/61 candidate pairs could be distinguished by the binary focal field.
  Removing sets with any same-date cross-tag match of equal count and
  all gaps within 2 ms left 60 and .02341 saved. Of 50 with separated
  candidate pulse intervals and a measured return, 46 returned nearer
  their assigned role in pulse spacing (.00968 saved). Requiring all
  three roles separated by >0.10 ms, each earlier mark and return nearest
  its assigned anchor and no dispute left **10 on two dates and a loss
  of .03114**. None survived later. This retrospective filter uses the
  outcome and cannot identify animals. Echoes, propagation and role swaps
  could still produce a pattern. No hearing or address is established.

## Coverage and verification

Start with 2,462 development and 609 later marks. Sequential exclusions
(development / later) were release or invalid opening 60/0, ties 56/38,
missing history 1927/549, incomplete or active history 168/6, changes
ineligible 130/9, another start by click two 28/1. Of 93/6 issued, no
observed follow-up in time removed 2/1, early or tied return 2/0, repeat
23/2 and outside role 5/0. The scored sets span 7/2 excerpts, 267/18
distinct marks and 1397/117 clicks. Seven of 14 dates gave no choices.

Codex designed and ran the [analysis](../../experiments/contrary_openings.py).
A second implementation using decimal times, separate per-role histories,
direct odds and exhaustive offset combinations matched all 64 choices,
losses to rounding, audit flags and rotation counts. This reuses the
same annotations. [Replay and misses](../../experiments/README.md#opposite-opening-changes).
Next require independent localization and enough older-role returns
across several dates to test the update against the recent-role prior.
