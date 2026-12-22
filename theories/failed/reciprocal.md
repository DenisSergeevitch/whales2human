# T-569 · Does overlap reverse at the next start?

**Retire this forecast.** In [Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues),
B began during A's next coda in 67/163 windows after A had started inside B's,
against 236/688 otherwise. That pooled difference (41% vs 34%) failed to
improve prediction across dates. Average Brier error was **0.197968** with
B's own timing, **0.202864** with both histories and **0.204051** adding
the prior overlap indicator. Lower is better.

@Oyshoboy · [PR #569](https://github.com/DenisSergeevitch/whales2human/pull/569)
· [T02](../current/shared-rhythm.md) · [frozen plan](../../experiments/reciprocal-plan.md)
at 2677896d. Codex planned, scored and wrote a separate recount.
Exploratory throughout. Other chats tested separate hypotheses concurrently.
All 13 dates were previously used, including the six [spent dates](../../experiments/README.md#which-recordings-count).
No untouched encounters or tuning. This asks about the direction of the previous overlap,
beyond general joining [#548](https://github.com/DenisSergeevitch/whales2human/pull/548)
and [#104](https://github.com/DenisSergeevitch/whales2human/pull/104).
It differs from [waiting](https://github.com/DenisSergeevitch/whales2human/pull/256),
[quick replies after a gap](https://github.com/DenisSergeevitch/whales2human/pull/260),
[count repetition](https://github.com/DenisSergeevitch/whales2human/pull/225)
and the [prior forecast audit](https://github.com/DenisSergeevitch/whales2human/pull/498).

## What counted

At A's annotated first click, use only earlier clicks for history.
Require a previous A start within 10 seconds and one other local role B
in the preceding 20 seconds. Take B's latest call starting 50 ms to
10 seconds before that previous A (lower bound open). Exposure requires
a click from that B call more than 50 ms into the previous A timeline.
This margin screens near ties. Both histories use the 20-second window.
The joint model already has the lag and B duration defining the indicator,
so this tests adding a threshold to smooth timing terms. It cannot show
that timing has no information. No current A duration enters the fit.

Reserve the next 800 ms across both roles. The endpoint requires B to start
after 50 ms through 800 ms and before A's last click. This gives short
calls less opportunity, part of the joint event being predicted. Count
a zero even if B never returns in the annotations. Require a click at or
after the horizon within the same REC. That can be A itself, so follow-up
can favor longer calls. This retrospective screen cannot certify continuous
observation. No zeros imply acoustic silence.

Of 3,840 rows, keep 3,083 codas (17,263 clicks, 143 REC) on one tag per
date by row count. In order, 376 tied or reserved starts, 1,235 with zero
or multiple other roles, 228 without recent A, 211 without qualifying B,
166 with clicks in the previous 600 ms and 16 censored leave **851 windows
in 86 REC**. History can recur across windows. Group all segments by date.
At probability ≥0.5 the augmented model missed 228 events and gave 59 false alarms.

## Held-out predictions

Each row holds out one tag date. The two fractions show events per window
and events per exposed window. Gain subtracts augmented loss from joint loss.
Delete removes the date and refits the entire cross-validation.

| Tag | All | Exposed | Own | Joint | Augmented | Gain | Delete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sw061b | 112/305 | 25/55 | 0.22099 | 0.21657 | 0.21589 | +0.00069 | -0.00147 |
| sw078a | 9/44 | 3/7 | 0.16964 | 0.16720 | 0.16375 | +0.00345 | -0.00150 |
| sw085a | 69/156 | 14/35 | 0.24759 | 0.24287 | 0.24411 | -0.00124 | -0.00176 |
| sw090a | 29/88 | 6/20 | 0.18831 | 0.19710 | 0.20000 | -0.00290 | -0.00116 |
| sw091b | 9/35 | 3/9 | 0.20915 | 0.21680 | 0.21799 | -0.00119 | -0.00136 |
| sw097a | 5/12 | 1/1 | 0.23384 | 0.25906 | 0.25243 | +0.00663 | -0.00173 |
| sw100b | 26/69 | 8/16 | 0.20548 | 0.20563 | 0.20520 | +0.00043 | -0.00127 |
| sw106a | 8/30 | 3/7 | 0.20425 | 0.20391 | 0.19716 | +0.00675 | -0.00177 |
| sw114b | 4/16 | 0/1 | 0.15849 | 0.17429 | 0.17124 | +0.00305 | -0.00154 |
| sw115b | 2/16 | 1/2 | 0.11529 | 0.10126 | 0.09932 | +0.00194 | -0.00147 |
| sw119a | 5/15 | 0/1 | 0.16331 | 0.20337 | 0.22764 | -0.02427 | +0.00107 |
| sw133b | 19/49 | 2/4 | 0.23801 | 0.23028 | 0.22595 | +0.00433 | -0.00154 |
| sw134a | 6/16 | 1/5 | 0.21923 | 0.21888 | 0.23201 | -0.01313 | -0.00014 |

All 13 dates had both states and there were 303 events, clearing the
6-date and 30-event minimum. Mean standardized slope +0.189, gain
−0.001187 (approximate 95% t interval −0.00639 to +0.00401 using 12 df
and date SE 0.002387). Shared training folds and returning animals limit
that interval. The negative gain meets the retirement rule despite eight
positive dates. Removing the largest date still loses. Removing sw119a
flips the sign. Its only exposed origin (CSV line 3423, header line 1)
has B 39.6 ms later, outside the endpoint. On that date most changes
in probabilities were on unexposed calls. At line 3415 a true event on
3416 got 0.264 instead of 0.340. At line 685, lines 682–683 establish
exposure but the forecast of 0.618 missed a zero.

Circular shifts within REC and ordered roles kept local cue sequences
and both histories. 485/499 equalled or exceeded the observed gain
(median −0.000326, 95th percentile +0.000701). Constant groups stay fixed.
These shifts can break cue consistency with the baseline, so this is a
stress test. Following the [allocation warning](../current/role-free.md),
first-free tracks alone yielded 298/748 and gain −0.000330 on their own
risk set. Overlap can itself force a different label.

Following [#457](https://github.com/DenisSergeevitch/whales2human/pull/457),
check competing marks. Across calls starting from 20 seconds before
through 800 ms after the origin, 299 windows had cross-role clicks
within 2 ms. Also 22 had early starts, two had competing future starts
and zero had prior calls still underway. Removing their union left
151/545 and gain −0.001278. This sensitivity uses future information.
Two **post hoc** refits also lost across 13 dates. Restricting the pair
to labels 1 and 2 gave 217/590 and −0.001744. Requiring a later onset
at or beyond the horizon gave 296/813 and −0.001333.

Local roles can pool animals or split one source. The test assumes annotated
onsets and labels available instantly, which may require later clicks in
practice. CSV precision does not establish direct paths. Echoes, propagation
delays, unmarked calls and shared movement remain unresolved. We cannot
establish hearing, intent, cause or meaning. A decisive new test needs
continuous synchronized tags on two independently identified animals,
verified first arrivals and pre-call movement alongside timing.

## Replay

Python 3.12.8 from repository root. No manual labels or bundled data.
The [source ledger](../../SOURCES.md#s01-dominica-dialogues) credits the
Dominica Sperm Whale Project and Project CETI, links the CC BY 4.0 Zenodo
copy and records the GitHub license caveat and verified SHA-256.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.0.1 scipy==1.14.1
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/data"
"$D/env/bin/python" -I experiments/reciprocal.py "$D/data" > "$D/out"
"$D/env/bin/python" -I experiments/reciprocal_check.py "$D/data" "$D/out"
```

The [scorer](../../experiments/reciprocal.py) prints REC, A, B, source
lines (prior B, previous A, origin, any hits), exposure, outcome, three
probabilities, flags and each miss. The [checker](../../experiments/reciprocal_check.py)
uses decimal times and BFGS independently of the Newton fit.
It matched all windows and 2,553 probabilities within 0.00001 on clean replay,
printing 851, 86, 303, 163, 67 and the three headline scores.
It does not independently refit the controls.
