# Does B respond differently to a similar opening from another caller?

[T-158 · #158](https://github.com/DenisSergeevitch/whales2human/pull/158) · [T02](shared-rhythm.md) · @ildarshidullin-png · 2026-12-20 · exploratory

**The individual question remains open.** No receiving tag supplied
two distinct senders under our matching rules. Local voice numbers
gave 24 comparisons, 23 on March 2 alone. Repeating B's last gap
beat the forecast using the same local number on both dates (29.555
vs 35.284 ms mean absolute error with dates weighted equally). The 528 birth
comparisons came from one encounter. In a separate check, two
different numbers fit **one** possible tagged caller in a single bout.

[Plan](../../experiments/partner-switch-plan.md) ·
[Additional checks](../../experiments/partner-switch-check.md) ·
[Replay](../../experiments/README.md#same-or-different-caller)

## Two labels, one possible caller

On 19 March 2015, the tag on Tweak recorded two series 3.47 s
apart in `sw078c001_780`, bout 4. In the
[Assayag et al. table, S19A](../../SOURCES.md#s19a-retagged-deployment)
the wearer's name is present even on other animals' rows. Treating
that name as the sender would be an error. Instead we matched each
series to a distinct focal series on Fork's tag. Both focal names
agree with the [Beguš et al. catalog, S58B](../../SOURCES.md#s58b-spectral-labels).

| Tweak tag row | Local Whale | Fork tag row | Largest gap difference across tags | Clock residual |
| ---: | ---: | ---: | ---: | ---: |
| 1478 | 2 | 1350 | .1245 ms | 9.0 ms |
| 1480 | 3 | 1353 | .1182 ms | 7.5 ms |

Rows include the header. Each match is unique in both directions.
Estimate the offset without those two calls. Rows 1482, 1484 and
1490 match 1356, 1369 and 1397, giving a median of 2466.8301 s
(Fork minus Tweak). The two series have different lengths and
similar opening gaps. This is a counterexample to **assuming** that
a different number establishes a different sender. A wrong focal
assignment or indirect sound path could still mislead us. The audit
uses other tag views outside the scored sample and cannot identify
which of the 24 comparisons might be affected.

### How often could we check?

Use all 13 tag views on seven development dates for attribution
only. Of 2,992 series, 1,876 were nonfocal and 1,840 had at least
four clicks and complete gap fields. Look for just one focal match
on another tag that day with equal length and each gap within 2 ms.
Exclude focal series also credited to another wearer (90 marks)
and require a known ID and matching catalog name. This leaves 102
possible links. Require three links within 1 s of the median offset
for that directed tag pair and agreement to .10 ms in median
**within-click** pulse spacing over the first three clicks.
91 links pass, including five from 078c to 078a, three in reverse
and none involving 078b. Even before clock checks no receiving tag
linked to two different named senders.

We added a [label check](../../experiments/partner-switch-check.md)
after seeing the forecasts. Among pairs up to 180 s apart within
one recording linked to one wearer, 44/268 had different local
numbers. Requiring similar pulse spacing (within .05 ms) and both
opening gaps within 50 ms left 11/121. Pairs reuse calls. After
seeing those splits, we tightened the check again at `18337b0`.

| Date | Close pairs | Different numbers | Stricter pairs | Different numbers |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 34 | 0 | 33 | 0 |
| 2015-03-19 | 2 | 1 | 1 | 1 |
| 2015-03-31 | 85 | 10 | 42 | 0 |

Require distinct focal rows, reverse uniqueness, gaps within .2 ms
across tags and both residuals within 50 ms using ≥3 other links.
Only **1/76** conflicts remained. Shifting that offset by ±30 s
retained zero pairs. The initial screen already selects close times,
so these shifts check clock consistency only. The rows above do
not independently establish who produced the sounds.

## Forecast without pretending to know the sender

Following [#152](https://github.com/DenisSergeevitch/whales2human/pull/152), predict
at the first click of B, conditional on a second click being marked.
We predict the first gap, capped at 500 ms. A is the immediately
preceding different role, starting within 10 s. Its third click
must precede B by at least 50 ms at the recorder. B has already
started. We do not infer an intentional reply or that B heard A.

In the last 180 s of this recording find two earlier turns with
the same B. Both A gaps must be within 50 ms of the current
opening. Require one earlier A with the same role and one with a
different role. Choose the closest in each group by total gap
difference, preferring the more recent on ties. Each answer had
to be available before the current A.

Predict halfway between B's last first gap and its answer to the
same role. Compare with the other role, choosing by acoustic
distance alone, and repeating B. No fitted weights. We keep
roles within REC, which can span bouts. One development comparison
crosses a bout boundary (B row 489). The birth test uses
SegmentWhale within Recording only.

## Results

Mean absolute error in milliseconds, lower is better. Give each
contributing date equal weight. Wins compare same with other.

| Sample | Cases | Same | Other | Closest | Repeat B | Wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 | 23 | 59.397 | 75.682 | 55.705 | 47.961 | 13 |
| 2015-03-19 | 1 | 11.171 | 5.029 | 11.171 | 11.150 | 0 |
| Development | 24 | 35.284 | 40.356 | 33.438 | **29.555** | 13 |
| 2016-04-12 | 0 | — | — | — | — | — |
| 2023-07-08 birth | 528 | 57.447 | 55.022 | **54.963** | 58.095 | 258 |

Neither direct nor proxy development met the planned 30 cases
with at least three cases on each of three dates. The five other
development dates (2014-04-16, 04-24, 04-29, 2015-03-26 and 03-31)
gave no contrasts. The [Aluma et al. birth, S05](../../SOURCES.md#s05-birth-encounter)
is **one** encounter. It cannot provide 528 independent tests.

An example on March 2 shows the danger of averaging. At B row
404 the same-role rule missed by 2.375 ms versus 160.583 for the
other role. It reused B row 401 twice. At B row 342 it reused
340 twice and lost, 65.867 vs 22.071 ms. Both are in
`sw061b002_14375`.

| Other minus same error, positive favors same | Development | Birth |
| --- | ---: | ---: |
| Original | +5.072 | −2.425 |
| Drop each date | −6.142 to +16.285 | One date |
| Drop each recording | +2.075 to +16.285 | −4.162 to −1.206 |
| Same reference no newer | +5.532 (5) | −3.019 (237) |
| Each gap within 20 ms | +35.067 (10) | −7.232 (230) |
| ≥500 ms after third click | +9.443 (18) | −2.155 (479) |
| Pulse check | +17.796 (9) | Unavailable |
| No reuse of last B, post hoc | **−3.951 (13)** | **−3.140 (498)** |

Only 10/24 same-role references came within .05 ms of A's pulse
spacing and 20/24 other references were ≥.10 ms away. Nine passed
both, all on March 2. The date sign tail was 2/4 on development,
2/2 at birth. With so few dates these describe sensitivity only.

After noticing reuse we excluded cases where either reference was
also the last B. This removed 10 same and one other on development,
18 same and 12 other at birth. The apparent development gain
reversed. Remaining development errors were 49.850 vs 45.899 ms,
with 45.763 for closest and 38.859 for repetition. This changes
the evaluated sample and cannot establish why the sign changed.

## Accounting and reproducibility

| First exclusion or volume | Development | sw103a | Birth |
| --- | ---: | ---: | ---: |
| Scored / available recordings | 3 / 101 | 0 / 14 | 16 / 17 |
| Reconstructed click slots / series | 14,002 / 2,461 | 659 / 134 | 31,367 / 5,731 |
| Candidate B starts | 950 | 47 | 5,731 |
| No preceding other role | 394 | 23 | 2,726 |
| Invalid prefix or tie | 4 | 0 | 233 |
| Time rule | 196 | 9 | 1,157 |
| Disputed B or collision | 30 | 2 | 145 |
| Eligible turns | 326 | 13 | 1,470 |
| No valid previous B | 25 | 3 | 82 |
| Neither similar reference | 95 | 5 | 301 |
| Same only | 166 | 4 | 446 |
| Other only | 16 | 1 | 113 |
| Both | 24 | 0 | 528 |

Score one tag per date in [S19A](../../SOURCES.md#s19a-retagged-deployment),
with the focal wearer as B. No spent launch dates. At birth any
local role can be B. The 2 ms competing-mark check covers available
slots through ICI40 on tags and ICI39 at birth. S19A row 396 reports
54 clicks, so only its available prefix can enter, never a full
fingerprint. Internal zeros and truncated annotations limit collision
checks. Retrospective exclusions validate marks. Missing marks
cannot establish silence.

OpenAI Codex designed and ran the study for @ildarshidullin-png.
[Plan](../../experiments/partner-switch-plan.md) `5a08e17` preceded
scoring, [scorer](../../experiments/partner_switch.py) `635d38b`
preceded both additional dates. All dates are now used for this
test. Checks at `d32e356` and `18337b0` followed inspection. A second
Codex agent independently rebuilt the comparisons with decimal
time conversion and an exhaustive earlier-turn search. All 552
sets of row keys, 2,208 predictions, errors and guard flags
matched to within 10⁻⁹ ms for numeric values. It separately
reproduced the tag counts, conflicting pair and clock residuals.
[@siriusfreak's independent check with Kimi](https://github.com/DenisSergeevitch/whales2human/pull/158#issuecomment-7891770572)
also reproduced all 552 cases and 2,208 errors at printed precision,
including the reversal after excluding reused answers in development.
Both checks verify calculations on the same recordings.

**Does pooling the same wearer across dates help?** [Follow-up](../../experiments/partner-identity/README.md) · [#5663](https://github.com/DenisSergeevitch/whales2human/pull/5663). Two wearers have two credited partners each in linked S19A calls, but for each wearer the partner changes with the date. All four comparisons left after matching the opening and recent activity reuse a single cue. No responses were scored.

**Next test.** On new dates with at least three independently
localized callers, require the same B to follow matched openings
from both others within a bout. Exclude reused answers in advance
and compare against B's own last interval. Keep the date split
and report how many times identity actually changes the forecast.
