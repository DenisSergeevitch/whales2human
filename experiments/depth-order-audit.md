# T01 · Recording and clock audit

This supplements the [original plan](depth-order-plan.md) after the
first scores were known. The repository added two audit guides while
the contribution was being prepared. The following checks are **post hoc**.
Keep the original score, verdict and every exclusion. @venglov with
OpenAI Codex, 2026-12-22.

## Views and splits

As in the [overlap ledger](../SOURCES.md#which-recordings-overlap),
columns refer to [S19A](../SOURCES.md#s19a-retagged-deployment) at
`aab40e2`, [S01](../SOURCES.md#s01-dominica-dialogues) at `7228c8e`
and [S06](../SOURCES.md#s06-depth-and-posture) v2. Each cell inherits
the [digest](inputs.sha256) for the named table or tag. S19A and S01
share recordings and can disagree about boundaries. The columns give
numbers of starts and their first–last span in tag seconds (rounded to
0.1 s, common endpoints at that precision). These are partial marks.
The last sensor column gives the exclusive end after buffering, from
tick zero in seconds. Each date is one group of potentially overlapping
encounters. All its views, gaps and excerpts stay together. No incomplete
calendar dates or known midnight splits among these deployments.

| Date | Tag | S19A | S01 | Mark span | S06 until | Use |
| --- | --- | ---: | ---: | --- | ---: | --- |
| 2014-04-16 | 106a | 105 | 107 | 10000.4–31397.0 | 30625 | Fold 1 |
| 2014-04-16 | 106b | 68 | 68 | 26934.4–27710.6 | — | 1 audit |
| 2014-04-24 | 114a | 1 | 1 | 24044.3 | — | 2 audit |
| 2014-04-24 | 114b | 50 | 50 | 3535.6–21878.8 | 23360 | Fold 2 |
| 2014-04-29 | 119a | 95 | 95 | 1975.9–4506.4 | 33440 | Fold 3 |
| 2014-04-29 | 119b | 94 | 94 | 105.8–2636.3 | — | 3 audit |
| 2015-03-02 | 061b | 1270 | 1284 | 126.0–25087.0 | 26800 | Fold 4 |
| 2015-03-19 | 078a | 182 | 185 | 408.5–9476.3 | 35570 | Fold 5 |
| 2015-03-19 | 078b | 14 | 20 | 1939.8–13222.9 | — | 5 audit |
| 2015-03-19 | 078c | 58 | 59 | 697.2–21326.7 | — | 5 audit |
| 2015-03-26 | 085a | 427 | 436 | 53.7–22550.7 | 34230 | Fold 5 |
| 2015-03-31 | 090a | 333 | 334 | 607.2–33734.4 | 39735.8 | Fold 6 |
| 2015-03-31 | 090b | 295 | 297 | 3273.0–32284.7 | — | 6 audit |
| 2016-04-12 | 103a | 134 | — | 3266.4–21827.3 | 44635.2 | Separate, spent |

The S01 counts on secondary views describe inventory only. S19A supplies
the counterpart screen. No extra outcome is scored there. Fold 5 binds
a returning primary wearer. Unit labels A and U recur across dates or
secondary views. The identity on 103a is uncertain. No claim of new
animals or independent social units. The [pitch study](../theories/failed/three-click-pitch.md)
already used all eight primary views and the complementary tag search.
The [clan comparison](../theories/failed/clan-depth.md) includes a depth
outcome on 103a. Other uses include [#936](../theories/current/motion-transfer-test.md)
and [#945](../theories/failed/wearer-transfer.md) on acceleration and
[an age comparison](../theories/failed/young-depth.md) on six-second depth.
This test uses signed five-second displacement and the position of the
middle click of five. No fresh reservation or biological replication.
The six F04 dates stay excluded. The [lock](depth-order-lock.md)
records outcomes known before testing 103a.

## What can be timed?

A is the local other role in a published annotation. B is the putative
wearer of the receiver recording time TsTo. Assume zero offset and drift
from mark times to file seconds on the same recording. Sum published gap
seconds, round timestamps to nanoseconds for arithmetic, then round the
issue time up by less than 0.1 s. The median uses only the preceding ten
sensor samples including the endpoint, centered 0.45 s back. Actual
alignment, upstream filter delay, clock drift, clipping, masking, peak
choice, echoes and travel times are unbounded here. Neither raw sound nor
independent positions are available in these ten files. A different direct
peak could change order. No path margin can be established. Cross-tag
offset peaks are an assignment diagnostic only, never a second clock
for the forecast or evidence of synchrony.

Use [W02 cutoffs](dive.py) with 30 s clearance where flagged and omit the
final minute everywhere. Finite oriented sensor measurements on a marked
deployment support a provisional assignment. Neither a release flag nor
submergence proves continued attachment. In particular 090a and 103a
have no W02 release flag. Score the **original** predictions on windows
deeper than 5 m at every sample from −30 to +5 s, including follow-up.
This is a retrospective sensitivity screen, never an eligibility rule.

Check the same clock shifted ±0.5 s for sensor history and outcomes,
refitting without moving call counts. These are stress sizes, not measured
bounds. Report row changes, sign reversals and the direction of prior
motion both immediately before first arrival and at issue. If a trend
was already present before the first mark, a later gap cannot have started
that earlier trend on the assumed clock. Without bounded paths and onset
times abstain on initiation for all cases. Remove every post-issue mark
from both tables per decision and compare accepted prefixes, exclusions
and past features. Keep coverage exclusions by cue sign separate.
The comparison remains conditional on retrospective roles and boundaries.

## Stress results

No decisions changed on censoring. Seven contracting and six other
prefixes lacked usable history. No further case lacked follow-up.
Shifts retained every row. The following S19A rows switched sign
relative to zero shift. A negative shift uses earlier sensor samples.

| Shift | Outcome reversals | Order-model reversals |
| --- | --- | --- |
| −0.5 s | 335, 908, 1917, 1971 | 1154, 1582, 1598, 1915, 3119 |
| +0.5 s | 335, 360, 1539, 2208 | 339, 1154, 1335, 1915, 1945 |

Only 3119 is on 103a. These are direction reversals under the
clock assumption, not changes of membership. See the [report](../theories/failed/depth-order.md)
for all panels and the [entry point](README.md#five-click-order-and-listener-depth)
for individual forecasts.
