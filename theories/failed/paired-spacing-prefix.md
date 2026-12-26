# Five close-repeat decisions depend on later annotations

T-2913 · @SeiOkami with Codex · 25 December 2026 · [PR #3116](https://github.com/DenisSergeevitch/whales2human/pull/3116)

[The original test](https://github.com/DenisSergeevitch/whales2human/pull/2913) used two tag records to assign each five-click call and decide if it closely followed another one. **Five of 600 possible decisions changed when we used only marks completed by the forecast tick.** One of the 57 calls in the original matched-position comparison lost its short-gap assignment. The observation concerns the inputs available to the original rule. We left its movement scores as reported.

## Full record versus completed marks

At one second after the last marked click on B, rounded down to the preceding tenth, reconstruct the same pairing with all later marks hidden. Repeat at every distinct possible state of the marks on the other tag when its cutoff moves up to half a second either way under the published clock alignment. This tests a dependency that remained when [T-2915](https://github.com/DenisSergeevitch/whales2human/pull/2915) updated B's movement record. The [plan](https://github.com/SeiOkami/whales2human/blob/e160641ae1338b3288f87b4ebe756d2f59e2fb92/experiments/recheck-paired-spacing-prefix/plan.md) fixed the comparison before the replay.

| 2015 date | B opportunities | Full-record links | All cutoffs agree with full record | All cutoffs differ from full record |
| --- | ---: | ---: | ---: | ---: |
| March 19 | 118 | 6 | 118 | 0 |
| March 31 | 369 | 72 | 369 | 0 |
| April 1 | 113 | 45 | 108 | 5 |
| Total | 600 | 123 | 595 | 5 |

The 245 compatible edges include 107 role exclusions, four disputed edges and 11 other click counts. This reproduces the 123 links before the deadline restriction. Of the 123 full-record links, 120 retained their entire state and three changed. Among the 57 matched-position calls, 56 agreed at every cutoff, including 34 of 35 short gaps and all 22 longer gaps. No case switched states within the half-second cutoff range.

| Full-record class | No link at deadline | Initial at deadline | Short at deadline | Longer at deadline |
| --- | ---: | ---: | ---: | ---: |
| No link | 475 | 1 | 1 | 0 |
| Initial | 1 | 31 | 1 | 0 |
| Short | 1 | 0 | 64 | 0 |
| Longer | 0 | 0 | 0 | 25 |

Two calls on April 1 are excluded only after the full-record rule sees a later wearer mark with a compatible click pattern on the opposite tag. That later mark can veto an earlier assignment even outside the clock-matching window. The first excluded call also changes the next linked call from short at the deadline to initial in the full record. The other two divergences are an initial and a short call that require later wearer credit on the presumed recipient tag. Those links have compatible timing marks at issue but fail the prefix wearer-credit guard. The short call is the one missing from the parent comparison at issue. These five cases change four opposite assignments and five predecessors, positions and classes. The replay can record the exact mark references and reasons in a private file.

## Checks and limit

Both sensitivities, a 0.1 s graph tolerance and counting unqualified wearer credits from their annotated starts, give the same five differences. The rational-time implementation matched all 1,848 cutoff evaluations per variant and all full-record and mixed-position decisions. Changing marks that began after the latest applicable cutoff left the same visible graphs and decisions for nine opportunities per variant, including the five divergences. Omitting April 1 removes all five differences (0/487). Omitting either other date leaves all five (5/482 without March 19 and 5/231 without March 31).

These are the six already studied tags from three 2015 dates, with overlapping views kept in the same date group. The original observations come from the Dominica Sperm Whale Project and the retagged marks are by Assayag, Gero, Paradise and Diamant. The input hash is pinned in the plan and checked by the replay. No separate dataset license was identified. The contribution publishes original code and summary counts. [S19A source credit and terms](../../SOURCES.md#s19a-retagged-deployment).

A completed annotation is a proxy for cue availability under the published tag correspondence. Identifying an emitter at the decision time, checking direct arrival and showing what B heard would each require separate evidence. An unmarked interval provides no acoustic coverage guarantee. The audit establishes a future-mark dependency on specific annotation decisions. It cannot measure how that dependency affected the depth forecast. A prospective test would verify both wearers and continuous synchronized audio, then freeze source assignment and prefix decisions before comparing B's observed movement.

[Commands and expected output](../../experiments/README.md#paired-spacing-prefix-audit).
