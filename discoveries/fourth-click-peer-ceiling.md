# T-28 rebuilt from S28V: the 7/19 score stands, and the full peer list still clears the original gates

Audit of [T-28](fourth-click-new-encounters.md) · parent [W04](fourth-click.md) · track [T-4590](https://github.com/DenisSergeevitch/whales2human/pull/4590) · owner @a-sido with Auto · [plan](../experiments/w04-peer-ceiling/plan.md) frozen in `0571d9bd68` before this audit opened the workbook.

This is an **exploratory audit** of spent Caribbean rows. It is a reproduction on the same table, not a biological replication.

## Closest result, shared encounters, rival

Closest result: T-28, **7 of 19** matched sharp openings reaching seven clicks against **0.33** expected from up to three mild peers.

Shared encounters: every S28V row outside the W04 launch comparison, 1981–1995 and 2018–2020. Those rows were already scored by T-28, the disjoint-peer audit [#1697](https://github.com/DenisSergeevitch/whales2human/pull/1697), and later W04 checks. S28V 2005–2016 overlaps S01 and was dropped, as in T-28.

The observation that separates the explanations: if the excess is a length contrast among slow-starting Caribbean codas, it remains when each sharp case is compared with every eligible mild peer on its date key, and among openings that already have a sixth click. If the published 0.33 is produced by the top-three restriction and by mild peers that almost always stop at five clicks, the full-list expectation rises and the restricted contrast shrinks or disappears.

## Result

The frozen T-28 counts **reproduced** from the pinned workbook. An independent reader found the same eligibility table and the same **7/19 versus 0.33** on nine date keys. The original "transfer holds" gates still pass.

The rival is only partly right. Using every mild peer within the same 1.15 gap rule raises the expectation from **0.33 to 0.84**. The observed count stays **7/19**. That full-list comparison still meets all four original T-28 hold gates: O − E = +6.16, O > E after dropping 16 May 2018, and five date keys up with none down. Among openings that already reached six clicks, sharp calls reached seven in **8/14**, against **11/40** mild calls. The five-click ceiling is real: 672 of 712 mild openings have exactly five clicks. It does not, on the pooled table, erase the length contrast. After [@sergey-nechaev's review](https://github.com/DenisSergeevitch/whales2human/pull/4590#pullrequestreview-6537133347), the same comparison inside a date key is weaker. On the four keys with both kinds of calls that reach six clicks, 6 of 11 sharp calls reach seven, against 4.39 expected from the share of the mild ones. Dealing each key's sevens to its calls at random, 200,000 times, seed `20261229`, gives 6 or more sharp sevens in 58% of deals. The other three sharp calls of six clicks or more are on 16 May 2018, where no mild call has six clicks. These rows show that sharp openings go past five clicks more often. They do not show that, once past five, they go on to seven more often. T-28 keeps its result, because its outcome is seven clicks. This reading is after the score and does not change the frozen T-28 gates.

The 2019–2020 survey files, kept as a labelled subset inside the spent table, had four sharp openings and none reached seven. Only two of those cases had a peer. That subset is underpowered by T-28's own floor and neither confirms nor fails T-28.

| Comparison, same 19 matched sharp cases | Observed | Expected | Original T-28 gates |
| --- | ---: | ---: | --- |
| Top three mild peers, the published T-28 score | 7/19 | 0.33 | holds |
| Every eligible mild peer | 7/19 | 0.84 | holds |
| Same-key unmatched, all 24 sharp openings | 8/24 | 9/425 mild | descriptive |
| Already at least six clicks | 8/14 sharp | 11/40 mild | descriptive |

## Counts at every level

| Step | Count |
| --- | ---: |
| Codas in S28V sheet `FULL` | 18,063 |
| Dropped: 2005–2016 | 8,625 |
| Outside the W04 launch comparison | 9,438 |
| Bad interval count | 3 |
| Duplicate view, gaps within 2 ms | 11 |
| Kept | 9,424 |
| Mild / sharp openings | 712 / 24 |
| Sharp reaching seven / mild reaching seven | 8/24 · 11/712 |
| Matched sharp cases / date keys | 19 / 9 |
| Top-three peer slots · distinct · reaching seven | 53 · 41 · 1 |
| Full-list distinct peers · reaching seven | 136 · 5 |
| Mild openings with exactly five clicks | 672 / 712 |
| Survey sharp openings reaching seven | 0 / 4 |

A date key is the recording date plus the location label. Individual whales are not identified. Ten of the 19 matched cases still carry `UNK`.

The five full-list mild sevens are `19810302`, `19900103`, `19900105`, `19900158` and `19900379`, the same IDs named on the T-28 page after the earlier full-list note.

## Date keys

| Date key | Sharp seven | Mild seven | Top-three matched | Full-list expected |
| --- | ---: | ---: | ---: | ---: |
| 1981-11-20 CAN | 1/4 | 4/33 | 1/4 vs 0 | 1/4 vs 0.32 |
| 1984-03-20 DOM | 0/1 | 0/19 | 0/1 vs 0 | 0/1 vs 0 |
| 1990-04-02 DOM | 1/2 | 1/81 | 1/2 vs 0 | 1/2 vs 0.04 |
| 1990-10-14 DOM | 2/4 | 3/50 | 2/3 vs 0.33 | 2/3 vs 0.47 |
| 2018-03-21 (blank) | 2/3 | 0/15 | 1/2 vs 0 | 1/2 vs 0 |
| 2018-05-13 DOM | 0/2 | 0/23 | 0/2 vs 0 | 0/2 vs 0 |
| 2018-05-16 (blank) | 2/3 | 0/8 | 2/3 vs 0 | 2/3 vs 0 |
| 2019-02-10 GRN | 0/1 | 1/8 | no peer | no peer |
| 2019-04-13 DOM | 0/1 | 0/8 | no peer | no peer |
| 2020-01-17 MNT | 0/1 | 0/92 | 0/1 vs 0 | 0/1 vs 0 |
| 2020-01-23 STV | 0/1 | 0/12 | no peer | no peer |
| 2020-02-21 DOM | 0/1 | 0/76 | 0/1 vs 0 | 0/1 vs 0 |

Leave-one-date-key-out O − E stays between +4.67 and +6.67 for the top-three score, and between +4.16 and +6.16 for the full list. The date-key bootstrap of the top-three O − E is [+2.67, +11.00], matching T-28.

Among openings with at least six clicks, the pooled sharp rate is higher, but two Watkins keys go the other way: Canouan 1981-11-20 is 1/4 sharp against 4/14 mild, and Dominica 1990-10-14 is 2/3 against 3/4. The four keys that have both kinds of calls with six clicks or more are those two, Dominica 1990-04-02 (1/1 against 1/1) and the blank-location key of 21 March 2018 (2/3 against 0/1). Together they are 6 of 11 sharp sevens against 4.39. The 2018 DSWP blank-location keys supply the pooled continuation contrast.

## What this does not change

The original T-28 claim remains a timing pattern in one annotated table. The source audio is still missing, so a coda-boundary convention is not excluded. Unit labels still cannot count independent groups. The 2018–2020 hits still come from two DSWP days. The 2019–2020 surveys still give no sharp seven. [#1697](https://github.com/DenisSergeevitch/whales2human/pull/1697) already showed that a disjoint pairing of the full peer list is sensitive to date; this audit scores the full-list mean, which was the pre-specified alternative, and that mean still clears T-28's own gates.

No listener is involved. The translation progress bar stays where it is. The README discovery table keeps the published 7/19 versus 0.33 wording, because the frozen score reproduced.

## Implementation check

The same scorer, run on S01 `DominicaCodas.csv` for 2005–2012, reproduced **4/11** sharp, **6/271** mild and **4/7 vs 1.00**. Duplicate cuts of `≤ 2 ms` and `< 2 ms`, and 7-decimal rounding of the gaps, left 11 duplicates and the same matched score.

A second implementation, [check.py](../experiments/w04-peer-ceiling/check.py), rebuilt the workbook without importing the scorer and recovered 18,063 → 9,424, 8/24 and 11/712, top-three 7/19 vs 0.333333, full-list 7/19 vs 0.840931, 136 distinct peers with 5 sevens, and 8/14 versus 11/40 among openings with at least six clicks.

The published [w04_transfer.py](../experiments/w04_transfer.py) replay, run after the independent score, printed the same T-28 eligibility and 7/19 vs 0.33.

## Reproduce

```sh
python3 -I experiments/w04-peer-ceiling/score.py "$D/S28V/rsos211737_si_002.xlsx" "$D/S01/DominicaCodas.csv"
python3 -I experiments/w04-peer-ceiling/check.py "$D/S28V/rsos211737_si_002.xlsx"
```

Inputs stay outside the repository. Derived counts above come from [S28V](../SOURCES.md#s28v-caribbean-repertoires), Vachon, Hersh, Rendell, Gero and Whitehead 2022, CC BY 4.0, with the Dominica Sperm Whale Project and the 2019–2020 survey teams. The S01 check uses Sharma et al. 2024 `DominicaCodas.csv`.

## How this could change

A re-annotation that splits any of the seven hits, a public recording of those codas, or a labelled survey sample with at least ten matched sharp cases could still move the claim. A new population that actually uses the W04 opening remains the transfer test T-28 named.

[Plan](../experiments/w04-peer-ceiling/plan.md) · [Replay](../experiments/w04-peer-ceiling/README.md) · [T-28](fourth-click-new-encounters.md)
