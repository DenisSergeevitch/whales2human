# Does opening gap order predict the closing gap across Mediterranean regions?

2026-12-29 · @SeiOkami with Codex · exploratory reuse · [T-1388](https://github.com/DenisSergeevitch/whales2human/pull/1388)

At the third marked click of a sperm whale coda, predict the wait to click four among calls marked as having exactly four clicks. If opening order carries portable information, an ordered predictor should reduce error in both BAL→HEL and HEL→BAL compared with the same predictor preserving pace and imbalance magnitude. Order-independent pacing or a region-specific rule need not improve both directions. Caller and listener identities, cue arrival and recipient behavior are unknown. Selection on four marked clicks limits the forecast to their timing given eventual inclusion. [#1388](https://github.com/DenisSergeevitch/whales2human/pull/1388) estimated retrospective opening and ending associations on shared Mediterranean material. [#3956](https://github.com/DenisSergeevitch/whales2human/pull/3956) used the completed call to compare regions. [#2378](https://github.com/DenisSergeevitch/whales2human/pull/2378) predicted a two-gap mean in calls of five or more clicks. Their published conclusions were available before this plan.

## Inputs and reuse

Use the [S782M analyzed codas](../../SOURCES.md#s782m-mediterranean-dialects), SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Credit Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), and the Balearic and Hellenic survey teams. OSF W39RM, CC BY-SA 4.0. Only dates previously scored in [#1882](https://github.com/DenisSergeevitch/whales2human/pull/1882) or [#2512](https://github.com/DenisSergeevitch/whales2human/pull/2512) qualify. Reconstruct the [#3956 bridge](../recheck-s782m-shared-type-regional-rhythm-block-transfer/score.py) as follows.

Parse Gregorian year/month/day. For the bridge use nonempty loc, grpvar, file and codatype, and 3–10 clicks with finite positive decimal gaps. Drop every repeated exact gap vector within area and date. Keep a date for #1882 when two files in one area/date/repertoire share at least two (label, click count) cells with a call in each file. For #2512 restrict to four clicks before duplicate removal, require literal `clean` after removal, and require at least two calls in both files per shared cell. The lists must have 57 and 22 dates with the latter nested. Otherwise stop.

For prediction require BAL or HEL, a bridged date appearing in only one of those regions in the full table, nonblank repertoire and file, four clicks, trimmed case-folded `clean`, and three finite gaps of at least 15 ms. Exclude the 33 documented second marks by codanum from S782M, then retain the lowest codanum among exact decimal gap-vector duplicates within eligible area/date. Catalogue type labels, duration and inter-coda order do not enter either model.

## Scoring

Let `p=(ln(g1)+ln(g2))/2`, `d=ln(g2)-ln(g1)`, and target `ln(g3)` with gaps in seconds. Use `q=d` for the ordered model and `q=abs(d)` for its baseline. For each target take the closest single donor per opposite-area date by `abs(p-p') + abs(q-q')/2`, breaking ties by lowest codanum. From the five closest dates, ties by calendar date, predict the median of their five targets. Compute absolute log error on identical calls. Average calls within file (repertoire plus file code), files within date, then dates equally per direction. Gain is baseline minus ordered error.

Require at least eight eligible dates and five populated calendar years per area. In each direction report a paired interval from 10,000 resamples of sorted target years with replacement, taking as many years as observed, averaging all dates of drawn years with multiplicity. Use Python `random.Random(78253)` separately per direction and sorted draws 250 and 9750, one-based. Intervals condition on fitted donor data. Recompute after removing the busiest eligible date in each area separately (ties earliest), and on calls whose fifth donor distance is at most `ln(1.25)` for both models. Report this subset only with its coverage. Support requires gain at least 0.015 and lower bound above zero in both directions, plus positive gain after each busiest-date deletion. If either interval's upper bound is below 0.015 the bilateral target fails. Other outcomes are inconclusive.

Record exclusions, donors and all ties or losses privately. Independently rebuild the inventory, predictions and decision. This reuse gives no new progress-bar evidence.

```sh
python -I experiments/s782m-prefix-order-closing-gap-transfer/check.py INPUT/med.csv
```
