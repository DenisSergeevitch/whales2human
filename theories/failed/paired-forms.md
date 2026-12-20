# F06 · Do two voices that start close together converge on the split-five form?

**On the six later Dominica dates they did not.** Two local roles that started a call within
250 ms of each other were both using the split-five form on **4 of 79** close pairs, against
**4 of 99** pairs that started 250–1,500 ms apart. The eligibility rule of
[W03](../../discoveries/paired-starts.md) cannot be repeated on those dates at all: its
regular-opening requirement is met by 6 of 810 calls, which leaves **0 opportunities**.

This leaves the general reading of W03's "two voices change together" unestablished: it holds on
the development recordings, where it rests on two deployments, and not on the six later dates.
W03's three examples and their timing bound are not overturned.

## What was tested

[W03](../../discoveries/paired-starts.md) selected 19 pairs, each between two roles whose
previous calls opened with five regular clicks, and found that the 4 pairs starting within
250 ms both changed to split fives on 3 occasions, against 0 of the other 15. The
[plan](../../experiments/paired-forms-plan.md) asked whether the same convergence appears
without that eligibility condition, on dates W03 never used. The definitions of split five,
regular opening and an eligible pair are W03's, unchanged.

- **Unit.** An eligible pair: two adjacent call starts in one recording segment, from
  different roles, at most 1.5 s apart, with both roles active in the previous 16 s.
- **Exposure.** Close is a lag of at most 250 ms; far is above 250 ms.
- **Primary outcome.** Both new calls are split fives.
- **Null.** The outcome sequence is rotated cyclically against the close/far sequence inside
  each segment, 20,000 draws, one-sided tail.

## What the two samples contain

| Sample | Calls | Regular openings | Split fives | Eligible pairs | Segments | Tags | Days | Exchanges | Close | Far |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Six later dates (test, scored once) | 810 | 6 | 136 | 178 | 33 | 9 | 6 | 41 | 79 | 99 |
| Seven development dates (exploratory) | 3,030 | 179 | 405 | 692 | 74 | 11 | 7 | 267 | 229 | 463 |

Pairs are after removing duplicate views of one exchange on two tags of the same day (6 later,
19 development) and zero-lag adjacencies (3 later, 4 development). An exchange is a run of
pairs in one segment between the same two roles, less than 16 s apart.

## Results

| Contrast | Later dates | Tail | Development dates | Tail |
| --- | --- | ---: | --- | ---: |
| **Both new calls are split fives** | 4/79 (5.1%) vs 4/99 (4.0%), +1.0 pp | 0.546 | 24/229 (10.5%) vs 17/463 (3.7%), +6.8 pp | 0.007 |
| Later voice is a split five | 23/79 (29.1%) vs 17/99 (17.2%), +11.9 pp | 0.095 | 51/229 (22.3%) vs 66/463 (14.3%), +8.0 pp | 0.005 |
| Later voice's previous call was not a split five | 9/61 (14.8%) vs 3/81 (3.7%), +11.1 pp | 0.018 | 15/183 (8.2%) vs 22/393 (5.6%), +2.6 pp | 0.075 |
| Later voice's previous call was a split five | 14/18 (77.8%) vs 14/18 (77.8%), 0.0 pp | 0.544 | 36/46 (78.3%) vs 44/70 (62.9%), +15.4 pp | 0.107 |
| Neither previous call was a split five | 0/49 vs 0/64 | 1.000 | 3/154 vs 1/345 | 0.059 |
| Boundary at 300 ms | 4/87 (4.6%) vs 4/91 (4.4%), +0.2 pp | 0.685 | 27/280 (9.6%) vs 14/412 (3.4%), +6.2 pp | 0.007 |
| Without near-identical or very short-lag pairs | 0/52 vs 3/71 (4.2%), −4.2 pp | 1.000 | 19/204 (9.3%) vs 17/452 (3.8%), +5.6 pp | 0.016 |
| Strict W03 rule | 0 opportunities | | 13 opportunities | |

"Tail" is the rotation tail for that row's own sample and block. On the later dates the
primary result is **not supported**: the difference is +1.0 pp with a tail of 0.546, above
the 0.5 line set in the plan. The 95% interval from resampling whole deployment days is
−5.0 to +5.4 pp, and a plain two-proportion interval is −5.2 to +7.2 pp; leaving each day
out in turn gives −1.3 to +2.1 pp. The later dates therefore cannot confirm the
development-date size (+6.8 pp): it sits at the edge of both intervals. The rate is far below
the 3 of 4 in W03's selected pairs.

By deployment day, close against far, both split five:

| Day (tags) | Later dates | Development dates |
| --- | --- | --- |
| sw15_061 (sw061b) | — | 17/110 vs 14/246 |
| sw15_078 (sw078a, sw078c) | — | 1/14 vs 3/37 |
| sw15_085 (sw085a) | — | 6/40 vs 0/83 |
| sw15_090 (sw090a, sw090b) | — | 0/46 vs 0/54 |
| sw14_106 (sw106a, sw106b) | — | 0/16 vs 0/27 |
| sw14_114 (sw114b) | — | 0/0 vs 0/8 |
| sw14_119 (sw119a, sw119b) | — | 0/3 vs 0/8 |
| sw15_091 (sw091a, sw091b) | 0/22 vs 0/32 | — |
| sw15_097 (sw097a) | 0/4 vs 0/6 | — |
| sw15_100 (sw100a, sw100b) | 2/19 vs 3/35 | — |
| sw16_115 (sw115b) | 0/5 vs 0/2 | — |
| sw16_133 (sw133a, sw133b) | 2/25 vs 0/19 | — |
| sw16_134 (sw134a) | 0/4 vs 1/5 | — |

The development contrast rests on two of seven days. On the later dates the 8 pairs with two
split fives come from 5 exchanges on 3 tags.

## Why the development dates and the later dates differ

On the development dates the extra both-split pairs are mostly **continuations**: the later
voice's own previous call was already a split five (36 of 46 close pairs, against 44 of 70
far pairs). When neither role's previous call was a split five, "both changed" happened on
3 of 154 close pairs and 1 of 345 far pairs on the development dates, and on **0 of 113**
pairs on the later dates. W03's three examples belong to that rare group. The development
contrast is also fragile at the day level: a plain two-proportion interval is +2.5 to
+11.1 pp, but resampling whole days gives −1.2 to +11.3 pp.

## The one secondary contrast that was positive

A voice whose own previous call was **not** a split five used one more often when it started
within 250 ms of another voice's start: 9 of 61 against 3 of 81 on the later dates (tail
0.018) and 15 of 183 against 22 of 393 on the development dates (tail 0.075). The 9 close
cases come from 9 different segments on 6 tags and 4 days, so they are not one bout. In
7 of the 9, the earlier voice's new call was not a split five, so this is not the later
voice copying the form of the call just before it.

This does not change the verdict, for three reasons. It is one of eight secondary tests
and would not survive a correction for them. A separate permutation null gives 0.030 to
0.033 rather than 0.018. And a shared bout is not excluded: closeness marks a tight exchange,
and a tight exchange may be one in which split fives are the usual form. A forecast made
before the second voice enters would settle it; that is still [T02](../current/shared-rhythm.md).

Exact tests on the same counts, with the six duplicate views kept, give p = 0.030 here
(9/63 against 3/85), p = 0.037 when the earlier voice's previous call was also not a split
five (7/51 against 2/68), p = 0.28 on the development dates, and p = 0.029 with both samples
pooled (24/254 against 25/489). In 6 of the 9 close cases the earlier voice's call opened
fast, with its fifth click under half a second after the first; the close/far contrast is
there with and without those calls.

## Checks added after scoring

These were not in the plan. They ask whether the null on the later dates depends on the
eligibility rule or on the split-five definition. They keep the six duplicate views, so the
counts are 81 close and 103 far.

| Check | Later dates | Development dates |
| --- | --- | --- |
| Both split five, as planned | 4/81 vs 4/103 | 24/237 vs 17/474 |
| No condition on the previous calls | 4/97 vs 4/127 | 28/286 vs 19/598 |
| Previous call within 60 s, end condition dropped | 4/82 vs 4/107 | 24/253 vs 17/516 |
| Same click count in both calls | 61/81 (75.3%) vs 79/103 (76.7%) | 146/237 (61.6%) vs 290/474 (61.2%) |
| Gaps agree within 20 ms, any form | 22/81 (27.2%) vs 28/103 (27.2%) | 7/237 (3.0%) vs 11/474 (2.3%) |

On the later dates close pairs are no more alike by any of the three measures. On the
development dates the extra split-five pairs belong to that one category; click counts and
gaps are no more alike in close pairs there either. Without the two deployments sw061b and
sw085a the development contrast is 1/87 against 3/145.

## The timing bound on the later dates

On the later dates 3 of the 4 close pairs with two split fives had the later start before the
earlier voice's second click (−138, −103 and −137 ms; the fourth was +18 ms). That repeats
the order of events W03 reported, but all 4 pairs have gaps agreeing within 10 to 20 ms
between the two calls. That is what two whales producing the same coda at the same tempo
would look like, and also what one call annotated under two roles would look like. The
annotation table cannot separate the two. Removing pairs whose gaps agree within 20 ms, or
whose lag is under 20 ms, leaves 0 of 52 close pairs against 3 of 71 far pairs.

## How it was checked

- The [replay](../../experiments/paired_forms.py) reproduces the 13 Dominica rows of the
  published W03 table under the strict rule before it scores anything else.
- A [second implementation](../../experiments/paired_forms_recount.py), written separately,
  returns the same 178 pairs, the same 4/79 and 4/99, the same 9/61 and 3/81, and the same
  eight decisive row pairs. Its within-segment permutation null gives 0.53 to 0.55 for the
  primary outcome and 0.030 to 0.033 for the secondary contrast.
- The eight pairs with two split fives on the later dates were read from the source rows
  ([derived table](../../experiments/paired-forms.csv)).

## Limits

- The six later dates are not new field observations. [F04](dive-state.md) scored the
  caller's dive state on them; this is the first scoring of adjacent-start pairs there, with
  every threshold fixed beforehand. The dialogue file carries no date column, so those days
  are named by their deployment number.
- Role labels are local to a deployment and may pool animals. A tag hearing a call does not
  show that its wearer heard it.
- The dialogue table is a partial annotation. An empty interval is not silence, so the
  "far" group is a comparison with later annotated starts, not with silence.
- No movement is involved. This says nothing about [T01](../current/dive-intention.md).

## What would move this on

- Dates where regular openings are common, so that W03's own rule has opportunities to
  score.
- Audio for the near-identical close pairs, to separate two voices from one call annotated
  twice.
- A forecast made before the second voice enters, which is the question [T02](../current/shared-rhythm.md)
  keeps open.

[Plan](../../experiments/paired-forms-plan.md) · [Replay and expected output](../../experiments/README.md#paired-forms) · [Sources](../../SOURCES.md#s01-dominica-dialogues) · [Log](../../LOG.md)
