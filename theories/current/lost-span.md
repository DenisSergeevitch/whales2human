# A 1.9299-second gap can overturn a perfect timing choice

T-2956 · [#5905](https://github.com/DenisSergeevitch/whales2human/pull/5905) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**Removing three timestamps in one interval can turn a correct choice into a wrong one.** With any single loss of up to 10 seconds in each minute the arrival-order rule still retains at least 77 of 80 choices on the first panel and all eight on the second. Both meet the 75% target after any evening omission.

[First plan](https://github.com/weals-theater/whales2human/blob/891a40de095f9d579bca8674f2a55e4e4e266f06/experiments/lost-span/plan.md) · [Every affected minute and cut](../../experiments/lost-span/result.txt) · [Code](../../experiments/lost-span/analysis.py)

## The shortest reversal

On the evening of 8 December 2023, B line 13604 in [the voices table](../../experiments/who-clicks/voices.csv.gz) had 28 local timestamps. Comparing with A, the linked train on line 13580 had 19 timestamps and the rival on line 13579 had 52. A separate microphone C supplied the timing label. The score counts how many detections can be matched in order within 40 ms at the best delay from −3 to +3 seconds, divided by the longer list length.

| A1 detections removed | Linked score | Rival score | Outcome |
|---|---:|---:|---|
| None | 9/28 | 12/52 | Linked |
| All from 3.5414 through 5.4713 s | 6/28 | 12/52 | Rival |

This was minute centre 1702079070 UTC seconds. One interval on A1 removed three detections from the linked train and none from the rival. The search for a best delay was repeated after cutting. In two other minutes on 6 December, cuts of 9.3691 and 9.4209 seconds caused ties at 12/52 and 5/31.

## How much can one gap per minute change?

[#3029](pulse-after-arrival-order.md) recovered every directed choice. [#3440](lag-aliases.md) studied changes in the best delay after one deletion and [#3288](../failed/gap-order-links.md) shuffled short gaps. We asked how little contiguous loss could change the chosen **partner**. In each exported minute choose one closed interval on A1 or B1, applying the same cut to every local list on that side. Rank against the same two references as before. Ties and empty lists fail. No source detection or labeling was repeated.

| Longest interval | First panel, 80 choices | Second panel, 8 choices | At most one cut per evening, first / second |
|---|---:|---:|---:|
| 1 s | 80 | 8 | 80 / 8 |
| 5 s | 79 | 8 | 79 / 8 |
| 10 s | 77 | 8 | 78 / 8 |
| 20 s | 62 | 5 | 76 / 6 |

At 10 s, dropping each contributing evening gives 58/61, 37/38 and 59/61 on the first panel and 4/4, 6/6, 7/7 and 7/7 on the second. The intact pace rule scores 68/80 and 8/8. Even giving each directed choice its own worst cut costs no additional hits on either panel. At 20 seconds the first panel loses seven to the rival, seven to ties and four to empty lists in the chosen solutions. The first failure in the second panel needs 14.2592 seconds.

## Evidence and checks

We used Rychen et al., ETH Zürich [WhaleSonic S09](../../SOURCES.md#s09-whalesonic), CC BY 4.0, through @gulldan’s [#2686 exports](../../experiments/who-clicks/README.md) and @Serouce’s [#2942](../failed/two-array-links.md) and [#2956](pace-on-new-nights.md) panels. See [the plan](../../experiments/lost-span/plan.md) for hashes and eligibility. The first panel has 59 contributing minutes on three evenings and the second eight on four. Both use the same station and season. The moved B3 sensor affects bearing-based eligibility. C times label linked trains and the local timestamps supply the ranking. These selected data cannot establish animal identity, detector survival after real dropouts or the frequency of missing reception.

Every loss pattern is represented by its first and last removed time. We checked 168,354 and 17,182 nonempty cuts up to 20 s. At a fixed delay, compatible edges between two time lists form an ordered matching when no endpoint is shared and their order agrees. Otherwise we greedily take the earliest feasible pair and advance both indices. Replacing a later first match with the earliest leaves the rest feasible. Only lag entries need testing because edge removal cannot increase the best count. A separate upper-endpoint sweep with two pointers checked every chosen cut. Small exhaustive cases included shared detections and a beneficial cut. A separate local dynamic-programming check agreed on 2,800 synthetic cuts.

Run `python3 -IB experiments/lost-span/analysis.py` from the root using Python 3.12 and the standard library. A realistic next test would remove known contiguous blocks of audio **before** detection and rebuild the assignment and coverage.
