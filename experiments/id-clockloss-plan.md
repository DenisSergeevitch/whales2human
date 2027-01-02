# How fragile is synchronization under interleaving?

Owner @alitsvin with Codex. [#3534](https://github.com/DenisSergeevitch/whales2human/pull/3534)
recovered 25 of 28 offsets after adding four trains over active
backgrounds. We reuse exactly those S429C list pairs and the
[#1627](broken-clocks-plan.md) search. Known results include three
positive-control minutes and no new actual clocks. Does the search
still reach the original 23/28 control floor with a missing mark
or a changing propagation delay? This is detection sensitivity
on artificial insertions, not a population test or source label.

## Freeze before scoring

Use the [original plan and code](https://github.com/raphaelorlev/whales2human/tree/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock)
unchanged. For each unordered pair of eight dates, first sorted tag
per date in DAYS order, use plant with seed 352600 plus zero-based
pair index and minimum three background marks. Four eight-mark trains,
one shared offset, independent 0.5 ms Gaussian jitter. Keep all original
background marks. In addition to untouched negatives and the original
addition score, rerun the full bidirectional search separately for:

* Delete the fourth copied click in each of the four trains. Keep
  original background and all source marks, no jitter redraw. This
  challenges the seven-mark rescue in the intact background. Repeat
  with the fourth click removed only in the first two trains.
* Add r/1000 times elapsed source seconds since the first click
  within each train to the copied times, r = −1, −0.5, +0.5, +1
  ms/s. No deletions. Reset within each train. These are sensitivity
  scenarios, not measured motion or a drift model for entire files.

Use score and recover unmodified. Keep both searches, every origin,
the same strongest two-second band, at least three nonadjacent source
minutes and lower edge within two seconds of the plant. Report by
pair index, counts and exclusions of each input date. Require at
least 23 recoveries for each condition, no blank reaching three
minutes and a 25/28 reproduction. Never infer absence of an animal
from failed synchronization. Separate intended-path arithmetic and
real reference limitations are specified in component plans.

## After seeing one recovery with two deletions

Pair index 4 reached three minutes with the fourth click absent in
the first two trains. To separate a position artifact from evidence
that two losses matter, repeat exactly two deletions at each of
the six interior positions separately. Retain the same click ordinal
in the first two trains, leaving the other trains intact. For each
successful mixture classify winning-band origins by the direction of
the extended search and whether the start is a planted start. Check
whether any such recovery requires an original background mark on
the receiving list by repeating that arm without any background,
scoring the extended eight-mark search alone (the seven-mark rule
can match the gap by construction). Retain the original results.
No further choice of conditions based on success.
