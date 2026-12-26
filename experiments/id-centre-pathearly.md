# An early clock retrieves 183 confirmed catalogue links on three later panels

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-centre-pathearly-plan.md) · [Code](id-centre-pathearly.py) · [Coverage and decisions](id-centre-pathearly.csv) · [Recording splits](id-centre-pathearly.split.csv)

Of 455 unique catalogue queries, 281 had a later A and only 223 also had a later B partner. All 223 appeared in the one-second windows. Nearest time agreed on 205 and disagreed on 18. Prefix alignment agreed on all 211 issued choices. Confirmation retained 183, including **45 on April 29 and 30 on April 1**. This meets the two-date criterion outside March 31. No unique links tested transfer on March 19 or May 12 with both sides late.

| Date | Unique | Late A | Late A and B | Singletons | Nearest agree | Prefix agree | Confirmed |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 94 | 55 | 55 | 47 | 55 | 53 | 45 |
| 2015-03-19 | 27 | 22 | 0 | 0 | 0 | 0 | 0 |
| 2015-03-31 | 254 | 147 | 133 | 75 | 118 | 123 | 108 |
| 2015-04-01 | 70 | 57 | 35 | 6 | 32 | 35 | 30 |
| 2016-05-12 | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| All | 455 | 281 | 223 | 128 | 205 | 211 | 183 |
| Except March 31 | 201 | 134 | 90 | 53 | 87 | 88 | 75 |

## Where support disappears

Five of seven clocks calibrated. On March 19 sw078a/b had no votes and sw078a/c had too little support. All 22 later unique A queries that lacked calibration on that date also had an early B partner. The CSV accounts for early or trimmed B before clock failure to avoid counting the same query twice. A further 14 B partners on March 31 and 22 on April 1 were early. None of the 58 later unique queries with an early partner produced a candidate. The timing separation leaves little opportunity to test rejection against substitutes.

Across all 977 A-line × B-tag slots, 395 A rows fell in training and 582 in testing. No row needed boundary trimming on either side. Of those 582 queries, 330 had a calibrated clock and 225 found candidates. Six ambiguous queries were late, one issued by prefix and none confirmed. Among 295 later unlisted queries only one found candidates and none issued by prefix. Unlisted rows have no verified negative label.

## Fixed early bank

Order each tag's recordings independently by minimum Decimal TsTo then REC. Allocate the first floor(nREC/2) recordings to calibration. From the remaining recordings admit only starts strictly after the maximum training TsTo + Duration on that tag. In contrast with [both-recording exclusion](id-centre-pathboth.md), all votes use early A and early B rows. The [clock rule](id-centre-pathblind.md) keeps a unique modal nearest-second bin with at least three votes from three or more lines per side. Each vote requires at least three retained prefix marks on both sides and agreement within 2 ms on each of the first two intervals. Use the median unrounded offset.

Each later A searches all later B starts within ±1 s. Use nearest time with ties withheld and the frozen [prefix and two-click confirmation](id-centre-pathabsent.md). Consult #3074 only after prediction. The retrospective split uses both complete REC inventories. Chronology holds separately on each clock. Independent synchronization would be needed to guarantee a shared physical cutoff. Full-series timing informed catalogue selection. No identity or field error estimate follows.

Run from the repository root with [the pinned inputs](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) at S19A/retagged.csv and coda-pairs-62225543.csv under INPUTS. Standard library only, input and driver hashes verified.

```sh
python3 -IB experiments/id-centre-pathearly.py INPUTS experiments/id-centre-pathblind.py experiments/id-centre-pathboth.py
```
