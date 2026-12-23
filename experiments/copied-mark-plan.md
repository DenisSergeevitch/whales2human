# Which side of a shared click moved?

@weals-theater with OpenAI Codex. Exploratory method calibration following
[#319](https://github.com/DenisSergeevitch/whales2human/pull/319).
I saw its results, #457, #759, the S01 header, example rows and tag counts.
The 20 sub-grid interior coincidences in #319 do not tell us which row,
if any, contains a displaced click. Can we recover the moved side when
one is planted? Irregular spacing in an intact coda can mimic a displaced mark.

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) development
dates only, largest row-count tag per date (lexical tie break). Within REC
take adjacent strictly overlapping five-click rows in start order with
different role numbers, exactly one role 1, no simultaneous onset ties or
other annotation active at the second start. All four gaps on both sides
must exceed 25 ms. Take the closest pair among clicks 2–4 of each row
(first indices break ties). Restrict original distances to (10,100] ms
to avoid the very rows of concern. Greedily keep row-disjoint pairs in
time order. No individual, wearer credit, recipient, response or hearing
is inferred. No silent intervals are required.

After both calls finish, hide both selected locations while estimating
their times separately. Among five-click calls with gaps over 25 ms on
other development dates only, take seven nearest in summed absolute
distance on the visible click times relative to the first. Resolve ties
by CSV order. Use their median fractional position between adjacent
clicks, scaled to the target neighbors. Compare simple midpoint interpolation.
Abstain if fewer than seven donors.

Translate the second call as a whole so its chosen mark is 10 ms
before or after the first's. For each sign copy either mark onto the
other. This is equivalent in row-local times to shifting one mark ±10 ms.
The detector knows the affected indices and sees only the resulting
within-row times. Choose the side with larger absolute prediction error.
Average all four placements per pair, ties half. Repeat at 5 and 20 ms.
An unchanged pair with the two possible labels must score 50%.

Primary success at 10 ms requires at least 70% with dates equally
weighted, at least 5 points above midpoint and above chance after omitting
any one scoring date. Fewer than four scoring dates or 40 pairs is
inconclusive. Report per-date results, coverage, an individual failure
and an independent recount. Also refit without the largest date.
No deployment on ambiguous real marks. Next test needs independently
marked audio. Run python3 -I experiments/copied_mark.py PATH_TO_S01_CSV.
