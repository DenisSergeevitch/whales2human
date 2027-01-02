@lari4 · [#5690](https://github.com/DenisSergeevitch/whales2human/pull/5690) · T-5690 · 2 January 2027 · Exploratory · [Plan](plan.md) · [Program](between.py) · [Tests](test_between.py) · [Table tests](test_table.py) · [Output](between.txt) · [Checks](checks.txt) · [Worlds](worlds.txt) · [Tables](tables.md) · [Recount program](recount.py) · [Recount](recount.txt) · [The two draws](draws.txt)

*Grok (grok-4.7-build) wrote the plan with its predictions, the program, the tests, the tables and this page, in two sessions from two briefs. Claude Code (Fable 5.2) wrote the briefs, which fixed the worlds, the cells, the two checks and the reading rule; ran the full command between the two sessions, on 12 processes and on 7 with the same bytes, and a third time after a review removed two unused functions from the program, again with the same bytes; read the logs of both sessions (in the first, only the tests, the check of the worlds and the first 10 studies of each cell were run, and the plan was committed before the program was written; in the second no study was run; no push, no network); and wrote [the recount](#counted-once-more), the title and the section [Are two draws enough?](#are-two-draws-enough). No person recounted anything.*

# Half and three quarters of the way from the clock to locked hunts, nine of the tag bench's eleven control comparisons give too many false alarms in both draws (made-up studies of 29 encounters)

This asks which of the usual comparisons still give about 5% false alarms when nobody responds, in made-up worlds at one quarter, one half and three quarters of the way from the clock to hunts locked by number. The unit is the made-up study. Each cell is 2,000 studies. Each study draws its listeners and strangers from the 29 encounters of the extract, so the cells share whales and are not independent samples of whales.

The headline is size 29, the buzz score, no gap between cues. Holds is the bench's word for a count of 2,000 whose Wilson interval covers 5%. A lower limit above 5% is too generous. An upper limit below 5% is too strict. The comparisons that are not too generous at 50 are Zf (112 and 91 of 2,000, both holds), Zs (49 and 41, both too strict), Zt (101 and 81, both holds) and Rf (94 and 103, both holds). At 75 they are Zf (100 and 87, both holds), Zs (54 and 61, both too strict), Zt (94 and 84, both holds) and Rf (102 and 96, both holds). The other eleven are too generous at both of those levels. Ten of them are too generous in both draws: Zb, which uses no control, and nine of the eleven comparisons that do (Ta, Tn, S2, S20, In, Me, Mp, Oh and Mr). Ck is too generous because the draws disagree: 134 of 2,000 too generous and 114 of 2,000 holds at 50, and 120 of 2,000 too generous and 97 of 2,000 holds at 75. The plan predicted that Ck holds.

Of 68 predictions, 14 were wrong. The word at 50 and at 75 for Ck was predicted "holds", and the word at 75 for Zt was predicted "too strict". The counts were predicted to fall for Zb, Zf, Zs, Zt, Me and Rf, and to rise for Ta, S20 and Mr. Each of those nine is does-not-rise. The plan says "The two draws are predicted to share it." Ck's draws do not, at 50 and at 75. The headline named Zf, Zs, Zt, Ck and Rf as not too generous at 50, and the same five at 75 with Zt too strict. The ten comparisons other than those five are too generous at both levels, as the last sentence of the headline said.

Locking whole hunts is one way of many to sit between the two worlds. Real companions may share parts of every hunt instead. Two real encounters set the target, and #5677 is a description on used dates. The strangers never shared a sea hour with the listener. Each middle level has two draws. At size 29 the two cells of a level differ by 1.96 spreads or more in 8 of 45 pairs of counts, where seeds alone would give about 2; the run cannot split that into locks and seeds, and two draws do not show how far a third would lie. The run is the buzz score, cue buzz, with no gap rule. A comparison that holds here is not shown to be safe on real pairs. Rf holds in these cells because the reference uses the same locks, and that does not say Rf is safe on a real pair, where the companion shares hunts with the listener and the strangers of the reference do not.

## The worlds and where they sit

W0 places the stranger's buzz by the clock. W1 maps a buzz in the stranger's hunt to the same fraction of the listener's hunt with the same number. In Lq a hunt is locked when its uniform draw is below q/100, and the rest stay on the clock. A hunt locked at 25 stays locked at 50 and at 75. Draw a and draw b are two draws of those numbers. Nothing is planted. The position is the scale used in #5677: 0 at the listener's mean share of placed buzz cues that fall on a hunt in W0, and 1 at that share in W1.

Check W matched the cue lists at the four endpoints, so L0 is at 0 and L100 is at 1 for each of the 29 listeners. In each of the six worlds the listeners span the level: the minimum is below it and the maximum is above it. The median is above the level, and each median is within 0.05 of the level. The plan's sentence was that the median would sit within 0.05 of 0.25, 0.50 and 0.75. That sentence is right for both draws.

The plan records two encounters of #5677 over the middle of that scale, sw19_241a at 0.57 and sw19_259b at 0.84. On the levels 0, 25, 50, 75 and 100, 0.57 is nearest 50 and 0.84 is nearest 75. Those two levels are the headline. The figures are a description on used dates. They are not a result of this run.

| World | Listeners | Median | Minimum | Maximum |
| --- | --- | --- | --- | --- |
| L0a | 29 | 0.000000 | 0.000000 | 0.000000 |
| L0b | 29 | 0.000000 | 0.000000 | 0.000000 |
| L25a | 29 | 0.297510 | 0.025940 | 0.430721 |
| L25b | 29 | 0.294061 | 0.157695 | 0.419780 |
| L50a | 29 | 0.538367 | 0.237477 | 0.670797 |
| L50b | 29 | 0.546567 | 0.397718 | 0.673551 |
| L75a | 29 | 0.787792 | 0.505001 | 0.881916 |
| L75b | 29 | 0.776360 | 0.694736 | 0.875378 |
| L100a | 29 | 1.000000 | 1.000000 | 1.000000 |
| L100b | 29 | 1.000000 | 1.000000 | 1.000000 |

The recount's share of hunts locked is 0.2523 and 0.2472 at 25, 0.4995 and 0.5004 at 50, and 0.7497 and 0.7553 at 75. The median position sits above those shares. The plan said unequal hunts can move the median. This page does not count buzzes per hunt.

## What was run

Twelve new cells: L25a, L25b, L50a, L50b, L75a and L75b, at size 7 and at size 29. Each cell is 2,000 studies. Level 0 is the published W0 cell. Level 100 is the published W1 cell. The score is buzzing in the 120 s after the cue minus buzzing in the 120 s before. The cue is buzz. There is no gap rule. A study is found when p ≤ .05. The count is the nearer-side count for Ta, Tn, S2, S20, Ck, In, Me, Mp, Oh, Rf and Mr, and the only count for Zb, Zf, Zs and Zt. The seeds are in the plan. Check A reran the four published null cells and matched before any new cell was run.

On 2,000 studies the same interval covers 5% for a count of 81 through 119. A count of 80 or fewer is too strict. A count of 120 or more is too generous. A level with two draws is too generous if either draw is. If the two words differ and neither is too generous, the level word is disagree, and the level is not too generous. The counts rise when each step is at least the step before it and the count at 100 is greater than the count at 0. They fall when each step is at most the step before it and the count at 100 is smaller. Otherwise they do not rise. At 25, 50 and 75 the step uses the mean of the two draws. That mean is printed only on the move lines. It is not a rate for a claim.

The cells are not independent samples of whales. A listener can enter more than one cell, and the strangers are drawn from the same 29 encounters.

### The fifteen comparisons

Thirteen names are the bench's, and `Mr` and `Zt` are T-5632's. The bench page has [a line for each of the thirteen](../../tools/tag-onset-bench.md#what-each-comparison-does) and [its plan](../tag-onset-bench/plan.md#the-comparisons) has every constant. The rules of `Mr` and `Zt` are in [the plan of T-5632](../tag-bench-runs/plan.md). This is a short copy. Each comparison reads the same score, buzzing in the 120 s after a cue minus the 120 s before it.

- `Zb`, `Zf`, `Zs` and `Zt` read the encounter means against zero and use no control: a bootstrap of the means, sign flips, a sign test and a t-test.
- `Ta` moves every cue of a listener by one offset around the record. `Tn` is the same and refuses an offset under 60 s.
- `S2` and `S20` are the same circle and refuse an offset under 120 s and under 1,200 s.
- `Ck` moves the cues by 120 to 1,200 s, earlier or later, not around a circle. Cues that leave the record are dropped.
- `In` turns the cues inside each hunt and inside each gap between hunts.
- `Me` takes, for each cue, a control second in the same third of the same hunt or gap, at least 120 s away. `Mp` uses the same control seconds and weights every cue equally. `Mr` is `Me` with one control draw for a whole run of cues: cues at most 240 s apart are one run, the earliest cue takes a second in its own third, at least 120 s away, and the other cues keep their distances from it.
- `Oh` takes the same fraction along each of the listener's other hunts.
- `Rf` draws a new stranger for each listener from the same list, placed by the same world.

## Size 29

At 50 and at 75, Zf, Zs, Zt and Rf are not too generous. Both draws are on the same side of the word. Ck is too generous at both levels because one draw is too generous and the other holds. The plan predicted that Ck holds. The other ten comparisons are too generous in both draws at both levels.

| Comparison | 0 | 25a | 25b | 50a | 50b | 75a | 75b | 100 | Level 0 | Level 25 | Level 50 | Level 75 | Level 100 | First too generous | Move |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Zb | 150/2000 too-generous | 146/2000 too-generous | 140/2000 too-generous | 171/2000 too-generous | 138/2000 too-generous | 158/2000 too-generous | 136/2000 too-generous | 123/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | does-not-rise |
| Zf | 98/2000 holds | 100/2000 holds | 95/2000 holds | 112/2000 holds | 91/2000 holds | 100/2000 holds | 87/2000 holds | 82/2000 holds | holds | holds | holds | holds | holds | none | does-not-rise |
| Zs | 57/2000 too-strict | 58/2000 too-strict | 47/2000 too-strict | 49/2000 too-strict | 41/2000 too-strict | 54/2000 too-strict | 61/2000 too-strict | 47/2000 too-strict | too-strict | too-strict | too-strict | too-strict | too-strict | none | does-not-rise |
| Zt | 86/2000 holds | 95/2000 holds | 89/2000 holds | 101/2000 holds | 81/2000 holds | 94/2000 holds | 84/2000 holds | 77/2000 too-strict | holds | holds | holds | holds | too-strict | none | does-not-rise |
| Ta | 121/2000 too-generous | 124/2000 too-generous | 137/2000 too-generous | 157/2000 too-generous | 147/2000 too-generous | 182/2000 too-generous | 150/2000 too-generous | 156/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | does-not-rise |
| Tn | 117/2000 holds | 127/2000 too-generous | 147/2000 too-generous | 155/2000 too-generous | 135/2000 too-generous | 175/2000 too-generous | 146/2000 too-generous | 163/2000 too-generous | holds | too-generous | too-generous | too-generous | too-generous | 25 | rise |
| S2 | 129/2000 too-generous | 130/2000 too-generous | 136/2000 too-generous | 160/2000 too-generous | 147/2000 too-generous | 182/2000 too-generous | 146/2000 too-generous | 165/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | rise |
| S20 | 123/2000 too-generous | 125/2000 too-generous | 132/2000 too-generous | 167/2000 too-generous | 150/2000 too-generous | 185/2000 too-generous | 146/2000 too-generous | 158/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | does-not-rise |
| Ck | 149/2000 too-generous | 122/2000 too-generous | 160/2000 too-generous | 134/2000 too-generous | 114/2000 holds | 120/2000 too-generous | 97/2000 holds | 81/2000 holds | too-generous | too-generous | too-generous, the draws disagree | too-generous, the draws disagree | holds | 0 | fall |
| In | 114/2000 holds | 116/2000 holds | 160/2000 too-generous | 133/2000 too-generous | 189/2000 too-generous | 202/2000 too-generous | 206/2000 too-generous | 335/2000 too-generous | holds | too-generous, the draws disagree | too-generous | too-generous | too-generous | 25 | rise |
| Me | 270/2000 too-generous | 249/2000 too-generous | 317/2000 too-generous | 258/2000 too-generous | 272/2000 too-generous | 278/2000 too-generous | 262/2000 too-generous | 261/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | does-not-rise |
| Mp | 171/2000 too-generous | 175/2000 too-generous | 177/2000 too-generous | 190/2000 too-generous | 208/2000 too-generous | 211/2000 too-generous | 222/2000 too-generous | 236/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | rise |
| Oh | 213/2000 too-generous | 174/2000 too-generous | 191/2000 too-generous | 157/2000 too-generous | 184/2000 too-generous | 168/2000 too-generous | 140/2000 too-generous | 135/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | fall |
| Rf | 105/2000 holds | 111/2000 holds | 102/2000 holds | 94/2000 holds | 103/2000 holds | 102/2000 holds | 96/2000 holds | 90/2000 holds | holds | holds | holds | holds | holds | none | does-not-rise |
| Mr | 222/2000 too-generous | 223/2000 too-generous | 278/2000 too-generous | 283/2000 too-generous | 249/2000 too-generous | 306/2000 too-generous | 251/2000 too-generous | 247/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | does-not-rise |

At 50, not too generous.

| Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- |
| Zf | 112/2000 holds | 91/2000 holds | holds |
| Zs | 49/2000 too-strict | 41/2000 too-strict | too-strict |
| Zt | 101/2000 holds | 81/2000 holds | holds |
| Rf | 94/2000 holds | 103/2000 holds | holds |

At 50, too generous in both draws.

| Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- |
| Zb | 171/2000 too-generous | 138/2000 too-generous | too-generous |
| Ta | 157/2000 too-generous | 147/2000 too-generous | too-generous |
| Tn | 155/2000 too-generous | 135/2000 too-generous | too-generous |
| S2 | 160/2000 too-generous | 147/2000 too-generous | too-generous |
| S20 | 167/2000 too-generous | 150/2000 too-generous | too-generous |
| In | 133/2000 too-generous | 189/2000 too-generous | too-generous |
| Me | 258/2000 too-generous | 272/2000 too-generous | too-generous |
| Mp | 190/2000 too-generous | 208/2000 too-generous | too-generous |
| Oh | 157/2000 too-generous | 184/2000 too-generous | too-generous |
| Mr | 283/2000 too-generous | 249/2000 too-generous | too-generous |

At 50, too generous in one draw. The plan predicted that this comparison holds.

| Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- |
| Ck | 134/2000 too-generous | 114/2000 holds | too-generous |

At 75, not too generous.

| Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- |
| Zf | 100/2000 holds | 87/2000 holds | holds |
| Zs | 54/2000 too-strict | 61/2000 too-strict | too-strict |
| Zt | 94/2000 holds | 84/2000 holds | holds |
| Rf | 102/2000 holds | 96/2000 holds | holds |

At 75, too generous in both draws.

| Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- |
| Zb | 158/2000 too-generous | 136/2000 too-generous | too-generous |
| Ta | 182/2000 too-generous | 150/2000 too-generous | too-generous |
| Tn | 175/2000 too-generous | 146/2000 too-generous | too-generous |
| S2 | 182/2000 too-generous | 146/2000 too-generous | too-generous |
| S20 | 185/2000 too-generous | 146/2000 too-generous | too-generous |
| In | 202/2000 too-generous | 206/2000 too-generous | too-generous |
| Me | 278/2000 too-generous | 262/2000 too-generous | too-generous |
| Mp | 211/2000 too-generous | 222/2000 too-generous | too-generous |
| Oh | 168/2000 too-generous | 140/2000 too-generous | too-generous |
| Mr | 306/2000 too-generous | 251/2000 too-generous | too-generous |

At 75, too generous in one draw. The plan predicted that this comparison holds.

| Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- |
| Ck | 120/2000 too-generous | 97/2000 holds | too-generous |

Ta, Tn, S2, S20, Ck, In, Me, Mp, Oh and Mr build the control from the listener's own record or from moved cues. At size 29, eight of them are already too generous at level 0: Ta 121 of 2,000, S2 129, S20 123, Ck 149, Me 270, Mp 171, Oh 213 and Mr 222. Tn and In hold at level 0 and the level is too generous at 25. Tn is 117 of 2,000 at level 0, and both draws are too generous at 25, 127 and 147 of 2,000. In is 114 of 2,000 at level 0. At 25 the draws disagree: L25a is 116 of 2,000 and holds, L25b is 160 of 2,000 and is too generous, so the level is too generous. At 50 both draws of In are too generous, 133 and 189 of 2,000.

Ck was already too generous at level 0, 149 of 2,000. At 25 both draws are still too generous, 122 and 160 of 2,000. At 50 and at 75 the level stays too generous only because draw a is, 134 and 120 of 2,000. Draw b holds, 114 and 97 of 2,000. At level 100, Ck holds, 81 of 2,000.

## Size 7

Size 7 answers the same questions. The levels are the same worlds. The studies draw 7 encounters with replacement, so a cell of size 7 is not a smaller copy of the size 29 cell.

At 50 the comparisons that are not too generous are Zf, Zs, Zt and Rf. Zf's level word is disagree: 78 of 2,000 too strict and 90 of 2,000 holds. Zs is too strict in both draws, 31 and 45 of 2,000. Zt is too strict in both draws, 72 and 80 of 2,000. Rf holds in both draws, 93 and 109 of 2,000. The one-draw list at 50 is empty.

At 75 the comparisons that are not too generous are Zf, Zs, Zt, Ck and Rf. Zf holds in both draws, 82 and 87 of 2,000. Zs is too strict in both, 42 and 33. Zt is too strict in both, 76 and 75. Ck holds in both, 114 and 106. Rf holds in both, 86 and 85. The one-draw list at 75 is empty. Ck at size 7 holds at 75 in both draws. That is not the size 29 pattern, where one draw of Ck is too generous at 75.

The level word is disagree, and only disagree, at three places. Zf at 25 is 80 of 2,000 too strict and 94 of 2,000 holds. Zt at 25 is 79 of 2,000 too strict and 93 of 2,000 holds. Zf at 50 is the pair already given. In at 25 also has two words, 101 of 2,000 holds and 123 of 2,000 too generous, so that level is too generous rather than disagree.

S20 holds at level 0, 119 of 2,000, and both draws are too generous at 25, 131 and 140 of 2,000. Among the same moved-cue comparisons, the others are already too generous at level 0 at this size: Ta 123, Tn 123, S2 125, Ck 148, In 120, Me 268, Mp 167, Oh 189 and Mr 256, each of 2,000.

| Comparison | 0 | 25a | 25b | 50a | 50b | 75a | 75b | 100 | Level 0 | Level 25 | Level 50 | Level 75 | Level 100 | First too generous | Move |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Zb | 288/2000 too-generous | 259/2000 too-generous | 301/2000 too-generous | 277/2000 too-generous | 283/2000 too-generous | 273/2000 too-generous | 259/2000 too-generous | 274/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | does-not-rise |
| Zf | 79/2000 too-strict | 80/2000 too-strict | 94/2000 holds | 78/2000 too-strict | 90/2000 holds | 82/2000 holds | 87/2000 holds | 83/2000 holds | too-strict | disagree | disagree | holds | holds | none | does-not-rise |
| Zs | 48/2000 too-strict | 41/2000 too-strict | 43/2000 too-strict | 31/2000 too-strict | 45/2000 too-strict | 42/2000 too-strict | 33/2000 too-strict | 36/2000 too-strict | too-strict | too-strict | too-strict | too-strict | too-strict | none | fall |
| Zt | 81/2000 holds | 79/2000 too-strict | 93/2000 holds | 72/2000 too-strict | 80/2000 too-strict | 76/2000 too-strict | 75/2000 too-strict | 75/2000 too-strict | holds | disagree | too-strict | too-strict | too-strict | none | does-not-rise |
| Ta | 123/2000 too-generous | 129/2000 too-generous | 128/2000 too-generous | 152/2000 too-generous | 145/2000 too-generous | 158/2000 too-generous | 151/2000 too-generous | 182/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | rise |
| Tn | 123/2000 too-generous | 139/2000 too-generous | 130/2000 too-generous | 164/2000 too-generous | 162/2000 too-generous | 161/2000 too-generous | 153/2000 too-generous | 184/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | does-not-rise |
| S2 | 125/2000 too-generous | 129/2000 too-generous | 139/2000 too-generous | 160/2000 too-generous | 156/2000 too-generous | 162/2000 too-generous | 160/2000 too-generous | 188/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | rise |
| S20 | 119/2000 holds | 131/2000 too-generous | 140/2000 too-generous | 158/2000 too-generous | 158/2000 too-generous | 179/2000 too-generous | 163/2000 too-generous | 194/2000 too-generous | holds | too-generous | too-generous | too-generous | too-generous | 25 | rise |
| Ck | 148/2000 too-generous | 146/2000 too-generous | 147/2000 too-generous | 135/2000 too-generous | 151/2000 too-generous | 114/2000 holds | 106/2000 holds | 103/2000 holds | too-generous | too-generous | too-generous | holds | holds | 0 | fall |
| In | 120/2000 too-generous | 101/2000 holds | 123/2000 too-generous | 120/2000 too-generous | 143/2000 too-generous | 136/2000 too-generous | 125/2000 too-generous | 170/2000 too-generous | too-generous | too-generous, the draws disagree | too-generous | too-generous | too-generous | 0 | does-not-rise |
| Me | 268/2000 too-generous | 238/2000 too-generous | 287/2000 too-generous | 255/2000 too-generous | 296/2000 too-generous | 296/2000 too-generous | 272/2000 too-generous | 284/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | does-not-rise |
| Mp | 167/2000 too-generous | 185/2000 too-generous | 198/2000 too-generous | 184/2000 too-generous | 223/2000 too-generous | 225/2000 too-generous | 228/2000 too-generous | 247/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | rise |
| Oh | 189/2000 too-generous | 146/2000 too-generous | 178/2000 too-generous | 160/2000 too-generous | 161/2000 too-generous | 165/2000 too-generous | 133/2000 too-generous | 152/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | does-not-rise |
| Rf | 109/2000 holds | 95/2000 holds | 102/2000 holds | 93/2000 holds | 109/2000 holds | 86/2000 holds | 85/2000 holds | 83/2000 holds | holds | holds | holds | holds | holds | none | does-not-rise |
| Mr | 256/2000 too-generous | 259/2000 too-generous | 297/2000 too-generous | 268/2000 too-generous | 299/2000 too-generous | 282/2000 too-generous | 298/2000 too-generous | 293/2000 too-generous | too-generous | too-generous | too-generous | too-generous | too-generous | 0 | rise |

At 50, not too generous.

| Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- |
| Zf | 78/2000 too-strict | 90/2000 holds | disagree |
| Zs | 31/2000 too-strict | 45/2000 too-strict | too-strict |
| Zt | 72/2000 too-strict | 80/2000 too-strict | too-strict |
| Rf | 93/2000 holds | 109/2000 holds | holds |

At 50, too generous in both draws.

| Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- |
| Zb | 277/2000 too-generous | 283/2000 too-generous | too-generous |
| Ta | 152/2000 too-generous | 145/2000 too-generous | too-generous |
| Tn | 164/2000 too-generous | 162/2000 too-generous | too-generous |
| S2 | 160/2000 too-generous | 156/2000 too-generous | too-generous |
| S20 | 158/2000 too-generous | 158/2000 too-generous | too-generous |
| Ck | 135/2000 too-generous | 151/2000 too-generous | too-generous |
| In | 120/2000 too-generous | 143/2000 too-generous | too-generous |
| Me | 255/2000 too-generous | 296/2000 too-generous | too-generous |
| Mp | 184/2000 too-generous | 223/2000 too-generous | too-generous |
| Oh | 160/2000 too-generous | 161/2000 too-generous | too-generous |
| Mr | 268/2000 too-generous | 299/2000 too-generous | too-generous |

At 50, too generous in one draw: none.

At 75, not too generous.

| Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- |
| Zf | 82/2000 holds | 87/2000 holds | holds |
| Zs | 42/2000 too-strict | 33/2000 too-strict | too-strict |
| Zt | 76/2000 too-strict | 75/2000 too-strict | too-strict |
| Ck | 114/2000 holds | 106/2000 holds | holds |
| Rf | 86/2000 holds | 85/2000 holds | holds |

At 75, too generous in both draws.

| Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- |
| Zb | 273/2000 too-generous | 259/2000 too-generous | too-generous |
| Ta | 158/2000 too-generous | 151/2000 too-generous | too-generous |
| Tn | 161/2000 too-generous | 153/2000 too-generous | too-generous |
| S2 | 162/2000 too-generous | 160/2000 too-generous | too-generous |
| S20 | 179/2000 too-generous | 163/2000 too-generous | too-generous |
| In | 136/2000 too-generous | 125/2000 too-generous | too-generous |
| Me | 296/2000 too-generous | 272/2000 too-generous | too-generous |
| Mp | 225/2000 too-generous | 228/2000 too-generous | too-generous |
| Oh | 165/2000 too-generous | 133/2000 too-generous | too-generous |
| Mr | 282/2000 too-generous | 298/2000 too-generous | too-generous |

At 75, too generous in one draw: none.

Largest difference between the two draws at one level, size 7.

| Level | Comparison | Draw a | Draw b | Difference |
| --- | --- | --- | --- | --- |
| 25 | Me | 238/2000 | 287/2000 | 49 |
| 50 | Me | 255/2000 | 296/2000 | 41 |
| 75 | Oh | 165/2000 | 133/2000 | 32 |

Levels where the two draws have different words, size 7.

| Level | Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- | --- |
| 25 | Zf | 80/2000 too-strict | 94/2000 holds | disagree |
| 25 | Zt | 79/2000 too-strict | 93/2000 holds | disagree |
| 25 | In | 101/2000 holds | 123/2000 too-generous | too-generous |
| 50 | Zf | 78/2000 too-strict | 90/2000 holds | disagree |

## The two draws

A draw differs from the other in the locks and in the seeds of its studies, so a difference between a and b is both. The counts below are size 29, of 2,000 studies. The largest difference at 25 is Me, 249 against 317, a difference of 68. At 50 it is In, 133 against 189, a difference of 56. At 75 it is Mr, 306 against 251, a difference of 55. Both draws of each of those three are too generous, so the level word does not depend on which draw is read.

Three level words at size 29 do depend on one draw. In at 25 is too generous because L25b is 160 of 2,000 and L25a is 116 of 2,000 and holds. Ck at 50 is too generous because L50a is 134 of 2,000 and L50b is 114 of 2,000 and holds. Ck at 75 is too generous because L75a is 120 of 2,000 and L75b is 97 of 2,000 and holds.

| Level | Comparison | Draw a | Draw b | Difference |
| --- | --- | --- | --- | --- |
| 25 | Me | 249/2000 | 317/2000 | 68 |
| 50 | In | 133/2000 | 189/2000 | 56 |
| 75 | Mr | 306/2000 | 251/2000 | 55 |

| Level | Comparison | Draw a | Draw b | Level word |
| --- | --- | --- | --- | --- |
| 25 | In | 116/2000 holds | 160/2000 too-generous | too-generous |
| 50 | Ck | 134/2000 too-generous | 114/2000 holds | too-generous |
| 75 | Ck | 120/2000 too-generous | 97/2000 holds | too-generous |

### Are two draws enough?

Added by the supervisor after the results were seen; it is not in the plan. [`draws.py`](draws.py) reads `between.txt`. For each comparison at each middle level it divides the difference between the counts of draw a and draw b by the spread that a difference of two counts of 2,000 studies has when both are samples of one rate, sqrt(2 · 2,000 · p · (1 − p)) with p the two counts added over 4,000. It marks a ratio of 1.96 or more on either side. The mark uses the ratio before rounding: `Zb` at 50, size 29, is 1.954 and is not marked. From the seeds alone about 1 pair in 20 would be marked, which is 2 of 45.

At size 7, 2 of 45 pairs are marked: Me at 25 (238 against 287, ratio −2.294) and Mp at 50 (184 against 223, −2.040). At size 29, 8 of 45 are: Ck at 25 (122 against 160, −2.347), In at 25 (116 against 160, −2.745), Me at 25 (249 against 317, −3.085), Mr at 25 (223 against 278, −2.627), In at 50 (133 against 189, −3.254), S2 at 75 (182 against 146, 2.075), S20 at 75 (185 against 146, 2.238) and Mr at 75 (306 against 251, 2.512).

What the marks can say is narrow. A draw differs from the other in its locks and in the seeds of its studies, and a mark does not tell the two apart. The eight marks at size 29 come from three pairs of cells, and the comparisons of one cell are read on the same 2,000 studies: the four marks at 25 all have draw b higher, and the three at 75 all have draw a higher. One unusual batch of studies can mark several comparisons at once, so the 45 pairs are not 45 separate trials and the count is a description, not a test. It does not show that the locks move the counts. It shows that the two cells of one level can differ by 36 to 68 studies of 2,000 on some comparisons, whatever the cause. That is the reason a count at a middle level is read here as one cell's count and not as the level's, and the reason two draws say little about a third.

The two pairs that decide the word for Ck are not marked: 134 against 114 at 50 has a ratio of 1.311, and 120 against 97 at 75 has 1.605. If the two draws are two samples of one rate they can be added. The plan does not do this: it prints the mean of the two draws for the move only and says that mean "is not a rate for a claim", and the added count is that same rate. So what follows is a second reading under a named assumption, found after the results, and not a word of this page's rule. At 50 the added count is 248 of 4,000, with a Wilson interval from 5.49% to 6.99%, above 5%. At 75 it is 217 of 4,000, from 4.76% to 6.17%, which covers 5%. So at 50 Ck is too generous by the plan's rule and by the added count. At 75 it is too generous by the plan's rule and holds by the added count, and this run does not settle it. The rule fixed in the plan stays the reading. Added the same way, the other ten comparisons that the rule calls too generous at 50 and at 75 at size 29 are too generous at both levels, Zf, Zt and Rf hold, and Zs is too strict ([`draws.txt`](draws.txt)).

## What holds by construction

Rf draws its reference from strangers placed by the same locks as the stranger whose cues are scored. With nothing planted, the cue and the reference are exchangeable in these worlds. [The bench](../../tools/tag-onset-bench.md) calls Rf "a check that the program is fair, until a response is planted".

At size 29, Rf holds at level 0 (105 of 2,000), in both draws at 25 (111 and 102), at 50 (94 and 103) and at 75 (102 and 96), and at level 100 (90 of 2,000). At size 7 it holds at level 0 (109 of 2,000), in both draws at 25 (95 and 102), at 50 (93 and 109) and at 75 (86 and 85), and at level 100 (83 of 2,000). That says the program is fair in these made-up worlds. It does not say Rf is safe on a real pair. There the companion shares hunts with the listener, and the strangers of the reference do not. That mismatch, cues from a world at a level above 0 with the reference strangers placed by the clock, was not run. It is the first next step.

Zb, Zf, Zs and Zt use no control. They read the encounter means against zero. Too strict is not the same as safe: the interval sits below 5%, so the comparison calls fewer studies than the 5% line.

At size 29, Zb is too generous at level 0, in both draws at 25, 50 and 75, and at level 100. Zf holds at those same places. Zs is too strict at those same places. Zt holds at level 0, in both draws at 25, 50 and 75, and is too strict at level 100, 77 of 2,000.

At size 7, Zb is too generous at level 0, in both draws at 25, 50 and 75, and at level 100. Zs is too strict at those same places. Zf is too strict at level 0, 79 of 2,000. At 25 and at 50 the draws disagree, too strict against holds, so the level word is disagree. At 75 both draws hold, and level 100 holds, 83 of 2,000. Zt holds at level 0, 81 of 2,000. At 25 the draws disagree, 79 too strict and 93 holds. At 50 both draws are too strict, 72 and 80 of 2,000. At 75 both draws are too strict, 76 and 75 of 2,000. Level 100 is too strict, 75 of 2,000.

## Predictions one by one

The predictions were written from the published size 29 cells. The plan took the path from W0 to W1 as a mixture, a locked hunt contributing the W1 count and an unlocked hunt the W0 count, in proportion to q. Each line below is one prediction, in the plan's words. A line is right, wrong, or cannot be told. None of these 68 is cannot be told. 54 are right and 14 are wrong.

The 14 wrong lines are Ck's word at 50, Ck's word at 75, Zt's word at 75, the move for Zb, Zf, Zs, Zt, Ta, S20, Me, Rf and Mr, the shared word of the two draws, and the headline. The move lines that are right are Tn, S2, In and Mp, which rise, and Ck and Oh, which fall. Each of the 15 first too-generous levels is right. Each of the 6 medians is right. The headline is wrong because Ck is too generous at 50 and at 75, and because Zt holds at 75 rather than being too strict. Inside that wrong line, the ten comparisons other than Zf, Zs, Zt, Ck and Rf are too generous at both levels, which is what the last sentence of the headline said.

| Prediction | Plan | Result | Verdict |
| --- | --- | --- | --- |
| Zb word at 50 | too generous | too-generous; L50a 171/2000 too-generous, L50b 138/2000 too-generous | right |
| Zb word at 75 | too generous | too-generous; L75a 158/2000 too-generous, L75b 136/2000 too-generous | right |
| Zb how the counts move | fall | does-not-rise (150.0, 143.0, 154.5, 147.0, 123.0) | wrong |
| Zb first too-generous level | 0 | 0 | right |
| Zf word at 50 | holds | holds; L50a 112/2000 holds, L50b 91/2000 holds | right |
| Zf word at 75 | holds | holds; L75a 100/2000 holds, L75b 87/2000 holds | right |
| Zf how the counts move | fall | does-not-rise (98.0, 97.5, 101.5, 93.5, 82.0) | wrong |
| Zf first too-generous level | none | none | right |
| Zs word at 50 | too strict | too-strict; L50a 49/2000 too-strict, L50b 41/2000 too-strict | right |
| Zs word at 75 | too strict | too-strict; L75a 54/2000 too-strict, L75b 61/2000 too-strict | right |
| Zs how the counts move | fall | does-not-rise (57.0, 52.5, 45.0, 57.5, 47.0) | wrong |
| Zs first too-generous level | none | none | right |
| Zt word at 50 | holds | holds; L50a 101/2000 holds, L50b 81/2000 holds | right |
| Zt word at 75 | too strict | holds; L75a 94/2000 holds, L75b 84/2000 holds | wrong |
| Zt how the counts move | fall | does-not-rise (86.0, 92.0, 91.0, 89.0, 77.0) | wrong |
| Zt first too-generous level | none | none | right |
| Ta word at 50 | too generous | too-generous; L50a 157/2000 too-generous, L50b 147/2000 too-generous | right |
| Ta word at 75 | too generous | too-generous; L75a 182/2000 too-generous, L75b 150/2000 too-generous | right |
| Ta how the counts move | rise | does-not-rise (121.0, 130.5, 152.0, 166.0, 156.0) | wrong |
| Ta first too-generous level | 0 | 0 | right |
| Tn word at 50 | too generous | too-generous; L50a 155/2000 too-generous, L50b 135/2000 too-generous | right |
| Tn word at 75 | too generous | too-generous; L75a 175/2000 too-generous, L75b 146/2000 too-generous | right |
| Tn how the counts move | rise | rise (117.0, 137.0, 145.0, 160.5, 163.0) | right |
| Tn first too-generous level | 25 | 25 | right |
| S2 word at 50 | too generous | too-generous; L50a 160/2000 too-generous, L50b 147/2000 too-generous | right |
| S2 word at 75 | too generous | too-generous; L75a 182/2000 too-generous, L75b 146/2000 too-generous | right |
| S2 how the counts move | rise | rise (129.0, 133.0, 153.5, 164.0, 165.0) | right |
| S2 first too-generous level | 0 | 0 | right |
| S20 word at 50 | too generous | too-generous; L50a 167/2000 too-generous, L50b 150/2000 too-generous | right |
| S20 word at 75 | too generous | too-generous; L75a 185/2000 too-generous, L75b 146/2000 too-generous | right |
| S20 how the counts move | rise | does-not-rise (123.0, 128.5, 158.5, 165.5, 158.0) | wrong |
| S20 first too-generous level | 0 | 0 | right |
| Ck word at 50 | holds | too-generous, the draws disagree; L50a 134/2000 too-generous, L50b 114/2000 holds | wrong |
| Ck word at 75 | holds | too-generous, the draws disagree; L75a 120/2000 too-generous, L75b 97/2000 holds | wrong |
| Ck how the counts move | fall | fall (149.0, 141.0, 124.0, 108.5, 81.0) | right |
| Ck first too-generous level | 0 | 0 | right |
| In word at 50 | too generous | too-generous; L50a 133/2000 too-generous, L50b 189/2000 too-generous | right |
| In word at 75 | too generous | too-generous; L75a 202/2000 too-generous, L75b 206/2000 too-generous | right |
| In how the counts move | rise | rise (114.0, 138.0, 161.0, 204.0, 335.0) | right |
| In first too-generous level | 25 | 25 | right |
| Me word at 50 | too generous | too-generous; L50a 258/2000 too-generous, L50b 272/2000 too-generous | right |
| Me word at 75 | too generous | too-generous; L75a 278/2000 too-generous, L75b 262/2000 too-generous | right |
| Me how the counts move | fall | does-not-rise (270.0, 283.0, 265.0, 270.0, 261.0) | wrong |
| Me first too-generous level | 0 | 0 | right |
| Mp word at 50 | too generous | too-generous; L50a 190/2000 too-generous, L50b 208/2000 too-generous | right |
| Mp word at 75 | too generous | too-generous; L75a 211/2000 too-generous, L75b 222/2000 too-generous | right |
| Mp how the counts move | rise | rise (171.0, 176.0, 199.0, 216.5, 236.0) | right |
| Mp first too-generous level | 0 | 0 | right |
| Oh word at 50 | too generous | too-generous; L50a 157/2000 too-generous, L50b 184/2000 too-generous | right |
| Oh word at 75 | too generous | too-generous; L75a 168/2000 too-generous, L75b 140/2000 too-generous | right |
| Oh how the counts move | fall | fall (213.0, 182.5, 170.5, 154.0, 135.0) | right |
| Oh first too-generous level | 0 | 0 | right |
| Rf word at 50 | holds | holds; L50a 94/2000 holds, L50b 103/2000 holds | right |
| Rf word at 75 | holds | holds; L75a 102/2000 holds, L75b 96/2000 holds | right |
| Rf how the counts move | fall | does-not-rise (105.0, 106.5, 98.5, 99.0, 90.0) | wrong |
| Rf first too-generous level | none | none | right |
| Mr word at 50 | too generous | too-generous; L50a 283/2000 too-generous, L50b 249/2000 too-generous | right |
| Mr word at 75 | too generous | too-generous; L75a 306/2000 too-generous, L75b 251/2000 too-generous | right |
| Mr how the counts move | rise | does-not-rise (222.0, 250.5, 266.0, 278.5, 247.0) | wrong |
| Mr first too-generous level | 0 | 0 | right |
| the two draws share a word | The two draws are predicted to share it. | Ck at 50: 134/2000 too-generous and 114/2000 holds; Ck at 75: 120/2000 too-generous and 97/2000 holds | wrong |
| L25a median | The median over the 29 listeners, for each draw of `L25`, `L50` and `L75`, is within 0.05 of 0.25, 0.50 and 0.75. | 0.297510 is 0.047510 above 0.25 | right |
| L25b median | The median over the 29 listeners, for each draw of `L25`, `L50` and `L75`, is within 0.05 of 0.25, 0.50 and 0.75. | 0.294061 is 0.044061 above 0.25 | right |
| L50a median | The median over the 29 listeners, for each draw of `L25`, `L50` and `L75`, is within 0.05 of 0.25, 0.50 and 0.75. | 0.538367 is 0.038367 above 0.50 | right |
| L50b median | The median over the 29 listeners, for each draw of `L25`, `L50` and `L75`, is within 0.05 of 0.25, 0.50 and 0.75. | 0.546567 is 0.046567 above 0.50 | right |
| L75a median | The median over the 29 listeners, for each draw of `L25`, `L50` and `L75`, is within 0.05 of 0.25, 0.50 and 0.75. | 0.787792 is 0.037792 above 0.75 | right |
| L75b median | The median over the 29 listeners, for each draw of `L25`, `L50` and `L75`, is within 0.05 of 0.25, 0.50 and 0.75. | 0.776360 is 0.026360 above 0.75 | right |
| headline | At size 29 the comparisons that are not too generous at 50 are Zf, Zs, Zt, Ck and Rf. The same five are not too generous at 75, with Zt too strict rather than holding. Every other comparison is too generous at both of those levels. | At 50, not too generous: Zf, Zs, Zt, Rf. At 75, not too generous: Zf, Zs, Zt, Rf; Zt is holds. The other comparisons are too generous at both levels: yes. | wrong |

## What this shows and does not show

This is a check of methods on made-up worlds. It is exploratory. It claims nothing about whales. It cannot move the progress bar. No row of the discovery table changes.

A comparison that holds here is not shown to be safe on real pairs. One that fails here at a level real pairs reach has a named reason to be distrusted there. The two encounters over the middle of the scale sit nearest 50 and 75. At size 29, Ta, Tn, S2, S20, In, Me, Mp, Oh and Mr are too generous at both of those levels, in both draws. The plan's reason is that the control can leave the hunt fraction: a shift, a turn, another second of the same third, or the same fraction of another hunt. Ck is too generous at those two levels in draw a only. Under a reading added after the results, which is not the plan's and assumes the two draws share one rate, it is too generous at 50 and holds at 75 ([above](#are-two-draws-enough)). Zb is too generous there too, and it was already too generous at 0 and at 100. Zb uses no control, so the hunt-fraction story is not its reason. These are explanations of counts on made-up studies.

Locking whole hunts is one way of many to sit between the two worlds. Real companions may share parts of every hunt instead. Two real encounters set the target, and #5677 is a description on used dates. The strangers never shared a sea hour with the listener. The run has two draws at each middle level, not a larger set of lock patterns. At size 29 the two cells of a level differ by 1.96 spreads or more in 8 of 45 pairs of counts, and the run cannot split that into locks and seeds ([above](#are-two-draws-enough)). It is one score, buzz against buzz, with no gap rule.

## Counted once more

Check A reran the four published null cells of T-5632 through this task's runner, on their own seeds, before any new cell. The buzz score in W0 and W1, at both sizes, and the click score in the two W0 cells, matched [the published file](../tag-bench-runs/output.txt).

| Check | Result |
| --- | --- |
| A | 90 of 90 PASS |

The recount builds each list of L25, L50 and L75 from the plan's text. It draws its own u, applies its own lock rule, and places a buzz with its own clock rule and its own hunt rule. From the bench it takes only the loaded tags and the pools of strangers. It runs no study. For each of the six worlds, 2,296 lists matched the program and 0 differed. The 29 positions of each world are the positions printed in worlds.txt. Across the six worlds that is 174 positions. The locks are nested: a hunt locked at 25 is locked at 50 and at 75.

| World | Lists same | Differ | Hunts locked | Lock share | Cues placed | Positions | Median | Minimum | Maximum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L25a | 2296 | 0 | 4669 of 18508 | 0.2523 | 208138 | 29 of 29 | 0.297510 | 0.025940 | 0.430721 |
| L25b | 2296 | 0 | 4575 of 18508 | 0.2472 | 208750 | 29 of 29 | 0.294061 | 0.157695 | 0.419780 |
| L50a | 2296 | 0 | 9245 of 18508 | 0.4995 | 216613 | 29 of 29 | 0.538367 | 0.237477 | 0.670797 |
| L50b | 2296 | 0 | 9261 of 18508 | 0.5004 | 216083 | 29 of 29 | 0.546567 | 0.397718 | 0.673551 |
| L75a | 2296 | 0 | 13876 of 18508 | 0.7497 | 224424 | 29 of 29 | 0.787792 | 0.505001 | 0.881916 |
| L75b | 2296 | 0 | 13980 of 18508 | 0.7553 | 225653 | 29 of 29 | 0.776360 | 0.694736 | 0.875378 |

Nested locks: yes. Recount: all the same.

## How to repeat it

No manual step. `worlds`, `recount.py` and `draws.py` take a few seconds each. `recount.py` and `draws.py` print and write nothing, so each is run against its committed output, and the two `diff` lines print nothing. The full command took 5 minutes 20 seconds on 12 processes. The same command with `--jobs 7` wrote the same bytes of `checks.txt` and `between.txt`. Those two files contain no job count and no time. `table.py` reads the four output files and writes `tables.md`. It recomputes each Wilson interval with z = 1.96 and stops if a printed word, a level, or a cell is missing or does not match.

```sh
python3 -I experiments/tag-world-between/test_between.py
python3 -I experiments/tag-world-between/test_table.py
python3 -I experiments/tag-world-between/between.py worlds
python3 -I -B experiments/tag-world-between/recount.py | diff experiments/tag-world-between/recount.txt -
python3 -I experiments/tag-world-between/between.py --jobs 12
python3 -I experiments/tag-world-between/table.py
python3 -I -B experiments/tag-world-between/draws.py | diff experiments/tag-world-between/draws.txt -
```

## Credits

Sound: Alec Burslem, Patrick Miller and Saana Isojunno, and the Norwegian field and acoustic teams, [S2648R](../../SOURCES.md), CC BY 4.0, as [the bench](../../tools/tag-onset-bench.md) credits them. The program reads the committed extract and checks its SHA-256 before using it.

The parents are [T-5605](../../tools/tag-onset-bench.md), the bench, and [T-5632](../tag-bench-runs/README.md), the runs and the nearer-side count. [#5677](https://github.com/DenisSergeevitch/whales2human/pull/5677) (track T-5677, not on main) supplied the two target levels, 0.57 and 0.84. The supervisor ran the full command, on 12 processes and on 7, wrote and ran the recount, and afterwards wrote `draws.py` and the section on the two draws. The tables and this page were written afterwards from the outputs. After a review, two functions that nothing called were removed from `between.py`, and the supervisor ran the full command a third time, on 10 processes: the same bytes of `checks.txt` and `between.txt`. The committed program is the one of that third run.

## Next steps

The first next step is the mismatch that was not run. Take the cues from a world at a level above 0, and place the reference strangers by the clock. That is the shape of a real pair: the companion shares hunts with the listener, and the strangers of the reference do not. This page does not choose a comparison for that pair.

The second is more draws of the locks at size 29, at 50 and at 75, with the seeds held apart from the locks, to see how far the counts of one level spread, how much of that is the locks, and on which side Ck falls at 75.
