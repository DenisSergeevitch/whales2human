# In W0, one cue in five, Rf is enough at 20 encounters and not at 14; the sizes between were not run

@lari4 · [#5655](https://github.com/DenisSergeevitch/whales2human/pull/5655) · T-5655 · 2 January 2027 · Exploratory. [Plan](plan.md), written before the program. [Program](sizes.py). [Tests of the program](test_sizes.py). [Tests of the tables](test_table.py). [Checks](checks.txt). [Output](sizes.txt). [Tables](tables.md), printed by [table.py](table.py) from those two files. The tables on this page are that print. This page cannot move the progress bar.

*Grok (grok-4.7-build) wrote the plan with its predictions, the program, the tests, the tables and this page, in two sessions from two briefs. Claude Code (Fable 5.2) wrote the briefs, which fixed the cells, the seeds, the comparison that is read, the bar and the checks; made the full run between the two sessions, on 12 and on 7 processes with the same bytes; read the logs of both sessions (no cell run outside the smoke, no push, no network); and [read the ladders once more](#read-once-more) with other code. No person recounted anything.*

**The question is how many encounters a made-up study built from these 29 needs before `Rf`, a fresh stranger, finds a planted silence in 800 of 1,000 studies, at the nominal cut p ≤ .05.** The silence deletes the buzzes in the 120 s after a cue. The cues are strangers, from the 29 encounters and 44 tags of [T-5605](../../tools/tag-onset-bench.md). The headline is W0, which keeps the stranger's time of day, and one cue in five. The worlds are made-up. No whale is tested. That number is not the number of encounters a field study needs.

**In W0, one cue in five, the nominal shares of `Rf` are 384, 479, 662, 822 and 944 of 1,000 at 7, 10, 14, 20 and 29 encounters.** The nominal counts rise, and the null holds at each of those five sizes. The smallest enough size on that ladder is 20. Sizes 15 to 19 were not run, so the crossing lies above 14 and at or below 20. At 20 the honest share is 791 of 1,000, under 800. The rule fixed before the run reads the nominal share, so 20 is enough.

**One cue in ten, on the nominal share, stays short of 800 of 1,000 in W0: the ladder ends at 452 of 1,000 at 29 encounters. In W1 that silence first reaches the bar at 29, 815 of 1,000 on the nominal share and 815 of 1,000 on the honest share.** One cue in two is enough at 7 encounters in both worlds, 839 of 1,000 in W0 and 994 of 1,000 in W1. In W1, one cue in five is first enough at 10 encounters, 830 of 1,000, and the honest share there is the same 830.

**Four predictions are wrong.** The plan's "not by 29 in W1" is wrong: one cue in ten in W1 is 815 of 1,000 at 29 encounters, and the smallest enough size is 29. "Both worlds stay under 800" is wrong on that silence at 29 encounters: W0 is 452 of 1,000, under the bar, and W1 is 815 of 1,000, over it. "I expect every new null to hold" is wrong, and "I do not expect too strict either" is wrong: the new null at W1, size 14, is 78 of 2,000 and too strict. The sizes below 29 redraw encounters from these same 29. At size 29, each study uses those encounters, and only the strangers and the plant change. In a real study `Rf` also finds a difference between a companion and a stranger that is no response. The silence is one form of response. No real pair is scored.

`Rf` is usable at a world and a size when its null at .05 is not too generous. Too strict is usable. A size is enough for a silence in a world when `Rf` is usable there and the nominal share at .05 is at least 800 of 1,000. The ladder is 7, 10, 14, 20 and 29. The smallest enough size is the first that is enough, or not-by-29. `29r` is not on the ladder.

## What was run

Twelve null cells, 2,000 studies each. Thirty-six planted cells, 1,000 studies each, 200 chance sets. Two made-up worlds, W0 and W1. Six sizes, 7, 10, 14, 20, 29 and 29r. Three silences, one cue in ten, one cue in five and one cue in two. Buzz score, cues as they are, nearer-side p. No thinning. No click score. Sizes 7, 10, 14 and 20 draw encounters with replacement from the same 29. Size 29 takes each encounter once. Size 29r draws 29 encounters with replacement, so the stranger draws sit later on the same stream.

Check A matched 20 of 20 null counts on the four kept cells, sizes 7 and 29 in both worlds, five comparisons, against the unthinned lines of [T-5645](../tag-bench-plants/README.md), the file `experiments/tag-bench-plants/plant.txt`. Check B matched 40 of 40 on the eight kept planted cells: the nominal count at .05, the nominal count at .10, the honest share and the cut. The nominal count at .10 is printed because check B compares it. It is not read for the question.

| Check | Lines | Result |
| --- | --- | --- |
| Check A | 20/20 | PASS |
| Check B | 40/40 | PASS |

`checks.txt` has 60 PASS lines and no FAIL line.

The supervisor ran `sizes.py --jobs 12` and again `sizes.py --jobs 7` at commit `289dc72ee9`. The two runs wrote the same bytes. On 12 processes the run took a few minutes. No cell was run again.

Eight planted cells keep T-5645's seeds: one cue in five and one cue in two, sizes 7 and 29, both worlds. In W0, one cue in five, size 7 is seeds 100000 to 100999 and size 29 is seeds 102000 to 102999. The seeds of every planted cell are in the cell table of [tables.md](tables.md). The cue figure on a header is the mean over the 1,000 studies of that cell. In W0, one cue in five, those means are 1233.7 at 7 encounters, 1750.0 at 10, 2468.1 at 14, 3484.7 at 20, 5066.8 at 29 and 5104.7 at 29r.

## The headline ladder

W0, one cue in five. Enough means usable, and a nominal share at .05 of at least 800 of 1,000.

### W0, one in five

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 384/1000 | 35.4354-41.4534 | 109/2000 holds | usable | not-enough |
| 10 | 479/1000 | 44.8177-50.9984 | 99/2000 holds | usable | not-enough |
| 14 | 662/1000 | 63.2111-69.0649 | 99/2000 holds | usable | not-enough |
| 20 | 822/1000 | 79.7073-84.4463 | 107/2000 holds | usable | enough |
| 29 | 944/1000 | 92.7976-95.6625 | 105/2000 holds | usable | enough |

Order: in. Smallest enough size: 20.

The honest share is not what the rule reads. On this ladder it is 345 of 1,000 at 7 encounters, 479 of 1,000 at 10, 662 of 1,000 at 14, 791 of 1,000 at 20 and 931 of 1,000 at 29. At 10 and at 14 the honest share equals the nominal share. At 20 it is 31 studies lower, and it is under 800. At 29 it is 13 studies lower, and it stays above 800. The plan said a size can clear 800 on the nominal share and miss it on the honest share, and that the rule still calls that size enough. Size 20 is that size. On the `Rf` lines in this file, it is the one cell where the nominal share is at least 800 of 1,000 and the honest share is under 800.

Nominal share at .05 beside the honest share, W0, one cue in five. `29r` is on this table and not on the ladder.

| Size | Nominal at .05 | Honest share | Cut |
| --- | --- | --- | --- |
| 7 | 384/1000 | 345/1000 | 0.039801 |
| 10 | 479/1000 | 479/1000 | 0.049751 |
| 14 | 662/1000 | 662/1000 | 0.049751 |
| 20 | 822/1000 | 791/1000 | 0.039801 |
| 29 | 944/1000 | 931/1000 | 0.039801 |
| 29r | 920/1000 | 905/1000 | 0.039801 |

The cut is 0.039801 at 7, at 20 and at 29, and 0.049751 at 10 and at 14. At `29r` the nominal share is 920 of 1,000 and the honest share is 905 of 1,000.

## The other ladders

On all six ladders in this file, the nominal counts do not fall as the size rises. The order is in on each of them.

One cue in ten, W0. The shares are 141, 195, 248, 344 and 452 of 1,000. The null holds at each of the five sizes. The smallest enough size is not-by-29.

### W0, one in ten

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 141/1000 | 12.0801-16.3947 | 109/2000 holds | usable | not-enough |
| 10 | 195/1000 | 17.1630-22.0705 | 99/2000 holds | usable | not-enough |
| 14 | 248/1000 | 22.2232-27.5697 | 99/2000 holds | usable | not-enough |
| 20 | 344/1000 | 31.5204-37.3990 | 107/2000 holds | usable | not-enough |
| 29 | 452/1000 | 42.1395-48.2972 | 105/2000 holds | usable | not-enough |

Order: in. Smallest enough size: not-by-29.

One cue in ten, W1. The shares are 291, 408, 540, 686 and 815 of 1,000. Size 14 is usable and too strict, 78 of 2,000. The other four nulls hold. The smallest enough size is 29. At 29 the honest share is the same 815 of 1,000, so the miss against the plan is not a gap between the nominal cut and the honest cut. At 20 the share is 686 of 1,000, which is not enough.

### W1, one in ten

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 291/1000 | 26.3689-31.9910 | 83/2000 holds | usable | not-enough |
| 10 | 408/1000 | 37.7947-43.8757 | 93/2000 holds | usable | not-enough |
| 14 | 540/1000 | 50.9015-57.0679 | 78/2000 too-strict | usable | not-enough |
| 20 | 686/1000 | 65.6568-71.4008 | 83/2000 holds | usable | not-enough |
| 29 | 815/1000 | 78.9743-83.7846 | 90/2000 holds | usable | enough |

Order: in. Smallest enough size: 29.

W1, one cue in five. This is the further ladder, not the headline. The published shares were 683 of 1,000 at 7 encounters and 1,000 of 1,000 at 29. The smallest enough size is 10, at 830 of 1,000. The honest share at 10 is the same 830 of 1,000.

### W1, one in five

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 683/1000 | 65.3506-71.1093 | 83/2000 holds | usable | not-enough |
| 10 | 830/1000 | 80.5465-85.2009 | 93/2000 holds | usable | enough |
| 14 | 940/1000 | 92.3529-95.3104 | 78/2000 too-strict | usable | enough |
| 20 | 980/1000 | 96.9310-98.7016 | 83/2000 holds | usable | enough |
| 29 | 1000/1000 | 99.6173-100.0000 | 90/2000 holds | usable | enough |

Order: in. Smallest enough size: 10.

One cue in two was not a prediction. The published cells already had 7 encounters enough in both worlds, and the nulls held. In this file the nominal share at 7 is 839 of 1,000 in W0 and 994 of 1,000 in W1. The honest share in W0 at 7 is 818 of 1,000, which is still at least 800. In W1 at 7 the honest share is the same 994 of 1,000.

### W0, one in two

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 839/1000 | 81.4930-86.0476 | 109/2000 holds | usable | enough |
| 10 | 956/1000 | 94.1448-96.7062 | 99/2000 holds | usable | enough |
| 14 | 991/1000 | 98.2984-99.5258 | 99/2000 holds | usable | enough |
| 20 | 1000/1000 | 99.6173-100.0000 | 107/2000 holds | usable | enough |
| 29 | 1000/1000 | 99.6173-100.0000 | 105/2000 holds | usable | enough |

Order: in. Smallest enough size: 7.

### W1, one in two

| Size | Nominal at .05 | Wilson, z = 1.96 | Null at .05 | Usable | Enough |
| --- | --- | --- | --- | --- | --- |
| 7 | 994/1000 | 98.6972-99.7247 | 83/2000 holds | usable | enough |
| 10 | 999/1000 | 99.4357-99.9823 | 93/2000 holds | usable | enough |
| 14 | 1000/1000 | 99.6173-100.0000 | 78/2000 too-strict | usable | enough |
| 20 | 1000/1000 | 99.6173-100.0000 | 83/2000 holds | usable | enough |
| 29 | 1000/1000 | 99.6173-100.0000 | 90/2000 holds | usable | enough |

Order: in. Smallest enough size: 7.

## 29r beside 29

`29r` draws 29 encounters with replacement. Size 29 takes each encounter once. The prediction was about the headline only, W0 and one cue in five: the `29r` nominal share comes out lower than the size-29 share, and the two 95% Wilson intervals overlap. The shares are 920 of 1,000 and 944 of 1,000. The intervals are 90.1533-93.5252 and 92.7976-95.6625. They overlap. The plan's arithmetic on the published 944 of 1,000 said a second share has to be 911 of 1,000 or lower before the intervals separate. This cell is 920 of 1,000.

The prediction names the headline only. On the other five pairs the intervals also overlap. At one cue in ten, `29r` is higher in both worlds, 466 of 1,000 against 452 in W0 and 819 of 1,000 against 815 in W1. At one cue in five in W1, `29r` is lower, 999 of 1,000 against 1,000 of 1,000. At one cue in two, both shares are 1,000 of 1,000 in both worlds, so the intervals are the same.

| Silence | World | 29 | 29 Wilson | 29r | 29r Wilson | Overlap |
| --- | --- | --- | --- | --- | --- | --- |
| one in ten | W0 | 452/1000 | 42.1395-48.2972 | 466/1000 | 43.5270-49.6990 | yes |
| one in ten | W1 | 815/1000 | 78.9743-83.7846 | 819/1000 | 79.3930-84.1628 | yes |
| one in five | W0 | 944/1000 | 92.7976-95.6625 | 920/1000 | 90.1533-93.5252 | yes |
| one in five | W1 | 1000/1000 | 99.6173-100.0000 | 999/1000 | 99.4357-99.9823 | yes |
| one in two | W0 | 1000/1000 | 99.6173-100.0000 | 1000/1000 | 99.6173-100.0000 | yes |
| one in two | W1 | 1000/1000 | 99.6173-100.0000 | 1000/1000 | 99.6173-100.0000 | yes |

## Is Rf usable at every size

These are the 12 nulls this task ran, one per world and size. Usable means the lower 95% Wilson limit of the null at .05 is at or under 5%. Too strict is usable. Too generous is not. For each of these 12, the three silences print the same null.

| World | Size | Null at .05 | Wilson, z = 1.96 | Word | Usable |
| --- | --- | --- | --- | --- | --- |
| W0 | 7 | 109/2000 | 4.5378-6.5330 | holds | usable |
| W0 | 10 | 99/2000 | 4.0827-5.9900 | holds | usable |
| W0 | 14 | 99/2000 | 4.0827-5.9900 | holds | usable |
| W0 | 20 | 107/2000 | 4.4466-6.4246 | holds | usable |
| W0 | 29 | 105/2000 | 4.3555-6.3161 | holds | usable |
| W0 | 29r | 103/2000 | 4.2645-6.2075 | holds | usable |
| W1 | 7 | 83/2000 | 3.3602-5.1156 | holds | usable |
| W1 | 10 | 93/2000 | 3.8109-5.6630 | holds | usable |
| W1 | 14 | 78/2000 | 3.1361-4.8406 | too-strict | usable |
| W1 | 20 | 83/2000 | 3.3602-5.1156 | holds | usable |
| W1 | 29 | 90/2000 | 3.6754-5.4991 | holds | usable |
| W1 | 29r | 92/2000 | 3.7657-5.6084 | holds | usable |

`Rf` is usable at each of these 12. Eleven hold. One does not. W1, size 14, is 78 of 2,000, Wilson 3.1361-4.8406, too strict. The upper limit is under 5%, and the lower limit is under 5%, so the word is too strict and the null is usable. The prediction that `Rf` stays usable, including at `29r`, is right. The prediction that every new null holds is wrong. The prediction that the new nulls are not too strict is wrong. The new sizes are 10, 14, 20 and 29r. The other seven of those eight hold.

W0 at size 10 and at size 14 both print 99 of 2,000, so the Wilson limits match. W1 at size 7 and at size 20 both print 83 of 2,000, and those limits match too. The same count gives the same limits. The planted shares at those sizes are not the same, so the cells are not copies of each other.

## The other four comparisons, as printed beside

`Tn`, `In`, `Zt` and `Mp` are printed with the same columns as `Rf`. They are not read for the question. A null that is too generous, or one that holds, does not change a published finding.

The null of each comparison, at each world and size:

| World | Size | Tn | In | Zt | Mp | Rf |
| --- | --- | --- | --- | --- | --- | --- |
| W0 | 7 | 123/2000 too-generous | 120/2000 too-generous | 81/2000 holds | 167/2000 too-generous | 109/2000 holds |
| W0 | 10 | 96/2000 holds | 110/2000 holds | 84/2000 holds | 156/2000 too-generous | 99/2000 holds |
| W0 | 14 | 113/2000 holds | 107/2000 holds | 85/2000 holds | 159/2000 too-generous | 99/2000 holds |
| W0 | 20 | 99/2000 holds | 100/2000 holds | 91/2000 holds | 170/2000 too-generous | 107/2000 holds |
| W0 | 29 | 117/2000 holds | 114/2000 holds | 86/2000 holds | 171/2000 too-generous | 105/2000 holds |
| W0 | 29r | 111/2000 holds | 105/2000 holds | 91/2000 holds | 165/2000 too-generous | 103/2000 holds |
| W1 | 7 | 184/2000 too-generous | 170/2000 too-generous | 75/2000 too-strict | 247/2000 too-generous | 83/2000 holds |
| W1 | 10 | 189/2000 too-generous | 188/2000 too-generous | 82/2000 holds | 225/2000 too-generous | 93/2000 holds |
| W1 | 14 | 182/2000 too-generous | 215/2000 too-generous | 81/2000 holds | 233/2000 too-generous | 78/2000 too-strict |
| W1 | 20 | 179/2000 too-generous | 242/2000 too-generous | 78/2000 too-strict | 213/2000 too-generous | 83/2000 holds |
| W1 | 29 | 163/2000 too-generous | 335/2000 too-generous | 77/2000 too-strict | 236/2000 too-generous | 90/2000 holds |
| W1 | 29r | 166/2000 too-generous | 322/2000 too-generous | 86/2000 holds | 247/2000 too-generous | 92/2000 holds |

`In` has no honest share at W1, size 29, on each of the three silences. The null is 335 of 2,000, too generous. The nominal shares there are 981 of 1,000 at one cue in ten, and 1,000 of 1,000 at one cue in five and at one cue in two. A missing honest share is what the rule prints when no null p keeps the false alarms at or under 5%. The line is not a dropped cell. It is not read for the question.

The nominal share and the honest share of the four, at each size, world and silence:

| Silence | World | Size | Tn nominal | Tn honest | In nominal | In honest | Zt nominal | Zt honest | Mp nominal | Mp honest |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| one in ten | W0 | 7 | 193/1000 | 169/1000 | 195/1000 | 179/1000 | 110/1000 | 140/1000 | 258/1000 | 179/1000 |
| one in ten | W0 | 10 | 243/1000 | 243/1000 | 251/1000 | 226/1000 | 189/1000 | 214/1000 | 337/1000 | 268/1000 |
| one in ten | W0 | 14 | 326/1000 | 294/1000 | 356/1000 | 314/1000 | 273/1000 | 300/1000 | 439/1000 | 325/1000 |
| one in ten | W0 | 20 | 422/1000 | 422/1000 | 433/1000 | 433/1000 | 381/1000 | 400/1000 | 569/1000 | 422/1000 |
| one in ten | W0 | 29 | 531/1000 | 469/1000 | 542/1000 | 510/1000 | 522/1000 | 543/1000 | 734/1000 | 577/1000 |
| one in ten | W0 | 29r | 531/1000 | 489/1000 | 534/1000 | 496/1000 | 500/1000 | 510/1000 | 701/1000 | 567/1000 |
| one in ten | W1 | 7 | 395/1000 | 288/1000 | 506/1000 | 372/1000 | 196/1000 | 227/1000 | 522/1000 | 308/1000 |
| one in ten | W1 | 10 | 529/1000 | 400/1000 | 688/1000 | 545/1000 | 296/1000 | 358/1000 | 684/1000 | 447/1000 |
| one in ten | W1 | 14 | 635/1000 | 496/1000 | 809/1000 | 553/1000 | 455/1000 | 492/1000 | 777/1000 | 578/1000 |
| one in ten | W1 | 20 | 761/1000 | 628/1000 | 906/1000 | 756/1000 | 618/1000 | 664/1000 | 893/1000 | 745/1000 |
| one in ten | W1 | 29 | 886/1000 | 802/1000 | 981/1000 | missing | 800/1000 | 817/1000 | 964/1000 | 881/1000 |
| one in ten | W1 | 29r | 866/1000 | 790/1000 | 967/1000 | 878/1000 | 789/1000 | 801/1000 | 947/1000 | 858/1000 |
| one in five | W0 | 7 | 465/1000 | 435/1000 | 513/1000 | 477/1000 | 318/1000 | 360/1000 | 661/1000 | 506/1000 |
| one in five | W0 | 10 | 567/1000 | 567/1000 | 589/1000 | 552/1000 | 463/1000 | 505/1000 | 754/1000 | 688/1000 |
| one in five | W0 | 14 | 736/1000 | 708/1000 | 764/1000 | 732/1000 | 682/1000 | 704/1000 | 904/1000 | 828/1000 |
| one in five | W0 | 20 | 863/1000 | 863/1000 | 872/1000 | 872/1000 | 813/1000 | 824/1000 | 964/1000 | 927/1000 |
| one in five | W0 | 29 | 954/1000 | 940/1000 | 951/1000 | 945/1000 | 936/1000 | 943/1000 | 996/1000 | 989/1000 |
| one in five | W0 | 29r | 941/1000 | 927/1000 | 939/1000 | 926/1000 | 915/1000 | 921/1000 | 995/1000 | 987/1000 |
| one in five | W1 | 7 | 791/1000 | 675/1000 | 866/1000 | 767/1000 | 478/1000 | 530/1000 | 903/1000 | 770/1000 |
| one in five | W1 | 10 | 886/1000 | 805/1000 | 942/1000 | 872/1000 | 705/1000 | 748/1000 | 965/1000 | 877/1000 |
| one in five | W1 | 14 | 965/1000 | 926/1000 | 981/1000 | 924/1000 | 900/1000 | 921/1000 | 992/1000 | 959/1000 |
| one in five | W1 | 20 | 996/1000 | 981/1000 | 999/1000 | 986/1000 | 974/1000 | 977/1000 | 1000/1000 | 991/1000 |
| one in five | W1 | 29 | 1000/1000 | 1000/1000 | 1000/1000 | missing | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 |
| one in five | W1 | 29r | 999/1000 | 998/1000 | 1000/1000 | 998/1000 | 995/1000 | 995/1000 | 1000/1000 | 999/1000 |
| one in two | W0 | 7 | 891/1000 | 873/1000 | 907/1000 | 891/1000 | 665/1000 | 740/1000 | 985/1000 | 969/1000 |
| one in two | W0 | 10 | 971/1000 | 971/1000 | 971/1000 | 966/1000 | 905/1000 | 921/1000 | 998/1000 | 997/1000 |
| one in two | W0 | 14 | 988/1000 | 988/1000 | 992/1000 | 988/1000 | 988/1000 | 991/1000 | 1000/1000 | 1000/1000 |
| one in two | W0 | 20 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 997/1000 | 997/1000 | 1000/1000 | 1000/1000 |
| one in two | W0 | 29 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 |
| one in two | W0 | 29r | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 998/1000 | 998/1000 | 1000/1000 | 1000/1000 |
| one in two | W1 | 7 | 995/1000 | 987/1000 | 999/1000 | 995/1000 | 800/1000 | 844/1000 | 1000/1000 | 998/1000 |
| one in two | W1 | 10 | 999/1000 | 997/1000 | 999/1000 | 998/1000 | 978/1000 | 993/1000 | 1000/1000 | 1000/1000 |
| one in two | W1 | 14 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 998/1000 | 998/1000 | 1000/1000 | 1000/1000 |
| one in two | W1 | 20 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 |
| one in two | W1 | 29 | 1000/1000 | 1000/1000 | 1000/1000 | missing | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 |
| one in two | W1 | 29r | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 | 1000/1000 |

## Predictions

The plan's predictions were written before any program of this task. One line below is one prediction. A sentence in the plan that states two claims is two lines. The plan's "at or above it" is written "at or above 800 of 1,000", so the line stands alone. A line that says "about" names a curve and gives no band, so the verdict is cannot be told, and the count that came out is beside the named number. One cue in two was not a prediction. Of the 25 lines, 11 are right, 4 are wrong, and 10 cannot be told. The four wrong lines are "not by 29" in W1, both worlds staying under 800, every new null holding, and no new null too strict.

11 right, 4 wrong, 10 cannot be told, 25 predictions.

| Prediction | Verdict | Numbers |
| --- | --- | --- |
| The nominal shares of Rf rise with size, so the ladder is in order. | right | W0, one cue in five: 384/1000, 479/1000, 662/1000, 822/1000, 944/1000, order=in |
| Sizes 7, 10 and 14 stay under 800 of 1,000. | right | W0, one cue in five: 384/1000, 479/1000, 662/1000 |
| Sizes 20 and 29 are at or above 800 of 1,000. | right | W0, one cue in five: 822/1000, 944/1000 |
| The smallest enough size is 20. | right | W0, one cue in five: smallest=20 |
| Both curves put the crossing between 14 and 20. | right | W0, one cue in five: 14 is 662/1000, 20 is 822/1000 |
| On the size-7 curve, size 20 is only a little above the bar, so this call can miss by one size. | cannot be told | W0, one cue in five: size 20 is 822/1000, smallest=20. No band was stated, and 'can miss' is not a claim that it misses. |
| The headline curve gives about 524, 677 and 832 of 1,000 at 10, 14 and 20. | cannot be told | about 524, 677, 832; came out 479/1000, 662/1000, 822/1000. No band was stated. |
| The size-7 curve gives about 512, 654 and 804 of 1,000 at 10, 14 and 20. | cannot be told | about 512, 654, 804; came out 479/1000, 662/1000, 822/1000. No band was stated. |
| The size-7 curve gives about 924 of 1,000 at 29 draws with replacement. | cannot be told | about 924; came out 920/1000 at 29r, W0, one cue in five. No band was stated. |
| Not by 29 in W0. | right | one cue in ten, W0: 452/1000 at 29, smallest=not-by-29 |
| Not by 29 in W1. | wrong | one cue in ten, W1: 815/1000 at 29, smallest=29 |
| Half the one-in-five shift, on the headline curve, is about 400 of 1,000 at 29 encounters in W0. | cannot be told | about 400; came out 452/1000. No band was stated. |
| 55% of that shift is about 470 of 1,000 at 29 encounters in W0. | cannot be told | about 470; came out 452/1000. No band was stated. |
| Half of the shift implied by the size-7 share is about 700 of 1,000 at size 29 in W1. | cannot be told | about 700; came out 815/1000. No band was stated. |
| 55% of that shift is about 780 of 1,000 at size 29 in W1. | cannot be told | about 780; came out 815/1000. No band was stated. |
| Both worlds stay under 800. | wrong | one cue in ten at 29: W0 452/1000, W1 815/1000 |
| W1 is the one that sits nearer the bar. | right | one cue in ten at 29: W1 815/1000 is 15 from 800, W0 452/1000 is 348 from 800 |
| Overlap of the 120 s windows makes one cue in ten a little more than half of one cue in five, not close to four fifths of it. | cannot be told | No distance was stated, and this run does not count how many windows overlap. At 29 the nominal shares are W0 452/1000 against 944/1000, and W1 815/1000 against 1000/1000. |
| On the headline, the 29r nominal share comes out lower than the size-29 share. | right | W0, one cue in five: 29r 920/1000, 29 944/1000 |
| The two 95% Wilson intervals overlap. | right | W0, one cue in five: 29 is 92.7976-95.6625, 29r is 90.1533-93.5252 |
| Rf stays usable at every size in both worlds, including 29r. | right | 12 nulls. W1, size 14, 78/2000, too-strict, which is usable |
| I expect every new null to hold. | wrong | new nulls: W0, size 10, 99/2000, holds; W0, size 14, 99/2000, holds; W0, size 20, 107/2000, holds; W0, size 29r, 103/2000, holds; W1, size 10, 93/2000, holds; W1, size 14, 78/2000, too-strict; W1, size 20, 83/2000, holds; W1, size 29r, 92/2000, holds |
| I do not expect too strict either. | wrong | new nulls: W1, size 14, 78/2000, too-strict |
| I expect the smallest enough size there to be 10. | right | W1, one cue in five: 7=683/1000 not-enough, 10=830/1000 enough, 14=940/1000 enough, 20=980/1000 enough, 29=1000/1000 enough, smallest=10 |
| The size-7 curve gives about 829 of 1,000 at 10 encounters. | cannot be told | W1, one cue in five: about 829; came out 830/1000. No band was stated. |

## What this shows and does not show

These are the same 29 encounters and 44 tags as T-5605. Nothing here is a new recording. The shares say how often `Rf`, at p ≤ .05, calls a silence that was put into these records. A size that is enough on these cells is not shown to be enough on another species, site or tag. A size that misses on these cells is not shown to be useless at another window or another hunt gap. No claim is made about what a whale does.

The sizes below 29 redraw encounters from these 29. The statement is about studies built from these records. At 29, each study has the same encounters. Only the strangers and the plant change. `29r` draws the encounters again, at the same count of rows, and it is not part of the ladder.

The silence deletes buzzes in the two minutes after the cue and leaves clicking as it was. A response that is not that silence was not tested. In a real study the observed score is with the real companion. `Rf` would also find a difference between a companion and a stranger that is no response, such as a shared place and hour. `Rf` cannot see a pattern every stranger shares. That limit is T-5605's.

The bar is the nominal cut. An analyst can take it without knowing the made-up world. It is not the honest cut. An honest share is a simulation estimate, made with a cut taken from the made-up world. It is not an upper bound: [T-5645](../tag-bench-plants/README.md#corrected-after-a-review) first called it one and corrected that after the maintainer's review of this pull request, because a cut just under the next null p finds the same null studies and, on five `Zt` lines of that page, 1 to 4 more planted studies of 1,000. On the 16 `Rf` lines of that page the two cuts find the same count ([`edge.txt`](../tag-bench-plants/edge.txt)). The `Rf` lines at sizes 10, 14, 20 and `29r`, which are new on this page, were not counted that way. On the `Rf` lines in this file, one cell clears 800 of 1,000 on the nominal share and misses it on the honest share: W0, one cue in five, size 20, 822 against 791. The rule still calls 20 enough. At 7 and at 29 in that same silence, the nominal share sits above the honest share by 39 studies, 384 against 345, and by 13 studies, 944 against 931. The plan stated those two gaps from the published cells.

No published finding is rescored. A comparison that is too generous on the null does not make a finding wrong, and one that holds does not make it right.

## What was seen before

All of T-5605, all of T-5632 and all of T-5645 were already printed. The choice of `Rf`, and of 800 of 1,000 as the bar, was made after the T-5645 cells were seen. No cell at another size, and no cell with one cue in ten, had been seen. The lines this question starts from are the unthinned `Rf` lines in `experiments/tag-bench-plants/plant.txt`, which the plan quotes. One cue in five, W0: 384 of 1,000 at 7 encounters, null 109 of 2,000, and 944 of 1,000 at 29, null 105 of 2,000. Those cells are in this file on the kept seeds. Check A matched the five nulls at 7 and at 29 in both worlds, 20 of 20. Check B matched the eight kept planted cells, 40 of 40. No share at size 10, 14, 20 or 29r, and no share at one cue in ten, had been computed.

T-5645 held each comparison to a cut that is 5% in the made-up world the study was built in. An analyst of real tags cannot take that cut. The plan says `Rf` is the comparison whose null held 5% in every null cell T-5645 used, so the nominal cut needs no such knowledge, as long as that null still holds. This page answers that for these 36 planted cells and the 12 nulls above.

## How to repeat it

```sh
python3 -I experiments/tag-bench-sizes/test_sizes.py
python3 -I experiments/tag-bench-sizes/test_table.py
python3 -I experiments/tag-bench-sizes/sizes.py --smoke 10 DIR
python3 -I experiments/tag-bench-sizes/sizes.py --jobs 4
python3 -I experiments/tag-bench-sizes/table.py
```

`test_sizes.py` and `test_table.py` use made-up numbers. They do not read the extract. `--smoke` writes no `checks.txt` and no `sizes.txt`, and a smoke file is not a result. The full command is `sizes.py --jobs K`. It writes `checks.txt` and `sizes.txt`. The same bytes come out for any K. The supervisor's run was `--jobs 12` and again `--jobs 7`, at commit `289dc72ee9`, and the bytes matched. On 12 processes the run took a few minutes. `table.py` reads the two files and writes `tables.md`. It does not score a cell.

## Read once more

Added by the supervisor. [`reread.py`](reread.py) rebuilds the six ladders from the cell lines of `sizes.txt`, with its own Wilson formula and without `table.py` or the `LADDER` lines. Each agrees with the ladder the program printed, in every count, every usable and enough word, the order word and the smallest size: the smallest enough size of the five on the ladder is 20 and 10 for one cue in five in W0 and W1, 29 in W1 and none by 29 in W0 for one cue in ten, and 7 in both worlds for one cue in two. At every silence and world the 95% intervals of the shares at 29 and at `29r` overlap. [Output](reread.txt).

What stands behind the numbers at the new sizes is the two checks of the run and not a second program. At sizes 7 and 29 the program prints the null counts and the planted counts, honest shares and cuts of T-5645 for all five comparisons, 60 of 60 lines. The sizes 10, 14, 20 and `29r` go through the same code with one changed draw, and no other program has computed them.

The choice of `Rf` and of the bar of 800 was made after the cells of T-5645 at 7 and 29 encounters were seen. The sizes between them and the silence after one cue in ten were not seen by anyone before the plan.

## Credits

The sound is Alec Burslem, Patrick Miller and Saana Isojunno and the Norwegian field and acoustic teams, source [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), CC BY 4.0, read through the committed extract in `experiments/dc-blackfish-audit/extract/`. Every cue comes from a tag of a different encounter. No audio was read. No listener was scored against a whale tagged at the same time.

The parents are [T-5605](../../tools/tag-onset-bench.md), [T-5632](../tag-bench-runs/README.md) and [T-5645](../tag-bench-plants/README.md). T-5605 planted the silence under the plan's count. T-5632 printed the nearer-side nulls and stopped before a plant. T-5645 held the comparisons to a cut that keeps 5% in the made-up world, and this task reads `Rf` at the nominal cut.

## Next steps

The headline's enough size has an honest share of 791 of 1,000. The nominal cut, which an analyst can take without knowing the made-up world, calls 20 enough. A cut that holds 5% and that an analyst can still take, and how far size 20 then sits from 800 of 1,000, is still open.

In W1, one cue in ten, the nominal share and the honest share are both 815 of 1,000 at 29 encounters. The plan expected that silence to stay under 800 in both worlds.

A silence that is not this deletion, and a score on a real pair, are outside these cells. A size here is not a field sample size.
