# T-3216 · Does B stop clicking when a third role enters?

**Only one of 49 outside starts has both controls. B clicked on in all three conditions.** There were two marked stops after an outside start and six after the usual partner started. Neither outside stop distinguishes the two definitions of partner. We cannot tell whether an outsider interrupts a coda.

27 December 2026 · @ormeilu with OpenAI Codex · [#3729](https://github.com/DenisSergeevitch/whales2human/pull/3729) · [Plan before scoring](https://github.com/ormeilu/whales2human/blob/264fa81002fd6b5d15b2d71bed8a66648d782a9a/experiments/third-stop/plan.md) · [Pre-score input correction](../../experiments/third-stop/plan.md#27-december--pre-score-parser-note)

## What is available at entry?

[The pair-order test](pair-order-restoration.md) found two clean returns of both earlier roles. [#3048](third-phase.md) asked who starts another coda. Here only the current row of B matters. At the next start X, B has two to four clicks on record and the latest is 35–350 ms old. A stop means no more clicks in that row through 600 ms after that latest click. We never require B or the pair to return. B may already have finished. The last click is **before** X, so the proposed response would have to be suppression of a further click.

A is the most frequent other role in the 30 seconds before B began in the same recording and bout, with at least two starts. Call X an outsider C if it differs from A. Predict a stop after C and continuation after A. The [recency comparison](https://github.com/DenisSergeevitch/whales2human/pull/3705) uses the **last** other starter L in that history instead. These are local role numbers. Only 8 of 49 C starts were by a number absent from that history. B continued after all eight.

## Where the warnings disagree

| Date | Stops after C | Stops after A | Correct of all, usual / last / shifted | Disagreements | Correct there, usual / last |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0/1 | 0/4 | 4 / 4 / 2 | 0 | — |
| 2014-04-24 | — | — | — | 0 | — |
| 2014-04-29 | — | 0/3 | 3 / 3 / 3 | 0 | — |
| 2015-03-02 | 2/42 | 6/91 | 87 / 78 / 74 | 15 | 12 / 3 |
| 2015-03-19 | 0/4 | 0/9 | 9 / 9 / 2 | 2 | 1 / 1 |
| 2015-03-26 | 0/2 | 0/37 | 37 / 37 / 28 | 0 | — |
| 2015-03-31 | — | 0/19 | 19 / 19 / 15 | 0 | — |
| Total | **2/49** | **6/163** | **159 / 150 / 124 of 212** | **17** | **13 / 4** |

B continued in **17/17** disagreements. The usual partner rule gave fewer false alarms. Its accuracy gain on disagreements averages +30 percentage points giving both dates equal weight, +60 without 19 March and zero without 2 March. Allowing every listed stop to hide a continuation leaves that score unchanged because every stop was an agreement. Even omitting whole blocks with a broken row leaves 6/6 vs 0/6 on 2 March and 1/2 each on 19 March. The planned three dates are unavailable.

Rotating X's number to that of the next issued case within each block costs 24.63 points across all forecasts with dates weighted equally (18.78–29.55 omitting one). The rotation can even supply B's own number. A simpler **post hoc** check, always continuing, gets **204/212**. Beating the rotation and recency does not show that the stop warnings help.

On the four disagreements where X was the latest other starter but outside the usual pair, B continued after 101.417, 58.126, 57.348 and 46.118 ms (B lines 378, 432, 561 and 1388, header line 1). Those delays are differences at the recorder. They give no lower bound on reaction time. Changing X onset by −2 ms adds disagreement 498 (13/16 on 2 March), +2 ms loses 422 (11/14). Both keep 1/2 on 19 March and no stops on disagreements. The replay lists all eligibility changes, leaving 211 and 207 issues respectively.

## What usually happens at that point?

The raw stop rates are 4.08% and 3.68%. B was already four clicks in at 10/49 outside starts and only 14/163 repeats. Seven of the eight stops followed four clicks. After two, there were 0/23 versus 0/112 stops, after three 0/16 versus 1/37 and after four 2/10 versus 5/14. These breakdowns by prefix are descriptive checks added after scoring.

Compare C with a real A start and with a mock instant at exactly the same wait since B's latest click without another start so far. Hold B, A, recording, bout and click count fixed. Match age within 250 ms, wait within 100 ms and previous gap within 50 ms. Controls can be later in the block and can recur. They estimate matched rates only.

| C with a comparison | Repeat | Mock | Both |
| --- | ---: | ---: | ---: |
| Before the three timing limits, mock wait still exact | 12 | 41 | 11 |
| After timing limits | 3 | 35 | 1 |

* **Every real repeat match came after just two B clicks**, all on 2 March. B lines 386, 411 and 416 matched 390, 415 and 422. All six continued. The only case with both controls, 416, also matched mock instants in 399, 402, 405, 410 and 422. B continued at each one. Line 422 serves twice at different times. Post hoc, all 2,413 selected rows list at least three clicks and 2,412 have a readable third within 600 ms of the second. The one exception, 156, lacks a usable first gap. **No eligible two-click prefix in this export can exhibit the proposed stop.**
* With mock controls, 31 C starts on 2 March and two each on 19 and 26 March give exactly zero difference on each date and under each deletion. The 144 matches use 113 distinct rows. On line 399 the outsider began 197.894 ms after click four. Both mock rows, 405 and 410, also ended at four. The other outside stop, 463, has no timed match. Neither has a matched repeat. Both entrants were already in recent history and both warnings agreed. All 34 other matched C continued, as did their mock controls.

The one case with both controls falls short of ten over three dates. Its contrasts are zero against the planned ten-point increase and undefined without 2 March. **Unresolved.** Count shorter attempts and cases with both comparisons before testing this on new trios. In particular look for disagreements after the shortest listed length, with independent localization, direct arrivals, continuous audio and B's movement before the cue.

## Replay

Reuse Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) retagging of Dominica Sperm Whale Project recordings at aab40e2. Only the retagged CSV is needed. The [plan](../../experiments/third-stop/plan.md) maps tags to the seven previously studied dates, one view each, sharing encounters with [S01](../../SOURCES.md#s01-dominica-dialogues) and the parent. Individuals can recur. No held-out sample. Dataset terms unclear, keep the input and detailed output private.

Of 13,690 readable marks in 132 blocks there were 2,281 adjacent pairs. In order, 802 repeated a role, eight had tied starts, 1,220 failed phase, one failed prefix spacing, two had competing marks and 36 lacked partner history. The 212 issued cases span 62 blocks. Before scoring, an input check found 11 incomplete rows. We kept each readable prefix. Only 110 was an issued B and its third click was present. No matched control was incomplete. Removing all later marks preserved each decision. Inserting a B mark at the cutoff caused abstention in each case.

As in [the ongoing coda audit](coda-in-progress.md), these are forecasts on annotations. A row can miss clicks or split an ongoing sequence. Across whole rows 4 C and 23 A pairs share marks within 2 ms, including disagreements 415 and 652. The screen at issue cannot remove later overlaps. Echoes, masking, missing surface calls, numbers pooling animals on 2 March and [disputed third roles](before-third.md) limit attribution. The timing stress test cannot verify the path, label availability in real time, or hearing. No identity, movement, causal or absence claim. See [shared rhythm](shared-rhythm.md#when-to-revisit-a-timing-question) and [chance and power](chance-summary.md).

Run from the root with Python 3.11+ and a private writable directory D. No manual classification. Both scripts check the input hash. Each detail record gives the shift in ms, B and X lines, predictions, outcome y and, for outside starts at zero shift, repeat and mock locators. The second program uses integer ticks and indexed event searches. The programs emit in different order. Sorting and comparing all 630 records, including controls and errors, gave no differences.

```sh
python3 -I -B experiments/third-stop/score.py "$D/RETAG.csv" > "$D/report"
python3 -I -B experiments/third-stop/check.py "$D/RETAG.csv" > "$D/recount"
grep -E '^-?[02] [{]' "$D/report" | LC_ALL=C sort > "$D/first"
LC_ALL=C sort "$D/recount" > "$D/second"
wc -l "$D/first" "$D/second"
diff -u "$D/first" "$D/second"
```
