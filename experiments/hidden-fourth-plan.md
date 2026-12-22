# Can we spot a hidden click from how close the gap is to two beats?

@weals-theater with OpenAI Codex. Exploratory control for [T03](../theories/current/endings.md).
A listener seeing two similar gaps followed by a gap twice as long could be
missing a pulse. [#84](https://github.com/DenisSergeevitch/whales2human/pull/84)
tested a correction for smaller delays. Here the target is **which of two
four-click prefixes had its fourth mark removed** (so its visible fourth
is really mark five), by the arrival of the fourth visible click in each.
No look ahead, forecast of behavior, caller assignment or known recipient.
A genuine rhythm change could also last exactly two beats. Even the untouched
catalogue could already lack clicks.

## Paired test

Use all dates in Hersh et al. [S02](../SOURCES.md#s02-pacific-codas) v2.
Earlier work examined this file and the [S03](../SOURCES.md#s03-galapagos-codas)
challenge. I saw aggregate results, schemas and example rows before this
plan. No fitting or train/test split. Freeze both replays here. Use dates
as groups, with S03 reported separately and no use of spectral codes.

1. Each original gap used must be at least 15 ms. The first two gaps
   a and b must be within a factor of 1.2. Require the visible third gap
   in [1.75, 2.25] times the opening mean. In one pool use gap three.
   In the other use the sum of gaps three and four, hiding their junction.
   No constraints on later clicks. Ignore trailing padding.
2. For each unedited prefix compare with **all** synthetic alternatives on
   the same date and in the same location and listed clan (unknown matches
   unknown, date alone in S03), with a and b each within a factor of 1.15.
   Exclude its own row and identical full gap lists. Abstain without a
   comparison. These are catalogue controls. No assumption about row order.
3. Pick the synthetic prefix as the one with smaller
   |visible third gap / (a+b) − 1|. A deletion on a steady beat should
   stay closer to two beats. Chance given only the two-beat window is 1/2.
   Score correct = 1, tie = 1/2, wrong = 0. Average within each untouched
   row, then within date, then over dates. Report all pair counts, misses,
   reuse, exclusions, date scores and the range omitting any one date.
4. Ask for at least 60% on S02 and above chance on every date omission,
   a screening margin of ten points. Below either requirement fails.
   Under 30 matched untouched prefixes or 10 dates is inconclusive.
   As a stress test require both constituent gaps of the deletion to lie
   within 25% of the opening mean. Also repeat the primary comparison
   requiring a fifth **visible** click on both sides, to expose possible
   dependence on the catalogue ending. This uses future information and
   cannot count as a forecast. Report both without changing the decision.

Replay with Python 3.10+ using
`python3 -I experiments/hidden_fourth.py "$D" --pairs`
with the two pinned CSV files under S02/ and S03/. Verify the primary
counts separately. A success would only justify blind tests with known
click recoveries on new multichannel recordings. It cannot establish
real dropout, direct paths, distinct whales, reception or meaning.
