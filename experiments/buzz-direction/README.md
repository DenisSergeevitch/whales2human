# T-368 · Eligibility and development scores

[Replay commands](../README.md#feeding-buzzes-after-a-gap) · [Plan](plan.md)
· [Decisions](decisions.md) · [Findings and counterexamples](../../theories/failed/buzz-direction.md)

## Which minutes qualified?

Count each possible B minute once, screening left to right. The dates
are UTC starts of overlap. Groups include overnight data and both
directions. Missing histories include record edges, nonbaseline minutes
and missing measurements. B must have five complete minutes of history,
a depth of at least 20 m and no marked start in the last three minutes.
Use the latest complete A minute ending at least 30 s earlier and
four preceding minutes. Require a marked A start in at least one of
the two just before the cue. Do not search back if this fails.

| Group and first date | All B | B history failed | Shallow B | Recent B start | A coverage failed | No recent A start | B outside baseline | Unknown B target | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199a/b/c · 2005-07-18 | 3,110 | 498 | 878 | 726 | 71 | 576 | 0 | 0 | 361 |
| 182a/b · 2017-07-01 | 1,951 | 1,241 | 300 | 182 | 1 | 178 | 0 | 0 | 49 |
| 186a/b · 2017-07-05 | 1,834 | 762 | 203 | 337 | 295 | 153 | 0 | 0 | 84 |
| 241a/b · 2019-08-29 | 2,660 | 621 | 673 | 893 | 21 | 283 | 0 | 0 | 169 |
| 244a/245a · 2019-09-02 | 2,848 | 528 | 693 | 846 | 524 | 172 | 1 | 0 | 84 |
| 255b/c · 2019-09-12 | 1,551 | 245 | 358 | 477 | 158 | 179 | 0 | 0 | 134 |
| 259a/b · 2019-09-16 | 1,715 | 379 | 313 | 677 | 253 | 69 | 0 | 0 | 24 |

Before screening, 486 early and 213 later minutes had unknown buzz
marks. None reached the last exclusion. Never fill gaps with zeros. In 199 there were 406 A
candidates. Choose the most recent, then tag name, ignoring the cue's
value. Discard 45 extra candidates. The 361 decisions use 312 distinct
A minutes. In 2019 all 411 decisions have distinct A and B minutes
within their respective roles. Successive histories overlap.

Use `Session == "Baseline"` in [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and the authors' `fitBool_baseline`
in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
This second mask can include time after exposure (Table 3). Restricting
to the initial baseline run on both tags leaves 39, 64, 134 and 24
decisions with savings +.018581, −.010580, −.002188 and +.044367.
This is a sensitivity check on the original predictions.

## Expected scores

Hold out one earlier group at a time for development. Fit on all
494 earlier decisions for 2019. Loss is in nats per decision, averaged
equally over groups within each phase.

| Earlier test | B starts with / without extra A start | B alone | Both histories | With cue | Helped / tied / hurt |
| --- | --- | ---: | ---: | ---: | ---: |
| 199 | 17/193 vs 11/168 | .289848 | .282607 | .281056 | 174 / 0 / 187 |
| 182 | 1/9 vs 9/40 | .580493 | .568795 | .575751 | 32 / 0 / 17 |
| 186 | 3/51 vs 3/33 | .297814 | .314123 | .315415 | 33 / 0 / 51 |

Development gave 44/494 returns, .388508 → .390741, with 819/999
shifts doing at least as well. In 13 cases the oldest minute of B's
gap included ongoing buzz time. Removing them leaves each sign intact.
This duration field is unavailable in S160W.

Expect 51/411 returns in [2019](../../theories/failed/buzz-direction.md#the-four-test-pairs),
.412978 → .402993 and 21/999 shifts matching or beating the observed
saving. One pair improved, three required. Final line `RETIRE`.
