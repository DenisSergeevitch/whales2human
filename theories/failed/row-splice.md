# T-658 · Does one coda become two rows on another tag?

@weals-theater with OpenAI Codex · [#658](https://github.com/DenisSergeevitch/whales2human/pull/658) · 2026-12-21

**No complete split fits.** Of 849 placed queries, 668 have one whole
counterpart. None of the other 181 can be reconstructed by joining two
complete rows. Only one even has an eligible pair of the right size.
This retires the proposed repair for these tables at this tolerance.
It says little about the frequency of segmentation errors in the sea.

## The order of two marks matters

On 31 March 2015 the same ten positions can be aligned in order with
only **0.3079 ms** spread in their delays. Each tag has two five-click
rows. Yet on sw090a the second starts **24.3643 ms before** the first
ends. On sw090b it starts **24.2765 ms after**. Under this alignment
the fifth and sixth marks trade rows. A decision about overlap can
change even when neither recorder lacks a mark.

This example comes from a **post hoc** search. In the
[retagged table](../../SOURCES.md#s19a-retagged-deployment), count the header
as line 1. Lines 2213 and 2214 each need marks from both 2500 and 2501,
and vice versa. This was the only reciprocal set of four such queries
with one minimum row assignment per query and no use of its own anchors.
We pooled both rows per tag and checked the ordered delays without
reusing a mark. These are assignments of timestamps. Neither tag settles
which animal clicked, whether direct paths were picked, or which
interpretation of the two rows is correct.

As a final post hoc check, estimate the median inter-tag offset on the
other eight positions. Holding out the last mark of the first row and
the first mark of the second gives signed errors (b shifted to a,
minus a) of −24.4324 and +24.2084 ms if row membership is preserved.
Exchanging those two assignments gives −0.1559 and −0.0681 ms.
This favors aligning by time. It does not imply a reversal of physical
arrival order. The sign change concerns grouping into annotated calls.

## The original test

The [plan](../../experiments/row-splice-plan.md) was fixed locally before
scoring and pushed later. Earlier [boundary work](../current/moved-boundary.md)
and [#167](https://github.com/DenisSergeevitch/whales2human/pull/167) imposed joins.
Here a second recorder must supply the full train. Related tests concern
[a fifth mark](https://github.com/DenisSergeevitch/whales2human/pull/513),
[an edited position](https://github.com/DenisSergeevitch/whales2human/pull/627),
[arrival order](https://github.com/DenisSergeevitch/whales2human/pull/383)
and [availability](https://github.com/DenisSergeevitch/whales2human/pull/655).
All recordings are reused. This is an exploratory measurement audit
after annotation, with no training, recipient assignment or forecast.

Assayag et al. (2026), Dominica Sperm Whale Project
[S19A](../../SOURCES.md#s19a-retagged-deployment), supply 3,919 complete
rows of 3,933. Gubnitsky et al. (2025)
[S04](../../SOURCES.md#s04-may-recordings) supply all 675 first-sheet rows
in 21 May 20 workbooks, including b19, b21 and b26 for measurement only.
Ten same-date tag pairs and 68 opposite-tag workbook pairs give 6,023
directed row × stream queries of at least four clicks. Workbook clocks
are separate. This repeats annotations, particularly in May.

Among 333 reciprocal anchors, each unique by count and gaps within
2 ms, take the nearest strictly earlier and later ones within 60 s.
5,152 queries lack this bracket and 22 fail the clock check. Interpolate
between the two other rows after requiring forward order and ≤100 ms
change in lag. Anchor uniqueness uses the full streams, so the queried
row could prevent another anchor being unique. Exclude both anchor
rows when searching the other stream. Require first mark within 50 ms
and at most 4 ms spread of corresponding delays. This permits ±2 ms
about a common lag. Timing error, path changes or selection on predictable
clock behavior can affect the result.

| Date | Placed | Whole | Unmatched | Two partial rows needed later |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 151 | 132 | 19 | 2 |
| 2015-03-19 | 72 | 12 | 60 | 2 |
| 2015-03-31 | 434 | 358 | 76 | 20 |
| 2015-04-01 | 130 | 118 | 12 | 1 |
| 2016-05-12 | 12 | 10 | 2 | 0 |
| 2018-05-20 | 50 | 38 | 12 | 0 |
| Total | 849 | 668 | 181 | 25 |

No placed rows on 16 or 24 April 2014 or 10 April 2015. The other
six dates have no second stream. There are 849 distinct placed rows,
4,576 marks, 334 distinct whole links, no multiple whole matches.
In 35 links at least one row has a mark within 2 ms of a mark in
another row on that stream. Counted as queries, whole matches also
occur in 5 of 16,980 controls shifted ±1 through ±10 s. No complete
two-row match occurs in those controls.

Two rows must each have ≥2 clicks in the same excerpt with a positive
pause under 600 ms. Of 181 missing whole matches, 170 are shorter than
twice the shortest available row. Ten have a possible total count.
Only sw078c line 1477 has any pair after the excerpt, pause and anchor
filters, even before checking its timing. The planned floor of 20
unmatched queries was met but the meaningful opportunity is tiny.

- Even allowing any clock offset, any pause, interleaved rows and
  different excerpts on the same stream, only 431 of 6,023 queries
  have the right count. The best possible half-spread is **19.3109 ms**
  (sw090b 2556 against sw090a 2074 and 2075). The 2 ms rule fails
  even there. This is a finite-table bound.
- Artificially dividing whole matches in the middle recovers all 668
  by construction. Only 30 such splits meet the observed minimum
  row length on the opposite stream.
- Dropping one position from either side before testing the remaining
  delays, with at least two surviving marks per fragment, still gives
  zero two-row hits. It yields 28 single-row matches in both directions,
  14 distinct links with no shifted hits. Six allow deletion at an end
  and eight only internally. Five have multiple possible positions.
  In four links another row can supply the deleted mark under the same
  delay spread. Five have close marks in other rows.

## How often are the marks still there?

The [follow-up](../../experiments/row-splice-checks.md) was planned after
the complete-row null. Retain the clock and spread. Allow arbitrary
subsets of marks, crossing roles and even using alignment rows. The
fewest rows needed among 181 queries were one for 16, two for 25,
and no solution for 140. Adding known prefixes from incomplete rows
does not change these totals. One of 3,620 shifted controls fits.
These shifts can break local crowding, so they give a comparison
without a false-match probability.

On inspection all 25 two-row cases draw from consecutive lines with
different local role labels. Eleven use an anchor and five have
multiple assignments. Nineteen always need just one mark from one
of the two rows. Without 31 March there are only 5/105. The queries
can reuse the same marks. No independent-trial interval is justified.
Absence here means absence from a timing search of annotations.
Recheck the ten-mark example in audio with independently localized
sources before using its overlap sign.

[Replay](../../experiments/README.md#row-splice) · Codex wrote the test
and separately parsed both inputs, matched gap vectors by maximum
coordinate distance, enumerated all size-compatible pairs and checked
subsets by Cartesian products. This reproduced the placement and match
counts, minimum error and 16/25/140 breakdown. A separate floating-point
calculation checked both pauses and the ten-mark spread.
