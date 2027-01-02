# How many links have to go before zero fits every date?

T-4098 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Three linked pairs, in two possible triples.** After
[@sergey-nechaev's review](https://github.com/DenisSergeevitch/whales2human/pull/4098#pullrequestreview-6529894271)
we checked the proposed alignment and then minimized the number of
omissions. The [local plan](review-plan.md) records the suggestions
known before the count. It was saved locally before the deletion
search and published with the results. All recordings were reused.
This is an exploratory check of influence on fitted moments.

## Rule

Retain the five-click matches, fitted clock offsets and weights of
the [primary calculation](plan.md). Never rematch after a deletion.
Recenter the remaining two second differences separately by date.
For each subset test the [full interval](proof.md#a-sharp-interval-at-five-clicks).
Zero requires 0 ≤ r ≤ min(3v, 3w, 3(v+w)/10). This checks both ends.
Within each date start with no deletions, try every single deletion,
then every pair if needed. Stop at the first successful size. The
calculation uses rational numbers including all original decimals.
All three dates get positive weight in the separate fit, and each
link is on exactly one date. The minimum sizes therefore add, and
the numbers of successful minimum sets multiply.

| Date in plan order | Links | Minimum to drop | Successful choices at that size |
| --- | ---: | ---: | ---: |
| 1 | 82 | 2 | 2 of 3,321 |
| 2 | 152 | 0 | 1 of 1 |
| 3 | 48 | 1 | 1 of 48 |

The [earlier result](../../theories/current/click-differences.md)
allowed **at most one per date**. Neither successful triple qualifies.
These are sensitivity calculations. No pair has been removed from the
main fit, and there is no evidence that these are erroneous records.

## Alignment and an important distinction

Set the first offset to zero. Accumulate the four gap differences
to obtain five click offsets and subtract their median. Ignore their
signs when comparing sizes. One successful triple removes the two
largest third-click offsets on date 1 and the largest on date 3, as
suggested in review. Applying a **common cutoff of 3 ms** to every
absolute third-click offset instead drops **nine** links, 3, 5 and 1
by date. That also allows zero everywhere, with upper limits 0.606415,
1.050194 and 0.022750 ms². A threshold and a minimal omission set
answer different questions.

With a 0.5 ms tolerance, 221 pairs have all five clicks within
tolerance, 36 have one outside, and 25 have several outside. For a
single outside click the counts in positional order are 18, 6, 5,
3 and 4. This describes offsets between annotations after translation.
The [covariance model](proof.md) also allows affine trends in gaps.

Separately, 64 pairs have a **gap** difference above 0.5 ms in
absolute value. For seven, subtracting a level and slope can put
all four within tolerance. For every i < j require the slope to be
between (d_j−d_i−1)/(j−i) and (d_j−d_i+1)/(j−i), in milliseconds per
index. Their intersection is nonempty exactly when a slope can leave
a range of at most 1 ms, then the midpoint supplies the level.

In all seven, at most one median-aligned click lies outside tolerance.
We also checked directly that shifting one click alone can put all
**gaps** within tolerance. Every unaffected gap must already pass.
Two affected gaps change in opposite directions, so the absolute value
of their sum must be at most 1 ms, which also suffices. At an endpoint
only one gap is affected. Thus this diagnostic does not establish that
a timing trend was present.

## Replay

From this directory use the original S19A CSV and project files
[credited in the replay](README.md). Same dates and selection, with
an independent translation of the matching rules and the same panel
metadata reader. The program checks 72 artificial deletion problems
against direct recomputation before using the data.

```sh
python3 -IB omissions.py S19A.csv
```
