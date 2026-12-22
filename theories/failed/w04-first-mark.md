# T03 · A missing first click can create the W04 opening

Deleting the first click of each eligible Pacific coda created **three** new
[W04](../../discoveries/fourth-click.md) sharp openings. Two still reached
seven visible clicks, and neither could find a mild comparison from the same
date. These source rows cannot supply a new matched W04 success via a single
first-click omission, even when the other rows can independently be read
intact or with their own first click omitted.

2026-12-22 · exploratory · @SeiOkami with OpenAI Codex ·
[#1463](https://github.com/DenisSergeevitch/whales2human/pull/1463) ·
[plan](../../experiments/w04-first-mark/plan.md) frozen in
`3419619b88793333249a130f4bf6d1e60471d2d3` ·
[replay](../../experiments/README.md#w04-with-one-endpoint-missing)

## Paired replay

Hersh et al. and the Pacific recording and archive teams provided
[S02 v2](../../SOURCES.md#s02-pacific-codas). Of 24,237 rows, 37 had uncertain
dates and 7,546 had fewer than five marked clicks. The 16,654 paired rows had
109,080 marks on 233 dates. Five original marks were needed to leave at least
four after either deletion. No eligible interval vector was invalid. Dates
may share whales and recording or annotation practices.

Apply the original W04 gate at visible click four and predict whether the
same row reaches click seven. Compare sharp openings with up to three
same-date mild openings whose first two gaps each agree within a factor
of 1.15. Right deletion preserves the opening and can affect only the
seven-click outcome. Left deletion also moves the opening forward one click.

| Reading | Sharp | Mild | Outside gate | Matched | Matched hits | Peer expectation | Equal-date excess per matched case |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Intact | 11 | 17 | 16,626 | 6 | 4 | 5 | −0.20 |
| Delete last | 11 | 17 | 16,626 | 6 | 2 | 4 | −0.30 |
| Delete first | 3 | 13 | 16,638 | 0 | — | — | — |

All three shifted cases also lacked a match with intact mild openings
scored at their shortened lengths. Left deletion took all 11 sharp and 17
mild intact openings out of the gate. The intact third gap was below 160 ms
and would have to be at least 220 ms in its new position. All 3 sharp and 13
mild shifted openings entered from outside the intact gate.

The two newly sharp sevens contribute at most two successes before requiring
a match. The paired intact excess was −1, so the primary cohort has no
positive excess to explain. Dropping one date put bound minus intact excess
between +2 and +3. The intact equal-date excess ranged from −0.25 to 0.
The right-deletion range was −0.375 to −0.125. The largest donor date,
2000-04-09 (1,941 rows), had no sharp case in any reading.

| Scored date | Matched | Intact observed | Intact expected | Right observed | Right expected |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1987-04-18 | 1 | 1 | 1 | 0 | 1 |
| 2000-06-09 | 1 | 1 | 1 | 1 | 1 |
| 2000-11-07 | 1 | 0 | 1 | 0 | 0 |
| 2013-02-18 | 2 | 2 | 2 | 1 | 2 |
| 2014-01-18 | 1 | 0 | 0 | 0 | 0 |

Intact sharp misses are rows 15069 and 3088. Right deletion adds misses at
8299 and 3519. Intact and right unmatched sharp cases are 3057, 6870, 8593,
21980 and 21987. Row identifiers count the source header as row one.
The scorer can export full date and case tables with selected peers.

## Post hoc check with four-click peers restored

The [follow-up](../../experiments/w04-first-mark/mixed-plan.md) was frozen
after the primary replay and before scoring the larger comparison. Restoring
four-click rows recovered the published Pacific launch result of 24 sharp
openings and **5/19 matched successes against 4 expected**. The larger pool
restores short sharp cases and supplies short mild peers.

For each new sharp call, try every same-date mild candidate either intact or
left-deleted. This union covers every peer possible under any mixture of
the two readings. For each candidate take the worse of its two gap ratios.
The nearest joint ratio is the smallest such value. Eligibility requires
both ratios at most 1.15.

| New sharp row | Date | Reached seven | Mild rows before gap screen | Nearest joint ratio | Qualified mild rows |
| --- | --- | --- | ---: | ---: | ---: |
| 4721 | 1985-03-31 | Yes | 0 | — | 0 |
| 1551 | 2013-02-14 | No | 9 | 1.209 | 0 |
| 3453 | 2013-02-18 | Yes | 2 | 1.400 | 0 |

An independent program reads the source by column position, uses exact
rational threshold comparisons, rebuilds all paired case and peer decisions,
and independently finds no qualifying mild peers for these new cases.

S02 supplies marked intervals. Caller identity, continuous coverage, receiver
behavior and true omission rates are unresolved. Selective loss can change
which original sharp rows or mild peers enter the comparison. Other boundary
errors remain possible. The next test is blinded repeat marking of continuous
audio before scoring W04, with uncertain starts preserved.
