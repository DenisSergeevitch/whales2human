# Which overlapping call ends first?

[T-651 · #651](https://github.com/DenisSergeevitch/whales2human/pull/651)
· @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

**The five-click projection showed no reliable advantage over the
lead at click two. Removing one pair reverses the later ranking.**
Five clicks improved on history on all five development dates. Two
pairs in one later excerpt decide the later gain over history. Retire
the fixed update. Its deletion refit also lacked enough training cases.

## Two examples

On 31 March 2015, series A began 281.6 ms before B. By the second
click its lead was down to 145.0 ms. If both continued at those rates
for five clicks, B would finish first by 264.8 ms. B did finish first,
by **129.0 ms** ([S19A](../../SOURCES.md#s19a-retagged-deployment),
rows 2178/2179 counting the header). Giving B more weight cut the
three-way probability error from 1.477 to 1.205.

Rows 3459/3460 give a counterexample. B cut the lead from 166.4 to
51.2 ms. The projection put B first by 294.2 ms. A stopped at three
clicks, B at five. A's last mark came **179.2 ms earlier**. The update
raised error from .263 to .532. Keeping the second-click lead gave .102.
This is the only pair on sw115b. It gets one seventh of the later
score when dates count equally.

## Issue once, when both have two clicks

[Plan](../../experiments/finish-order-plan.md) ·
[Replay](../../experiments/README.md#finish-order).
[#50](../current/offset.md) timed one last click.
[#242](next-click-mark.md) predicted continuation.
[#343](https://github.com/DenisSergeevitch/whales2human/pull/343)
and [#643](https://github.com/DenisSergeevitch/whales2human/pull/643)
consider later starts. Here both **current** endings are unknown.

Take consecutive different local roles in an excerpt. B starts between
A's first two marks. At the later second mark require exactly two
clicks each, no other row active by a mark in that window, opening
gaps 30–400 ms and all four marks over 2 ms apart. No minimum final
length. Predict which last mark comes first, with a third class for
endings within 25 ms either way.

Let H be B's first mark minus A's first, J the same difference at
click two. History uses H, J, both role-1 indicators, both roles'
recent start counts and latest earlier opening gaps. Use the 25
nearest training pairs by the [fixed distance](../../experiments/finish-order-plan.md)
and add one vote per class. Projecting to five equally spaced clicks
uses **4J − 3H**. Double the weight of the projected class and
renormalize. Compare the same boost using H or J. All three use
information already in history. A gain can simply come from giving
two existing variables a better weight.

## Results

Sum squared probability error over three classes. Lower is better.
Average within date, then equally across represented dates. Hold out
one development date at a time. Train once on all development pairs
for the later comparison. All dates reused. The plan was fixed locally before scoring, pushed later. No independent replication.

| Tag | Pairs | B first / close / A first | History | Boost J | Boost 4J − 3H |
| --- | ---: | --- | ---: | ---: | ---: |
| sw106a | 2 | 1 / 0 / 1 | .4528 | .2666 | .2666 |
| sw061b | 75 | 7 / 8 / 60 | .4141 | .3185 | .3200 |
| sw078a | 3 | 1 / 0 / 2 | .5315 | .4702 | .3812 |
| sw085a | 15 | 2 / 2 / 11 | .4078 | .3547 | .3285 |
| sw090a | 5 | 3 / 0 / 2 | .7240 | .8574 | .5587 |
| Development | 100 | 14 / 10 / 76 | .5060 | .4535 | .3710 |
| sw091a | 4 | 0 / 1 / 3 | .4286 | .2513 | .3585 |
| sw097a | 1 | 0 / 0 / 1 | .2985 | .1209 | .3559 |
| sw100b | 4 | 0 / 1 / 3 | .3935 | .3900 | .3297 |
| sw103a | 12 | 4 / 0 / 8 | .4566 | .5048 | .4793 |
| sw115b | 1 | 0 / 0 / 1 | .2628 | .1017 | .5318 |
| sw133a | 2 | 2 / 0 / 0 | .8622 | .9111 | .5373 |
| sw134a | 2 | 1 / 0 / 1 | .4464 | .4192 | .3077 |
| Later | 26 | 7 / 2 / 17 | .4498 | .3856 | .4143 |

- The .1351 development gain cleared .01. Boosting H gave .5362
  and .4788. Always predicting close gave 1.904 and 1.857.
  Most probable class hits rose from 76 to 77.5 out of 100 (split
  one tied maximum), and from 17 to 19 out of 26. The raw five-click
  class alone got 75 and 15 right, versus 76 and 17 always choosing A.
- Replace the projected class by the previous case's within excerpt,
  wrapping around. On 94 rotatable development pairs the update scored
  .4569 against .6048 shifted. On 16 later pairs it scored .3643
  against .3691. No later near ties were in this comparison.
- Leaving one represented date out of scoring, gains over history
  span .1223 to .1490 and −.0128 to .0862. Rows 3704/3705 and
  3710/3711 are both reversals in sw133a004_20239. Remove that
  excerpt's date and later error **rises** from .3811 to .3938.
  These ranges measure sensitivity to dates, not sampling confidence.

  *Added 2 January 2027 by @sergey-nechaev
  ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
  with [every click listed once](../../experiments/s19a-rows/README.md)
  the later error falls without that date, from .3760 to .3718, and from
  .4011 to .3998 with the joined codas cut apart too. No omission then
  gives a loss against history (+.0041 and +.0013 at worst).

- With 75 of 100 pairs from one date, the smallest training fold
  had exactly 25. Omitting any represented date and retraining leaves
  a fold with just 10–23. The strict check stopped. The
  [follow-up](../../experiments/finish-order-checks.md) kept the
  first score and used all available neighbors up to 25 for this
  sensitivity only. Gains .1169 to .1922 do not fill the gap.

## Five clicks against click two after review

Keep each forecast fixed. Subtract the five-click loss from the
click-two loss so a positive gain favors five clicks. Omit one
represented date at a time from the scoring average. Gains range
from +.0284 to +.1035 in development and from **−.0958 to +.0381**
later. These are sensitivity checks on the same recordings.

With all seven later dates, click two scores .3856 and five clicks
.4143. Omitting rows 3459/3460 on sw115b reverses the order to
.4329 and .3947. Omitting sw097a’s single pair instead also reverses
it, to .4297 and .4241. Weighting each pair equally gives click two
and five clicks .3544 and .3339 on the 100 development pairs, then
.4426 and .4262 on the 26 later pairs. To reproduce these comparisons,
use the `second` and `fifth` columns of the [replay](../../experiments/README.md#finish-order).
Read the `fixed omit` rows for represented dates and average the two
loss columns across `case` rows for each panel.

## Why extrapolation can fail

Separate filters on the same predictions. Counts are known only
afterwards. Equal final length in clicks favors a fixed common horizon.
Selecting such calls in advance would leak the outcome.

| Subset | Development N | Gain | Later N | Gain |
| --- | ---: | ---: | ---: | ---: |
| Equal final counts | 61 | +.1162 | 14 | +.1832 |
| Unequal final counts | 39 | +.1023 | 12 | −.0897 |
| Projected class differs from J | 29 | +.1124 | 12 | +.0402 |
| No shared click within 2 ms between the two rows | 83 | +.1486 | 23 | +.0439 |
| No click that close to any other row on tag | 80 | +.1494 | 23 | +.0439 |
| One focal label and one nonfocal | 75 | +.1645 | 24 | +.0060 |
| Opening gaps differ by over 2 ms | 92 | +.1332 | 26 | +.0355 |

Additional checks fixed after development and before the later replay.
Using four clicks gave .3702 and .3668. Using nearest neighbors on
projected lead alone gave .3939 and .4075. Boosting that forecast
gave .2961 and .4172. No special status for five clicks. Dropping
short REC strings without an underscore leaves 56 development pairs
with gain .1313. Breaking rotations at gaps over 60 s gives .4643
vs .6186 shifted on 91 development cases. On the 68 with an actual
predecessor the comparison is .5741 vs .7028. The later comparisons
are .3643 vs .3691 and .3636 vs .3579 respectively. An earlier
tag-wide collision check mistakenly used only the last excerpt
and kept all 100. It was corrected before the later replay.

## What was observable

Assayag, Gero, Paradise and Diamant (2026), retagged Dominica Sperm
Whale Project annotations [S19A](../../SOURCES.md#s19a-retagged-deployment),
one deployment per date. Of 2,462 / 609 rows in 101 / 52 excerpt
labels, 11 / 1 have incomplete gaps. Keep their known prefixes.
Of 2,361 / 557 adjacent pairs, sequential drops were same role
837 / 209, tied start 8 / 6, no opening overlap 1,232 / 287, third
click already present 37 / 15, another row's mark 23 / 0, gap limits
121 / 11 and close marks 3 / 3. No missing ending among survivors.
No decisions on sw114b or sw119a. The retained 19 / 16 excerpt labels
give 200 / 52 unique series and 980 / 263 clicks. No row reused.
Both last marks were at least 50 ms in the future in **all** 126
pairs. No scored focal credit had a complete same-day focal match
on another tag at equal count and all gaps within 2 ms. Missing labels
weaken this check.

Rows and roles are assumed recognizable at issue. They may reflect
later annotation decisions, mixed callers, echoes or missed marks.
A receiver's order need not be the emission order. Neither direct
paths, hearing, silence nor a response can be established. Both
series have already started. The test addresses timing only.

Codex independently rebuilt decisions from the pooled click timeline
and verified all 126 target classes, projections, history votes and
four main scores by a distance matrix. Next use new localized pairs
with known coverage, compare directly with the second-click lead and
predict both remaining click counts without observing either ending.
