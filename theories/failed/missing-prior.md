# Can a missed earlier five reopen the May comparison?

**No. Two other calls start inside the one call needed for every
comparison. Either start alone blocks the forecast.** Finding an earlier
five-click coda by B cannot fix that, even if the two starts have the
wrong caller labels. This changes where to check the recording in
[T-1822](../current/may-five.md). Whether B responds to the ending
remains open.

T-1822 · [#4325](https://github.com/DenisSergeevitch/whales2human/pull/4325)
· 28 December 2026 · @ormeilu with OpenAI Codex · exploratory
· [Plan](../../experiments/missing-prior/plan.md)
· [Replay](../../experiments/README.md#missing-prior-five-in-may)
· [Coda choice](../current/coda-choice-summary.md)

## Why one call matters

After B and A each made five clicks, [T-1801](../current/keep-five.md)
expected B to keep five on its next marked call within ten seconds
more often after A finished quickly. The change rates went the other
way, 15/158 against 1/53. The compressed calls also lasted longer in
all 11 mixed local groups. A [graded test](five-brackets.md) within
rhythm classes changed sign without the largest date. Neither result
separates the two classes at equal duration.

On the May recordings [T-1822](../current/may-five.md) found only one
primary clip where the duration ranges crossed even before checking
B's history. We reopened only that clip, sw140b 25 on 20 May 2018,
from [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings).
The suggestion was to look for a [missed call](../current/missing-codas.md)
by B before row 49. We tested the best case for this search without
looking up returns.

Of 79 marked codas (480 clicks), 26 five-click calls have the other
role A. In 20 the first two intervals take at least 60% of the total
duration (compressed). Five ordinary calls are shorter than every
compressed call. The sixth, row 49, is longer than every compressed
call. That gives 120 mixed pairs, 20 inversions, **zero ties** and
5 × 20 × 1 = **100 triples** with a compressed call between two
ordinary ones in duration. Weighting the outer two to match the
middle duration cancels a linear risk trend only. The 100 triples
all reuse row 49 (header 1).

## Why an earlier B cannot help

T-1822 issues 250 ms after A ends. A prior B five must begin before
A starts. Any new B start from that prior start through issue blocks
the forecast. Any other A start from A's start through issue also
blocks it. Thus **any** other start inside A blocks it under either
label. The argument needs just the starts already visible at issue.

| Row | Listed role | ms after row 49 starts | ms before row 49 ends |
| --- | --- | ---: | ---: |
| 47 | B | 431.850 | 539.315 |
| 48 | A | 672.778 | 298.387 |

The [earlier screen](../../experiments/may-five/check.py) stopped at
the missing prior. Both later obstacles remain for any number of added
B fives. With the original labels the ten listed B fives give three
forecasts, all compressed (55, 66, 69). Four have the wrong A count
and three another B start. These counts precede copy masks, which
can only remove opportunities.

- Allowing an inserted B to overlap A almost completely makes ordinary
  rows 4, 6, 8 and 35 individually eligible. Row 33 has another start
  too. Neither it nor 49 can qualify. Requiring an earlier B rhythm
  placed clear of A and earlier B calls rescues none of the six.
  Removing 49 from the candidate pool leaves no inversion or triple.
- After the first zero we ignored roles entirely. There are 21 eligible
  A fives by the competing-start and clip-end checks alone. Even
  allowing every listed five to serve as A gives only 29 passing these
  two checks. **No tie or triple** among the 29, even before requiring
  a prior. This bound applies only to this clip with fixed marks.
- Moving every timestamp by up to 1 ms leaves both starts inside row
  49. The smaller of the two margins for either start is at least
  298.387 ms. Relative errors can take away at most 2 ms. With original
  labels the closest mixed duration gap is 75.639 ms (loss at most 4).
  The smallest absolute classification margin in the [plan](../../experiments/missing-prior/plan.md)
  is 106.604 ms (loss at most 10). These are sensitivity calculations,
  not measured errors.

## Could the calculation ever find a comparison?

As an artificial control after the empty result, omit 47 or 48 alone.
Still zero. Omit both and allow synthetic B fives. Of the 100 triples,
12 need two insertions, 56 need three, and 32 still fail. For example,
in duration order 4, 55, 49 needs inserted priors before 4 and 49.
The calculation rechecks all three forecasts together because one
added start can block another forecast. Hiding later starts and pending
ends preserved the reconstructed decisions. Adding a B start exactly
at issue blocked them. These edits illustrate the rule. They supply
no evidence for deleting a real mark or for either inserted call.

The [peak check](../../experiments/may-five/plan.md) passed 31 of 130
A clicks against 3 after shifting 30 ms later. Five were near full
scale in the original windows. Only rows 34 and 59 passed on all five
clicks, both compressed, against none shifted. Row 49 passed on four.
Even the artificial comparisons cannot meet this additional check.
[Another analysis](../current/fifth-stream.md) assigned a click
to 49 when the sheet listed a third row outside 49 and 47. Loudness, clipping, missed arrivals and
echoes can affect the checks. The roles do not verify two whales,
direct paths, attachment or hearing.

## What to check next

Reannotate the overlapping starts and boundaries of **47, 48 and 49**
blind to labels and later calls. If either competing start remains
inside 49 and the five-click marks stay fixed, looking farther back
for a B five cannot reopen this comparison. A new A or changed
segmentation could change the duration ordering. A behavioral test
needs independently assigned callers, verified coverage, comparable
prior B pace and movement, and both shapes at overlapping durations
within an episode on multiple dates.

Dropping this clip or date removes the only primary crossing in the
published inventory. Other views of 20 May and the 23 May clips are
not new evidence here. No trained model, independent replication or
estimate of a response. Codex wrote the [plan](../../experiments/missing-prior/plan.md)
at `f5628d75a3`, saved the first search at `ef5798416f` and recorded
the extra checks at `da01e8a63b`. All calculations preceded the draft.
A second calculation from the same two files counted around each
middle duration, checked competing starts
directly, reconstructed minimum insertions backwards and repeated peak
counts with scalar arithmetic. Both agree. Same analyst and decoders.
