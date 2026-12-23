# Does the other role pick up the change on return one, two or three?

**No reliable delay emerged.** There was one first match on return
one, two on return two and none on return three. Just five of 17
changes had three usable returns. Two apparent matches on the third
return were repetitions of earlier matches.

@Nafarion with OpenAI Codex · exploratory [#1224](https://github.com/DenisSergeevitch/whales2human/pull/1224)
· [Plan](lead-plan.md) frozen at `90ac22b61` · [Replay](../README.md#onset-order-at-click-four).
The [previous analysis](phrase.md) exposed these encounters.
Unlike [#1216](https://github.com/DenisSergeevitch/whales2human/pull/1216),
which compares the directions of first-gap changes, this follows the
same four-gap pattern across three subsequent starts. No model fitting.

## Start the clock before the answer

On the [seven development dates](plan.md#clock-and-split) in Sharma
et al. [S01](../../SOURCES.md#s01-dominica-dialogues), call the latest
starter A and the most recent other local role B. At A's fifth mark,
require both previous openings complete before A started, each start
within 16 seconds before A. Reject ambiguous starts and a mark within
2 ms of another row at any of these 15 clicks through issue. Hiding
all later marks reproduced selection. No later B activity is required.

The previous A and B openings must agree. The new A must differ from
both. Agreement requires the larger of each corresponding gap pair
to be at most 1.20 times the smaller for **all four** gaps. This
measures tempo as well as shape. Longer series contribute their first
five clicks. Freeze both templates. Take B's next start within eight
seconds of issue, then within eight seconds of its preceding start,
always in the same REC. Stop at the first unknown. Screen outcomes
against all other marks within 2 ms. Extra A starts do not reset time.

| B return | Usable | New A only | Old B only | Both | Neither | First A-only match / still observable without a prior hit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 10 | 1 | 3 | 0 | 6 | 1/10 |
| 2 | 8 | 2 | 2 | 1 | 3 | 2/7 |
| 3 | 5 | 2 | 2 | 1 | 0 | 0/2 |

Of 2,490 candidate rows, the [original screen](advance.py) excluded
292 short, 528 with newer or tied starts, 476 without unique B,
228 incomplete B and 135 conflicts. Then 127 lacked usable prior A,
267 overlapped A's start and 17 had prior A conflicts. Of 420 clean
histories, 318 had different priors and 85 lacked a clear change.
The remaining 17 span nine excerpts. Seven traces stopped for missing
starts, three for contested marks and two for short series. Three
hits, two complete misses and 12 unresolved give bounds of **3–15
out of 17**. Missing starts cannot establish silence.

## Five complete traces

CSV row numbers include the header. A and B mean matches only to that
template, X to both and a dot to neither. Delays run from the fifth
mark to the first matching B start. The last column audits intervening
A starts after scoring.

| Date in 2015 | REC | A row | B rows | Code | First match | Extra A rows before match |
| --- | --- | ---: | --- | --- | ---: | --- |
| March 2 | sw061b003 | 524 | 526, 529, 531 | A.A | 7.663 s | 525 |
| March 2 | sw061b003 | 721 | 722, 723, 724 | BBB | — | — |
| March 2 | sw061b003 | 1215 | 1216, 1217, 1218 | .AX | 5.367 s | none |
| March 2 | sw061b004 | 1255 | 1256, 1258, 1261 | BBB | — | — |
| March 19 | sw078a001_848 | 1318 | 1320, 1322, 1324 | .AA | 9.872 s | 1319, 1321 |

The clearest delayed example is 1215. A's first gap went from about
97 to 123 ms. B's prior gap was 96 ms, then 71, then 125. All four
gaps matched A alone on B's second opening. Yet B's first series
started just 175 ms after A5. The other second-return hit had two
additional A starts. No uniquely timed stimulus can be identified.
March 2 supplied 12 decisions, March 19 two, March 26 two and March
31 one. See the replay for all stopped rows.

## Does copying outperform repetition?

On complete triples, three had any A-only match and two had any B-only
match. Giving dates equal weight yields 75% vs 25% because March 2
split 2–2 and March 19 supplied one A win. Removing March 19 or
dropping the two dates sharing a wearer (078a, 085a) leaves a tie.
Removing March 2 leaves one observation.

Rotating A templates within REC and ordered roles gives **68.75%**
against 75% observed. Only 524 and 721 could exchange templates.
All other blocks reproduce themselves. Averaging all offsets including
zero gives each template equal weight at each position. This is a weak
control for shared activity. With five complete triples on two dates,
two movable and three hits, the sample misses all four minimums
(30 triples, three dates, 15 movable triples and five hits). No lag or direction claim passes the plan.

* Requiring 250 ms lead removes 1215 and gives 66.67%, 33.33% and
  58.33% for A, B and rotation. Greedy nonoverlap and either ±2 ms
  non-role-1 shift preserve the original three scores. The negative
  shift adds one observable first and one second return.
* Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
  has no eligible change among 134 rows on 103a. The seven alternate
  annotations give 18 decisions, 15 after the [incomplete excerpt
  exclusions](phrase.md). Both retain the five codes and primary scores.
  These Dominica Sperm Whale Project views reuse recordings. REC labels
  can be coarser in S19A. No pooling or independent confirmation.

## Why the earlier 14 can mislead

The [14 one-sided breaks](phrase.md) were 14 distinct pairs but only
12 changed rows. Row 1784 appeared three times. For only two of the
14 pairs did the retained B row start after A5. At the later fifth
mark two distinct changes (1784 and 1917) already had newer starts.
In both examples the other role had begun the new pattern before A5.

Keep the earliest pair per changed row and B role, then remove stale
pairs. Ten remain. Two matched A alone on the first subsequent return,
zero first matched on the second or third. Four complete misses and
four unresolved give bounds of 2–6/10. Only two of the ten changed
between named forms (regular and split). One had no usable return.

The other shows why the clock matters. On March 19, row 1297 changed
to split. Row 1298 started **16 ms** after A5 and stayed regular.
A repeated at 1299. B switched at 1300, **7.232 s** after A5.
This is return two from A5, return one if we first wait to see B stay
regular. It is the only forward named switch opportunity. Its prior
regular openings fail the four-gap tolerance, so it contributes no
extra primary hit. The named test and the retrospective trace overlap.

A separate SQLite reconstruction from decimal CSV fields recovered
all 420 histories, the 17 decisions, target sequences, rotation cases
and historical traces. The annotations cannot separate echoes, missed
starts, shared context, movement or travel times. Roles are local and
may change identity. A recorder's fifth arrival cannot date hearing
by another whale. Seek new independently localized pairs with complete
follow-up and enough changes **without intervening A starts** to separate
a delayed match from a response to repetition.
