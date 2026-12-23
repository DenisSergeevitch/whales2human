# T02 · Three boundaries for one slowdown

2026-12-22 · @Nafarion with OpenAI Codex · [Plan and post-score checks](../../experiments/punctuation/plan.md)

**Retire universal punctuation.** Long series often end with a longer gap. The direction varies by rhythm. Earlier slowing failed to improve a forecast of another start before the end. Terminal slowing also failed to predict a five-second break. This exploratory reuse follows [#1571](https://github.com/DenisSergeevitch/whales2human/pull/1571) and a local comparison of eights and nines. See [W01 advance warning](advance-warning.md), [#240](final-slowdown.md), [#1290](final-gap-latency.md) and [#1555](https://github.com/DenisSergeevitch/whales2human/pull/1555). The early forecast here is issued at click three.

## One more gap

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al., Gero and Dominica Sperm Whale Project. Reuse one view on April 16, 24, 29 of 2014 and March 2, 19, 26, 31 of 2015 (106a, 114b, 119b, 061b, 078a, 085a, 090a). Collapse zero intervals and exclude three incomplete REC blocks as in [the role study](rhythm-roles.md). Keep 2,222 rows in 98 blocks. Compare the last interval with the preceding one on 881 wearer calls with at least four clicks. Roles are local labels. Calls and days can repeat the same whale.

| Clicks | Longer final interval | Median change | Days with greater median log change at final step than previous step |
|---|---:|---:|---:|
| 4 | 9/22 | −0.34% | 1/3 |
| 5 | 270/720 | −3.56% | 7/7 |
| 6 | 42/43 | +26.01% | 5/7 |
| 7 | 12/12 | +31.53% | 5/5 |
| 8 | 18/18 | +29.67% | 6/6 |
| 9 | 25/25 | +33.43% | 4/5 |

Only 4, 5, 6 and 9 cleared the 20-call and three-day floor. Four and five failed. A smaller acceleration can still count as greater log change. Within five, 5R1 gave 28/98, 5R2 gave 21/23 and 1+1+3 gave 220/598. Type labels themselves use timing.

After scoring, six or more gave 137/139 across all observed lengths up to 21. Excluding six rows with gaps below 10 ms left 132/133. Row 182 contained a 0.9 microsecond interval. Other roles gave 165/191 vs 416/909 for five. These views share encounters.

## Pacific stress test after seeing Dominica

[Hersh, Gero, Rendell, Cantor, Weilgart and Pacific teams, S02 v2](../../SOURCES.md#s02-pacific-codas). Of 24,237 rows, 20,112 had four or more clicks with positive reported intervals. Compare 7,528/9,658 at six or more to 3,752/7,005 at five. The pooled 24.4 point difference shrinks to **4.0 points** averaging within-date contrasts equally. Of 211 paired dates, 99 favor longer calls, 38 tie and 74 favor five. The median contrast is zero. Raw date strings were used first. Excluding the 37 rows with uncertain dates flagged in the ledger from stratified analysis leaves the rounded result unchanged. No learned Pacific model.

Grouping by place, date and reported clan also gives 4.0 points on 212 groups. Requiring five of each gives 5.5 points on 163 groups, ten gives 7.6 on 115. Weighting by the smaller group size gives 6.8 points without a minimum. Missing clan labels cannot confirm common membership. Differences in repertoire and sampling matter.

## Other starts and bounded breaks

Use held-out whole dates and the [planned controls](../../experiments/punctuation/plan.md). Equal-date Brier loss is lower for better probability forecasts. Require a .002 reduction with positive coefficient and improvement on most days and at least 20 events across four dates. All events are on the recorder clock.

| Target | Events | Context | Add log gap ratio | Days improved |
|---|---:|---:|---:|---:|
| Another start within 100 ms after click three, before ending | 17/514 | .027582 | .027596 | 2/7 |
| Same, 50–100 ms | 8/514 | .015125 | .015161 | 0/7 |
| No start for 3 s | 148/376 | .236903 | .236366 | 4/7 |
| No start for 5 s | 32/369 | .111293 | .111692 | 2/7 |
| No start for 8 s | 10/360 | .084364 | .084701 | 1/7 |

Exclude any other role overlapping the first three clicks or their intervening gaps. All eligible series had over 100 ms left. Starts occurred after 4/189 slowdowns vs 13/325 other changes. Shifting other roles by ±2 ms gave 17/513 and 19/515, neither improved prediction. In a retrospective penultimate window with over 50 ms left, only 2/69 vs 1/403 joined within 50 ms. No reliable listener inference. The final interval itself only becomes known at the last click.

Require a prior other role within eight seconds before onset, no overlapping call at the end and another marked start beyond the pause window in the same block. Five-second pauses followed 14/158 slowdowns and 18/211 other changes. Removing March 2 alone gave a .007125 saving, removing any other date worsened performance. Row 3324 had a pause despite accelerating. Future coverage selects active blocks and excludes actual final calls. These are gaps in marked starts, with no proof of silence, dialogue termination or response. No independent sound paths, caller identities for other roles or correction for masking and movement. Next compare matched within-type sequences with localized sources and continuous audited follow-up.

## Replay

Python 3.12 with NumPy 2.3.5. Retrieve [S02 v2](https://osf.io/download/9hwmj/?version=2) and the pinned [S19A table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) into one directory as pacific_coda_data.csv and roles.csv. Set D to that directory. Both scripts together check [pinned hashes](../../experiments/inputs.sha256). Separate redistribution terms unclear. No original data included.

```sh
python3 -I experiments/punctuation/run.py "$D/roles.csv" > "$D/punctuation.out"
python3 -I experiments/punctuation/check.py "$D/roles.csv" "$D/pacific_coda_data.csv" "$D/punctuation.out"
```

Codex wrote and ran both implementations. Expect verified early 514 17 and verified pause 369 32. The check rebuilds row memberships and targets with decimal times, verifies final-gap signs and checks primary forecasts via augmented least squares. This checks computation on shared data.
