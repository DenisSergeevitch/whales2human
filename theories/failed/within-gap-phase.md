# Does a late click by A predict a longer next gap in B?

**Repeating B's last interval was more accurate.** On the six development dates with follow-up, moving the forecast 5 ms in the direction suggested by A reduced mean absolute error from 31.178 to 31.067 ms. We required at least 1 ms. Repeating B's last interval gave 30.928 ms.

[T02](../current/shared-rhythm.md) · [#231](https://github.com/DenisSergeevitch/whales2human/pull/231) · @weals-theater with OpenAI Codex · [plan before scoring](https://github.com/weals-theater/whales2human/blob/ce039355a7f2aa4d441e510a27b6bdd063e41aa7/experiments/within-gap-phase-plan.md) · [replay](../../experiments/README.md#one-click-inside-a-completed-gap).

## What can be heard by the decision?

In an excerpt with two series of clicks, let B be the series we want to forecast. Take B's first opportunity with two regular gaps and a single click from another ongoing series A inside the last gap. A has already clicked before that gap opened. At B's closing click R, forecast the interval until the very next annotated click in B's series. A need never click again. A later annotation of B is required to measure error. Stop even if it is missing.

This differs from a [new onset](overlap.md), a [predicted collision](https://github.com/DenisSergeevitch/whales2human/pull/22) or a [still open gap](https://github.com/DenisSergeevitch/whales2human/pull/91). The [earlier opening study](https://github.com/DenisSergeevitch/whales2human/pull/230) used these same recordings to ask who started a new series. Here both series are already in progress. The analysis is exploratory.

Call B's two preceding gaps P and G, with G ending at R. Each must be 30–300 ms, the larger at most 1.2 times the smaller. Require exactly one outside click in the closed interval G. Its local role must differ from B's, its distance to each endpoint must exceed 2 ms and its preceding gap must be 30–300 ms. From B's own mean M = (P+G)/2, subtract 5 ms for an A click in the first half of G, add 5 ms for the second half, leave M alone on a tie. The fixed step follows the scale of #22. No parameters were fitted.

## Date results

Errors in ms, lower is better. Gain is M error minus adjusted error, calculated before rounding. Give each date with scores equal weight within a panel. Missing counts are decisions with no later B click in the same series. They do not imply silence.

| Recording date | Scored | Missing | M | With A | Repeat G | Gain |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 5 | 3 | 18.345 | 16.424 | 18.208 | +1.920 |
| 2014-04-24 | 0 | 2 | — | — | — | — |
| 2014-04-29 | 3 | 5 | 3.057 | 3.999 | 3.889 | −0.942 |
| 2015-03-02 | 72 | 55 | 56.884 | 57.535 | 57.802 | −0.651 |
| 2015-03-19 | 14 | 18 | 46.678 | 45.525 | 47.284 | +1.152 |
| 2015-03-26 | 29 | 37 | 50.290 | 51.125 | 46.156 | −0.835 |
| 2015-03-31 | 18 | 35 | 11.812 | 11.796 | 12.230 | +0.016 |
| **S01** | **141** | **155** | **31.178** | **31.067** | **30.928** | **+0.110** |
| 2016-04-12 · S19A | 28 | 3 | 11.498 | 11.501 | 11.701 | −0.003 |
| 2018-05-20 · S04 | 15 | 17 | 36.216 | 37.218 | 30.772 | −1.002 |
| 2018-05-23 · S04 | 1 | 0 | 112.692 | 107.692 | 112.117 | +5.000 |

On S01 the adjustment helped 64 times and hurt 77. The support floor of 30 changes across at least three dates was met. Deleting each scored date in turn left gains from −0.252 to +0.321 ms. Removing the largest date gave +0.262. Cases share excerpts. These ranges describe sensitivity to dates, without treating 141 cases as independent.

The positive May mean (+1.999 ms) is driven by **one case on 23 May**, below the minimum of five for that date. On sheet sw143a_Coda_4, B row 6, click 3, the fifth click of A row 7 came 99.166 ms into G. Subtracting 5 ms from 294.392 helped but the actual gap was 181.700 ms. The other two additional dates met coverage and both lost to M. A case from S01 illustrates a failure. On sw061b002, row 486, the second click of row 487 was just past halfway. The prediction rose from 272.367 to 277.367 ms before a gap of 144.783 ms.

## Can B's clock explain the result?

- Reversing the direction gave 33.067 ms on S01. Replacing A with an artificial click halfway through a duration P from the start of G gave 32.962 ms. Using P as the phase divisor for the real click gave 30.915 ms. Rotation within each excerpt gave 31.787 ms against 30.909 for the actual alignment on 135 common cases. M alone did slightly better there at 30.797 ms.
- The same timestamp R ends G and begins the target. Moving it 2 ms earlier on fixed cases increased gain to +0.769 ms and changed two signs. Moving it 2 ms later reduced gain to −0.261 even though **no sign changed**. A timing error can affect both predictor and target. For example, with two real 100 ms gaps, a true next gap of 100 ms and A exactly halfway, moving R 2 ms earlier makes G 98 and the target 102. M becomes 99 and the adjusted forecast 104. The apparent 1 ms gain can be reproduced with the synthetic click alone. The perturbations are diagnostics, not estimates of the true timing error.
- Removing potential collisions and disputed assignments left 113 S01 cases and gain −0.504 ms. Restricting B to role 1 gave +0.787 on 48 cases. Using only decisions at B's third click gave +0.625 on 107. Two B rows shared one A series. Keeping just the earlier of those decisions gave +0.120 on 140.

### Why did a 50 ms lead look promising?

In the planned subset where A arrived at the recorder at least 50 ms before R, the adjustment gained **1.817 ms** on 89 cases across five dates. The screen favors early positions, with 62 early against 27 late. On the additional dates the gains were −0.015 ms (24 cases), −0.241 (11) and +5 (one).

**After seeing these results**, we tried subtracting 5 ms for everyone on this subset. That comparison uses A for selection only. It scored 46.934 ms against 47.385 for the phase rule and 49.202 for M. On 69 cases also passing the collision screen, the respective errors were 45.399, 47.047 and 47.544. The fixed subtraction beat the phase rule on that intersection under every single-date deletion. It lost to the phase rule on the separate 2016 lead subset. This diagnostic gives a competing explanation for the favorable subset. It cannot validate a new forecasting rule.

## Coverage and source limits

| Stage | S01 | S19A | S04 |
|---|---:|---:|---:|
| Series / clicks | 2,491 / 13,973 | 134 / 659 | 399 / 2,243 |
| Excerpts / with scores | 103 / 25 | 14 / 5 | 17 / 5 |
| Series under three clicks / scanned without a match | 7 / 2,188 | 0 / 103 | 0 / 366 |
| Positions examined until first match | 8,641 | 334 | 1,408 |
| Irregular B gaps | 4,792 | 186 | 861 |
| No outside click / several | 3,153 / 122 | 102 / 2 | 459 / 17 |
| At edge / same role | 38 / 0 | 2 / 0 | 1 / 6 |
| No prior A before gap / bad A interval | 91 / 149 | 8 / 3 | 12 / 19 |
| First eligible decisions | 296 | 31 | 33 |
| Scored / missing | 141 / 155 | 28 / 3 | 16 / 17 |

[Sharma et al., DSWP and Project CETI, S01](../../SOURCES.md#s01-dominica-dialogues) provided seven development dates, one tag each. The six spent dates stayed out. [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) supplied only sw103a. [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings) supplied 27 first sheets. Two disputed sheets and eight with incomplete role labels were removed as in #230. Other May voices are pooled against the wearer. The clean screen removes clicks shared within 2 ms with a different row on the same recording clock around B's four relevant clicks or A's two. It also excludes S01 rows 2100 and 2152 as specified in the plan. This screen and rotation are retrospective.

The time from A's recorded click to B's next recorded click was below 100 ms in 16 S01 cases and below 50 ms in none. Neither bound proves the sound reached B before it emitted a click. An annotator may use later audio to assign roles. Echoes and unknown travel times remain unresolved. A second implementation reproduced all 360 decisions, including all 175 missing outcomes. A decisive follow-up would localize both sources on a new recording and time B's boundary independently on a separate channel. We retire this forecast. No launch discovery changes.
