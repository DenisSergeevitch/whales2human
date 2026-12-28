# An early alignment recovered both final marks on 369 of 432 linked rows

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-masterpeak-pathsuffix-plan.md) · [Code](id-masterpeak-pathsuffix.py) · [Counts, omissions and examples](id-masterpeak-pathsuffix.csv)

After hiding the last two marks on both sides, a unique prefix alignment matched both endings on **369/432 issued links (85.4%)**, compared with **341/432 (78.9%)** using the first two starts. The prefix gained 29 and lost one. It matched at least one final mark on 414 versus 388 links (29 gains and three losses), and 783 versus 729 of 864 individual marks.

**The catalogue already used both complete recordings to select pairs.** Only estimation of the lag excludes the final two marks here. The selected links, row lengths and boundaries were supplied. This is a retrospective timing diagnostic with selection leakage. It cannot establish prospective performance on unpaired audio.

## Which rows changed?

| Recording date | Issued / eligible | Both, prefix | Both, first | Gained / lost | Any, prefix / first |
|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 89/94 | 79 | 73 | 6 / 0 | 84 / 79 |
| 2015-03-19 | 26/27 | 16 | 15 | 2 / 1 | 25 / 23 |
| 2015-03-31 | 238/254 | 202 | 186 | 16 / 0 | 227 / 213 |
| 2015-04-01 | 69/70 | 63 | 58 | 5 / 0 | 68 / 63 |
| 2016-05-12 | 10/10 | 9 | 9 | 0 / 0 | 10 / 10 |

Of 461 catalogue links, six reused an endpoint within a tag pair. Among the remaining 455, one had incomplete times, two were too short, one lacked two prefix matches and 19 had tied maximum alignments. Coverage was 432/455 (94.9%). Sixteen ties came from March 31. Omitting that date left 167 versus 155 both-hit cases among 194 issued links. Every single-date omission retained a net gain of 12 to 28.

Only seven issued links had **any unequal click indices** in the prefix alignment. Both endings matched on five versus three. The two gains were lines 1394/1488 and 2678/2748. On the other 425 equal-index links the result was 364 versus 338, with 27 gains and one loss. Most improvement occurred without changing index correspondence. A separate distinction is lag change. The 31 links moving by more than 1 ms were exactly those omitting the 1:1 pair. Both endpoints matched on 22 versus one there, and 347 versus 340 on the other 401 links. These subsets overlap. The CSV's shift, start and far panels condition on issuance.

## The four previously selected April examples

| Lines | Unique prefix pairs (A:B) | Final marks matched, prefix / first |
|---|---|---:|
| 2678/2748 | 1:2 2:3 3:4 | 2 / 0 |
| 2679/2749 | 2:2 3:3 | 1 / 1 |
| 2686/2756 | 1:1 2:2 3:3 | 2 / 0 |
| 2696/2766 | 2:2 3:3 | 2 / 0 |

For 2678/2748 the prefix alone supports the one-position shift seen in the [April triangle audit](id-masterpeak-pathshift.md). Here the competing-mark mask is off, so the 3:4 match participates. The two held-out matches support consistency of this timing offset. These four examples were chosen after inspecting the full patterns. Timing alone cannot establish which arrivals share a physical source.

## Replay and credits

Run `python3 -IB experiments/id-masterpeak-pathsuffix.py ../inputs/S19A/retagged.csv ../inputs/coda-pairs-62225543.csv`. Standard library only. Sweep possible minimum prefix lags and maximize increasing matches within a 2 ms range. Freeze the midrange lag on a unique optimum of at least two matches. A second dynamic program sweeping maximum lags verifies every optimum and tie. An ordered greedy check verifies the two-by-two suffix score at ±1 ms. Neither clock is shifted again.

[S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project and [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665), paired by [@lemonleks #3074](https://github.com/DenisSergeevitch/whales2human/pull/3074). [#3332](https://github.com/DenisSergeevitch/whales2human/pull/3332) predicted a hidden start from earlier series. This study uses two prefixes of the same selected link. An independent test needs candidate selection that never inspects the final arrivals.
