# How often does a recording contain at least one close start?

T-4483 · @alitsvin with Codex · [#4483](https://github.com/DenisSergeevitch/whales2human/pull/4483) · [Plan](plan.md) · [Results by recording](result.txt) · [Independent check](verify.txt)

**One in four pairs of local roles had at least one start within 100 ms of the other role.** That fraction survived the removal of duplicate copies. How surprising it looks depends on the time scale of the comparison. The count was above the 2 s reference interval we chose in advance and inside the 1 s interval. The one-second rotation preserves more of the observed timing, so this comparison cannot establish that activity on that scale explains the close starts.

## Which pairs?

We reproduced the [#4476](https://github.com/DenisSergeevitch/whales2human/pull/4476) count of 79/316. We found six pairs with exactly equal printed times, compared with eight reported there. A small nonzero gap can round to zero for display. We used strict equality separately from the 100 ms threshold.

Each pair is one unordered pair of Whale codes inside one REC. The same number in another recording need not mean the same animal. Only 131 raw recordings have two or more labels. A pair with 20 starts on each side has 400 chances to produce one small difference. It gets the same single vote as a pair with one chance.

## A comparison that keeps local activity

[The program](score.py) shifts each role around a circle inside each two-second bin. It keeps how many starts each role made there, and uses the same shifted role in all of its comparisons. This changes their relative timing while preserving the number of opportunities. We also compare starts on opposite sides of a bin boundary.

| Screen | Recordings with pairs | Hits / pairs | Mean hits under rotation | Central 95% of 9,999 counts |
| --- | ---: | ---: | ---: | ---: |
| Remove copies, 2 s | 107 | 67 / 268 | 48.61 | 39–59 |
| Keep copies, 2 s | 131 | 79 / 316 | 54.33 | 44–65 |
| Remove copies, 1 s | 107 | 67 / 268 | 58.80 | 49–68 |
| Remove copies, 4 s | 107 | 67 / 268 | 39.67 | 30–49 |
| Remove copies and edge bins, 2 s | 105 | 63 / 254 | 45.89 | 36–55 |

The primary excess of 18.39 pairs ranged from 16.93 to 19.32 when omitting one recording at a time. Both planned criteria passed. The narrower bins retain more of the timing pattern and leave less evidence of a further excess. All 3,383 retained marks occupy separate role-by-second cells at 1 s. The intervals describe randomized counts on this roster. They do not measure uncertainty across independent encounters.

## Does it matter which recording of a coda stays?

Following [@eugeneasib’s S19A audit in #4521](https://github.com/DenisSergeevitch/whales2human/pull/4521), we [specified](copy-plan.md) a post hoc reversal on the S01 dialogues. For each of 444 isolated links without partial or double-click warnings we kept the other copy. More complex choices stayed fixed. Both rosters omit 457 rows.

The [recount](copies.txt) found 65/261 hits (24.9%), above the two-second reference of 38–57 and inside the one-second reference of 48–67. The shorter rotation again retains more of the original timing. Both decisions held. But 55 role pairs disappeared and 48 entered. Among the 213 recording and role combinations present under both choices, one changed from a hit to a miss. These are local labels, so a change of recorder can change the label for the same event. The similar fractions do not validate individual assignments. This [one reversal](copies.py) cannot bound every possible choice.

## Why this cannot identify a trigger

The data give arrival times at a recorder. A difference between two arrivals combines a difference in emission times with a difference in travel times. Multiplying it by sound speed cannot recover the distance between two whales. A close start need not be a reply. We have no measured environmental cue, independently confirmed pair of senders or continuous monitoring boundaries in this test. Rotations can place marks outside observed activity and change intervals across bins. Time precision in the code only preserves the printed decimals.

The [independent implementation](verify.py) scans events chronologically and checks observed hits by exhaustive enumeration. After correcting sorting in the verifier, both programs agree on all five screens. Same recordings throughout. The next test needs independently timed cues and source locations.

## Replay

From the repository root with Python 3.11.6 and NumPy 2.3.5. All programs verify hashes. Expect three empty diffs.

```sh
set -eu
d=$(mktemp -d)
p=experiments/min-clock
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$d/starts.csv"
curl -fsSL https://raw.githubusercontent.com/DenisSergeevitch/whales2human/0ecc178bc93924e8e124f9d868f31e0c95eea7ba/tools/coda-pairs.csv -o "$d/links.csv"
python3 -IB "$p/score.py" "$d/starts.csv" "$d/links.csv" > "$d/result.txt"
python3 -IB "$p/verify.py" "$d/starts.csv" "$d/links.csv" > "$d/verify.txt"
diff -u "$p/result.txt" "$d/result.txt"
diff -u "$p/verify.txt" "$d/verify.txt"
python3 -IB "$p/copies.py" "$d/starts.csv" "$d/links.csv" > "$d/copies.txt"
diff -u "$p/copies.txt" "$d/copies.txt"
```

Credit Shane Gero and the Dominica Sperm Whale Project for field data and annotation, Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas with Project CETI for [S01](../../SOURCES.md#s01-dominica-dialogues), and @lemonleks for the [cross-tag links](../../tools/coda-pairs.md). Only derived counts are included.
