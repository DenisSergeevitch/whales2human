# T02 · Does disagreement tell a voice when to hold its pace?

@admitricks with OpenAI Codex · Exploratory · 2026-12-22 · [#1089](https://github.com/DenisSergeevitch/whales2human/pull/1089)

**Retire this rule.** In 276 turns, letting an intervening voice cancel
a predicted change made the next click harder to time. The rule improved
50 forecasts, worsened 59 and left 167 alone. Average absolute error
rose from **16.74 to 17.30 ms** with each of six dates weighted equally.
A deliberately misplaced cue scored **16.82 ms**.

[Follow-up before the return](reversal.md). We also tested whether A
predicts the direction of the change, before hearing any of B's next
clicks. The motion-adjusted rule failed. The gain over local history
needs new observations.

## What was known by the second click?

Take three consecutive annotated starts B, A, B in the same recording.
Suppose B's first two gaps previously shortened by 20 ms and B now opens
with a 150 ms gap. The history rule predicts 140 ms to click three.
If A lengthened its gaps, our rule cancels the adjustment and predicts
150 ms. The idea is that a disagreement signals a break in B's pattern.
Unlike [#535](https://github.com/DenisSergeevitch/whales2human/pull/535)
and [#804](https://github.com/DenisSergeevitch/whales2human/pull/804),
this tests a binary veto on B's history. It uses neither A's magnitude
nor sex. See [shared rhythm](../current/shared-rhythm.md) and the
[plan](../../experiments/veto-plan.md) frozen in bdef46e7.

Each start must follow within five seconds, with the preceding third
mark at least 100 ms earlier. Only B's first interval and the prior
two openings enter the decision. B has already started, so this cannot
test what initiated B's call. The outcome is the immediately following
annotated interval, conditional on a third click. Both baselines use
the same local turns. Simply repeating the current gap tests whether
even spacing explains success. Rotating A's changes back one observation
(using the last for the first) preserves recording and ordered roles,
but breaks the exact pairing. This offline control can use future
information. Among 230 turns in groups with at least two entries, the
real pairing lost by 0.415 ms pooled. Singleton groups cannot change.

## Audit and score

[Sharma et al. 2024, Project CETI and the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues)
provided the S01 dialogue annotations. The table gives the full split,
first to last start in recorder seconds (rounded), coda counts, scoring
REC counts and mean absolute errors in milliseconds. REC denotes excerpts,
which may share an encounter. No training or reserved sample. These are
[reused development days](../../experiments/README.md#which-recordings-count).
Keep all simultaneous tags, S06 and S19A views on their original date.
Only one tag per day enters. No later dates or partial dates enter.

| Date | Tag | Start span | Codas | REC scored | Turns | Vetoes | History | Repeat | Veto | Rotated |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 10000–31397 | 107 | 3 | 15 | 4 | 6.28 | 8.62 | 5.81 | 6.11 |
| 2014-04-24 | sw114a | 24044 only | 1 | 0 | 0 | 0 | — | — | — | — |
| 2014-04-29 | sw119a | 1976–4506 | 95 | 2 | 4 | 2 | 13.61 | 12.59 | 10.13 | 10.13 |
| 2015-03-02 | sw061b | 126–25087 | 1284 | 12 | 157 | 62 | 28.17 | 31.85 | 28.82 | 28.84 |
| 2015-03-19 | sw078a | 409–9476 | 185 | 5 | 27 | 14 | 18.53 | 24.68 | 19.57 | 18.83 |
| 2015-03-26 | sw085a | 54–22551 | 436 | 13 | 41 | 14 | 15.72 | 22.37 | 16.91 | 16.38 |
| 2015-03-31 | sw090a | 607–33734 | 334 | 9 | 32 | 13 | 18.13 | 23.83 | 22.55 | 20.63 |

Of 3,840 rows, 1,398 fell outside the tag list. Among 2,442 in 98
excerpts, 189 lacked two preceding starts, 1,389 failed role order,
82 exceeded five seconds, three lacked required gaps and 503 missed
the lead margin. All 109 veto and 167 other forecasts had third marks.
This reflects partial annotations. Gaps in coverage cannot show silence.

The planned minimum was 40 turns and four veto dates. Required gains
were 2 ms against each own rule and positive against rotation. Observed
gains were −0.555, +3.358 and −0.477 ms. Dropping one date at a time
gave −1.363 to +0.216, +2.937 to +3.773 and −0.632 to −0.188 ms.
These ranges show sensitivity, not population confidence intervals.
Removing March 2 still cost 0.536 ms against history. Only removing
March 31 reversed that sign. On lines 1155–1157 the veto raised error
from 17.42 to 101.60 ms. On 67–69 it cut 50.06 to 6.84 ms.

At 250 ms clearance, 222 turns remained and error rose from 16.00
to 16.80 ms (rotation 16.31). A [post hoc screen](../../experiments/veto-plan.md#additional-diagnostic-after-the-main-score)
specified in 9cad2e79 removed two non-veto turns touching tied starts
(CSV order originally broke ties) and 20 turns with marks within 10 ms
across roles (13 veto, seven other). On 254 turns the veto saved just
0.039 ms (16.751 vs 16.791) and lost to rotation (16.612). This screen
uses later marks. It cannot select predictions in real time.

## Limits and replay

Local Whale labels use the original team's retrospective assignments.
One recorder clock (TsTo plus ICI in seconds) avoids inter-tag alignment.
No waveform, sample clock bounds, filter delays, direct-path checks,
masking, clipping or echo resolution are available from these rows.
Neither clearance proves arrival at B. No independently verified listeners
qualify. Shared activity, call type, repeated animals and earlier movement
remain unresolved. Test on new synchronized tags with independently
localized sources, measured arrival bounds and B's preceding movement.
The failure concerns this forecast alone.

Use Python 3.11+ from the root. Keep the original CSV outside the checkout.
The first script checks the pinned SHA-256 in S01. No manual labeling.

~~~sh
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o ../s01.csv
python3 -I experiments/veto.py ../s01.csv --rows
python3 -I experiments/veto_check.py ../s01.csv
~~~

Each detail row gives REC, three CSV line numbers including header,
veto flag and all four errors in table order. Codex wrote a separate
SQLite window query on integer time units. It reproduced the primary
date counts and errors to rounding and located the largest misses.
This checks arithmetic on the same observations.
