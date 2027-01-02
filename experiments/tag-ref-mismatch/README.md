@lari4 · [#5734](https://github.com/DenisSergeevitch/whales2human/pull/5734) · T-5734 · 2 January 2027 · Exploratory · [Plan](plan.md) · [Program](mismatch.py) · [Tests](test_mismatch.py) · [Table program](table.py) · [Table tests](test_table.py) · [Output](mismatch.txt) · [Checks](checks.txt) · [Tables](tables.md) · [Recount program](recount.py) · [Recount](recount.txt) · [Paired reading](paired.py) · [Paired output](paired.txt)

*Grok (grok-4.7-build) wrote the plan with its predictions, the program, the tests, the tables and this page, in two sessions from two briefs. Claude Code (Fable 5.2) wrote the briefs, which fixed the cells, the pairing of seeds, the two checks and the reading rule; wrote [the second count](recount.py) from the plan before the run and [the paired reading](paired.py) after it; ran the full command between the two sessions, on 12 processes and on 7 with the same bytes, and once more on 10 after a review led to changes in the program, again with the same bytes; read the logs of both sessions (in the first, the plan was committed before the program was written and only the tests and the first 10 studies of each cell were run; in the second no study was run; no push, no network; one scratch copy of the tables was written to the system's temporary folder, outside the two folders the brief allowed); corrected a test that removed the committed output files, and the paragraph on the two draws. No person recounted anything.*

# With the reference placed by the clock, Rf is too generous at levels 50 and 75 in one draw of two (made-up studies on these Norwegian tag records, size 29)

`Rf` draws, for each listener, a new stranger from that listener's own list. The count on this page is the nearer-side count. [The bench](../../tools/tag-onset-bench.md) defines `Rf`. [T-5632](../tag-bench-runs/README.md) is the nearer-side count.

W0 places a stranger's buzz by the clock. W1 maps a buzz in the stranger's hunt to the same fraction of the listener's hunt with the same number. Both are [T-5605](../../tools/tag-onset-bench.md). `Lq` locks a share q/100 of the stranger's hunts to the W1 rule and leaves the rest on the clock. Draw a and draw b are two draws of which hunts lock. The six `Lq` worlds are [T-5690](../tag-world-between/README.md).

An analyst with a real pair of tagged whales has the companion's buzz starts as cues and does not know how many hunts the two share. The two rules at hand are the bench's: place the reference strangers by the clock, or by hunt number. This asks how often `Rf` calls a response when nobody responds, in made-up studies where the cues come from a world that shares some hunts with the listener and the reference strangers are placed another way. The unit is the made-up study. Each cell is 2,000 studies. Each study draws its listeners and strangers from the 29 encounters of the extract, so the cells share whales and are not independent samples of whales. A cell and its matched cell are the same 2,000 studies. The three references of one cue world share their studies.

**(a) The plan's reading.** Holds is the bench's word for a count of 2,000 whose Wilson interval covers 5%. At size 29, with the reference placed by the clock, `Rf` is too generous at cue levels 50 and 75, in one draw of two at each. At 50, draw a is 125 of 2,000 and the matched cell is 94 of 2,000, which holds. Draw b is 104 of 2,000 and the matched cell is 103 of 2,000, which holds. At 75, draw a is 136 of 2,000 and the matched cell is 102 of 2,000, which holds. Draw b is 101 of 2,000 and the matched cell is 96 of 2,000, which holds. The plan predicted that it holds. The rule's word rests on one draw of two at each level. The other draw holds. The two draws differ in which hunts are locked. The hunt-number reference is not too generous in any of its 14 cells: 13 hold, and one is too strict, L25a at size 29, 77 of 2,000 (matched 111 of 2,000, which holds). At size 29 the other locks are too generous in one direction of each pair: L25b is 127 of 2,000, L50b is 126 of 2,000, and L75a is 122 of 2,000. The other direction holds, at 92, 104 and 81 of 2,000.

14 of 27 predictions were wrong. The plan says "The headline answer is that `Rf` is not too generous at size 29, clock reference, levels 50 and 75." That headline is wrong. At size 29 the clock reference is too generous at 50 and at 75, and the other locks are too generous at 25, 50 and 75. At size 7 the clock reference is too generous at 50, 75 and 100, where W1 is 144 of 2,000. At size 29 the hunt-number reference at level 25 does not hold: L25a is 77 of 2,000, too strict, and L25b is 98 of 2,000, which holds. At size 7 the hunt-number counts rise with the distance from W1: 91.5, 92.0, 96.5, 113.0. The plan says "The two draws of a level are predicted to share the word, so the level is not marked as disagreeing." 10 of 18 two-draw levels disagree. The plan says "At 50 and at 75, all three references hold," at size 29 and at size 7. They do not. The clock reference's first too-generous level was predicted to be none at size 29 and at size 7, and both are 50. At size 7 the other locks were predicted to hold at 25, 50 and 75, and 25 and 50 are too generous.

The plan's limit: "Locking whole hunts is one way of many for two whales to share hunts. The worlds are made-up, and the strangers never shared a sea hour with the listener. Two real encounters set the target levels. A reference that holds here is not shown to be safe on a real pair." The cells on this page are null cells, on one extract and one way of sharing hunts. This claims nothing about whales. It cannot move the progress bar. No row of the discovery table changes.

## What was run

40 new cells, in three groups, at size 7 and at size 29. Each cell is 2,000 made-up studies, buzz score, no gap, nothing planted, exposure false. The clock group places the reference in W0. Its cue worlds are L25a, L25b, L50a, L50b, L75a, L75b and W1. The hunt-number group places the reference in W1. Its cue worlds are W0 and the six `Lq` worlds. The other-locks group places the reference in the other draw of the same level. A cell uses the seeds of the published matched cell of its cue world and size, so the cell and the matched cell are the same 2,000 studies. The three references of one cue world share those studies. Size 7 and size 29 do not share seeds. The two directions of an other-locks pair are different cue worlds, so they are different studies.

The reading rule is the plan's. A level with two draws is too generous if either draw is. The line is marked "the draws disagree" when the two draws have different words. If the words differ and neither is too generous, the level word is disagree. The first too-generous level walks the group's levels in numeric order. The move orders the levels by distance from the reference and uses the mean of the two draws. The other locks have no level distance, so their move is same-level. Holds, too generous and too strict are the bench's words, as defined above.

**(b) A reading added after the results.** [paired.py](paired.py) was written after the counts were seen. It is not in the plan. For each new cell it counts the studies found under the other reference and not under the matched one (`more`), the studies the other way (`fewer`), and the exact two-sided binomial p of that split. It marks a cell at .05 and at .05 / 40.

Check A reran the four published cells of T-5632 before any new cell. Check C asked each comparison other than `Rf`, in each of the 40 new cells, for the count of the published matched cell. Both are in [Counted once more](#counted-once-more).

The six `Lq` worlds, and the matched cells this page compares against, are [T-5690](../tag-world-between/README.md). This work sits on that open pull request (#5690). It is not on main.

## The three references at size 29

**(a) The plan's reading.** The headline is size 29. With the reference placed by the clock, `Rf` is too generous at 50 and at 75. At 50 the two counts are 125 of 2,000, too generous, and 104 of 2,000, which holds. The matched counts are 94 and 103 of 2,000, both of which hold. At 75 the two counts are 136 of 2,000, too generous, and 101 of 2,000, which holds. The matched counts are 102 and 96 of 2,000, both of which hold. The plan predicted that it holds at both levels. The level word rests on one draw of two. The other draw holds. The draws differ in which hunts are locked. At 25 both draws hold, 97 and 106 of 2,000. At 100, cue world W1, the count is 117 of 2,000, which holds. The first too-generous level is 50. The count does not rise with the distance from W0.

The hunt-number reference is not too generous in any of its 14 cells. At size 29, six of the seven hold. L25a is the one that is too strict: 77 of 2,000, against a matched count of 111 of 2,000, which holds. L25b is 98 of 2,000, which holds, so the level word at 25 is disagree. The first too-generous level is none. The count does not rise with the distance from W1.

At size 29 the other locks are too generous in one direction of each pair. L25b against L25a is 127 of 2,000, too generous, and L25a against L25b is 92 of 2,000, which holds. L50b against L50a is 126 of 2,000, too generous, and L50a against L50b is 104 of 2,000, which holds. L75a against L75b is 122 of 2,000, too generous, and L75b against L75a is 81 of 2,000, which holds. Knowing the level without knowing the locks did not make the reference safe in these worlds at size 29. The two directions are not the same studies.

| Group | Level | Word | Too generous |
| --- | --- | --- | --- |
| clock | 50 | too-generous | yes |
| clock | 75 | too-generous | yes |
| hunt-number | 50 | holds | no |
| hunt-number | 75 | holds | no |
| other-locks | 50 | too-generous | yes |
| other-locks | 75 | too-generous | yes |

### Clock

| Level | Cue | Count | Matched count | Level word | Draws disagree |
| --- | --- | --- | --- | --- | --- |
| 25 | L25a | 97/2000 holds | 111/2000 holds | holds | no |
| 25 | L25b | 106/2000 holds | 102/2000 holds | holds | no |
| 50 | L50a | 125/2000 too-generous | 94/2000 holds | too-generous | yes |
| 50 | L50b | 104/2000 holds | 103/2000 holds | too-generous | yes |
| 75 | L75a | 136/2000 too-generous | 102/2000 holds | too-generous | yes |
| 75 | L75b | 101/2000 holds | 96/2000 holds | too-generous | yes |
| 100 | W1 | 117/2000 holds | 90/2000 holds | holds | no |

| First too-generous level | Move | Series |
| --- | --- | --- |
| 50 | does-not-rise | 101.5, 114.5, 118.5, 117.0 |

### Hunt-number

| Level | Cue | Count | Matched count | Level word | Draws disagree |
| --- | --- | --- | --- | --- | --- |
| 0 | W0 | 93/2000 holds | 105/2000 holds | holds | no |
| 25 | L25a | 77/2000 too-strict | 111/2000 holds | disagree | yes |
| 25 | L25b | 98/2000 holds | 102/2000 holds | disagree | yes |
| 50 | L50a | 85/2000 holds | 94/2000 holds | holds | no |
| 50 | L50b | 93/2000 holds | 103/2000 holds | holds | no |
| 75 | L75a | 110/2000 holds | 102/2000 holds | holds | no |
| 75 | L75b | 87/2000 holds | 96/2000 holds | holds | no |

| First too-generous level | Move | Series |
| --- | --- | --- |
| none | does-not-rise | 98.5, 89.0, 87.5, 93.0 |

### Other locks

| Level | Cue | Count | Matched count | Level word | Draws disagree |
| --- | --- | --- | --- | --- | --- |
| 25 | L25a | 92/2000 holds | 111/2000 holds | too-generous | yes |
| 25 | L25b | 127/2000 too-generous | 102/2000 holds | too-generous | yes |
| 50 | L50a | 104/2000 holds | 94/2000 holds | too-generous | yes |
| 50 | L50b | 126/2000 too-generous | 103/2000 holds | too-generous | yes |
| 75 | L75a | 122/2000 too-generous | 102/2000 holds | too-generous | yes |
| 75 | L75b | 81/2000 holds | 96/2000 holds | too-generous | yes |

| First too-generous level | Move | Series |
| --- | --- | --- |
| 25 | same-level | none |

## Size 7

**(a) The plan's reading.** Against the clock, level 25 holds in both draws, 83 and 113 of 2,000. At 50, draw a is 110 of 2,000, which holds, and draw b is 124 of 2,000, too generous. At 75, draw a is 129 of 2,000, too generous, and draw b is 101 of 2,000, which holds. At 100, W1 is 144 of 2,000, too generous. The matched count is 83 of 2,000, which holds. The first too-generous level is 50. The count does not rise with the distance from W0. The plan's words are "`Rf` holds at 25, 50, 75 and 100" and "the first too-generous level is none". Both lines are wrong: 50, 75 and 100 are too generous, and the first too-generous level is 50. Level 25 holds. "the count does not rise with distance from W0" is right.

All seven hunt-number cells at size 7 hold. The first too-generous level is none. The distance-ordered means are 91.5, 92.0, 96.5 and 113.0, and under the plan's rule that series rises. The plan's words "`Rf` holds at 0, 25, 50 and 75" and "the first too-generous level is none" are right. "the count does not rise with distance from W1" is wrong.

The other locks at size 7 are too generous at 25 and at 50, in one direction of each pair: L25b is 131 of 2,000 and L50b is 123 of 2,000. The other direction holds, at 83 and 101 of 2,000. At 75 both directions hold, 116 and 82 of 2,000. The plan's words are "`Rf` holds at 25, 50 and 75". That line is wrong, because 25 and 50 are too generous.

### Clock

| Level | Cue | Count | Matched count | Level word | Draws disagree |
| --- | --- | --- | --- | --- | --- |
| 25 | L25a | 83/2000 holds | 95/2000 holds | holds | no |
| 25 | L25b | 113/2000 holds | 102/2000 holds | holds | no |
| 50 | L50a | 110/2000 holds | 93/2000 holds | too-generous | yes |
| 50 | L50b | 124/2000 too-generous | 109/2000 holds | too-generous | yes |
| 75 | L75a | 129/2000 too-generous | 86/2000 holds | too-generous | yes |
| 75 | L75b | 101/2000 holds | 85/2000 holds | too-generous | yes |
| 100 | W1 | 144/2000 too-generous | 83/2000 holds | too-generous | no |

| First too-generous level | Move | Series |
| --- | --- | --- |
| 50 | does-not-rise | 98.0, 117.0, 115.0, 144.0 |

### Hunt-number

| Level | Cue | Count | Matched count | Level word | Draws disagree |
| --- | --- | --- | --- | --- | --- |
| 0 | W0 | 113/2000 holds | 109/2000 holds | holds | no |
| 25 | L25a | 84/2000 holds | 95/2000 holds | holds | no |
| 25 | L25b | 109/2000 holds | 102/2000 holds | holds | no |
| 50 | L50a | 87/2000 holds | 93/2000 holds | holds | no |
| 50 | L50b | 97/2000 holds | 109/2000 holds | holds | no |
| 75 | L75a | 100/2000 holds | 86/2000 holds | holds | no |
| 75 | L75b | 83/2000 holds | 85/2000 holds | holds | no |

| First too-generous level | Move | Series |
| --- | --- | --- |
| none | rise | 91.5, 92.0, 96.5, 113.0 |

### Other locks

| Level | Cue | Count | Matched count | Level word | Draws disagree |
| --- | --- | --- | --- | --- | --- |
| 25 | L25a | 83/2000 holds | 95/2000 holds | too-generous | yes |
| 25 | L25b | 131/2000 too-generous | 102/2000 holds | too-generous | yes |
| 50 | L50a | 101/2000 holds | 93/2000 holds | too-generous | yes |
| 50 | L50b | 123/2000 too-generous | 109/2000 holds | too-generous | yes |
| 75 | L75a | 116/2000 holds | 86/2000 holds | holds | no |
| 75 | L75b | 82/2000 holds | 85/2000 holds | holds | no |

| First too-generous level | Move | Series |
| --- | --- | --- |
| 25 | same-level | none |

## The paired reading, added after the results

**(b) Added after the results. Not in the plan.** 13 of 40 cells are marked at .05, and 7 of those 13 are marked at .05 / 40. Two of 40 would be marked at .05 by chance. The three references of a cue world share their studies, so these are not 40 separate tests. This is a description of one run. The plan's rule is the headline. This section does not pick one reading as the right one.

The clock reference, all five marked at .05 / 40, each with more studies found under the clock than under the matched reference. L50a at size 29 is 57 against 26 (125 of 2,000, too generous). L75a at size 7 is 61 against 18 (129 of 2,000, too generous). L75a at size 29 is 52 against 18 (136 of 2,000, too generous). W1 at size 7 is 84 against 23 (144 of 2,000, too generous). W1 at size 29 is 44 against 17 (117 of 2,000, which holds).

The hunt-number reference has one marked cell, at .05 / 40, in the other direction. L25a at size 29 is 16 against 50 (77 of 2,000, too strict).

The other locks have one cell at .05 / 40 and six at .05 only. L75a at size 7 is 50 against 20, marked at .05 / 40, and the count is 116 of 2,000, which holds. At .05 only, and with more studies under the other locks: L25b at size 7 is 54 against 25 (131 of 2,000, too generous), L25b at size 29 is 41 against 16 (127 of 2,000, too generous), L50b at size 29 is 45 against 22 (126 of 2,000, too generous), and L75a at size 29 is 33 against 13 (122 of 2,000, too generous). At .05 only, and with fewer studies under the other locks: L25a at size 29 is 18 against 37 (92 of 2,000, which holds), and L75b at size 29 is 13 against 28 (81 of 2,000, which holds).

Where the plan's word and the paired mark disagree, both stay on the page. The clock reference on L50b at size 7 is 124 of 2,000, too generous by the plan's rule, with a split of 49 against 34 and no mark. The clock reference on W1 at size 29 is 117 of 2,000, which holds, with 44 against 17 and a mark at .05 / 40. The same split of readings shows up elsewhere in this run. The other locks on L50b at size 7 are 123 of 2,000, too generous, with 48 against 34 and no mark. The other locks on L75a at size 7 hold, at 116 of 2,000, and are marked at .05 / 40, 50 against 20. The other locks on L25a at size 29 hold, at 92 of 2,000, and are marked at .05, 18 against 37. The other locks on L75b at size 29 hold, at 81 of 2,000, and are marked at .05, 13 against 28.

One cell is off 5% on the low side by both readings: the hunt-number reference on L25a at size 29 is too strict, at 77 of 2,000, and is marked at .05 / 40, 16 against 50.

The pairing isolates the reference: the cues and the studies are the same. It does not isolate why a reference fails.

| Group | Cue | Reference | Size | Matched | Other | More | Fewer | p | Mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clock | L25a | W0 | 7 | 95/2000 | 83/2000 | 20 | 32 | 0.1263 | no mark |
| clock | L25a | W0 | 29 | 111/2000 | 97/2000 | 16 | 30 | 0.0541 | no mark |
| clock | L25b | W0 | 7 | 102/2000 | 113/2000 | 36 | 25 | 0.2000 | no mark |
| clock | L25b | W0 | 29 | 102/2000 | 106/2000 | 25 | 21 | 0.6587 | no mark |
| clock | L50a | W0 | 7 | 93/2000 | 110/2000 | 49 | 32 | 0.0748 | no mark |
| clock | L50a | W0 | 29 | 94/2000 | 125/2000 | 57 | 26 | 0.0009 | marked-at-.05/40 |
| clock | L50b | W0 | 7 | 109/2000 | 124/2000 | 49 | 34 | 0.1239 | no mark |
| clock | L50b | W0 | 29 | 103/2000 | 104/2000 | 28 | 27 | 1.0000 | no mark |
| clock | L75a | W0 | 7 | 86/2000 | 129/2000 | 61 | 18 | 0.0000 | marked-at-.05/40 |
| clock | L75a | W0 | 29 | 102/2000 | 136/2000 | 52 | 18 | 0.0001 | marked-at-.05/40 |
| clock | L75b | W0 | 7 | 85/2000 | 101/2000 | 53 | 37 | 0.1133 | no mark |
| clock | L75b | W0 | 29 | 96/2000 | 101/2000 | 38 | 33 | 0.6353 | no mark |
| clock | W1 | W0 | 7 | 83/2000 | 144/2000 | 84 | 23 | 0.0000 | marked-at-.05/40 |
| clock | W1 | W0 | 29 | 90/2000 | 117/2000 | 44 | 17 | 0.0007 | marked-at-.05/40 |
| hunt-number | W0 | W1 | 7 | 109/2000 | 113/2000 | 41 | 37 | 0.7343 | no mark |
| hunt-number | W0 | W1 | 29 | 105/2000 | 93/2000 | 26 | 38 | 0.1686 | no mark |
| hunt-number | L25a | W1 | 7 | 95/2000 | 84/2000 | 32 | 43 | 0.2480 | no mark |
| hunt-number | L25a | W1 | 29 | 111/2000 | 77/2000 | 16 | 50 | 0.0000 | marked-at-.05/40 |
| hunt-number | L25b | W1 | 7 | 102/2000 | 109/2000 | 43 | 36 | 0.4999 | no mark |
| hunt-number | L25b | W1 | 29 | 102/2000 | 98/2000 | 28 | 32 | 0.6989 | no mark |
| hunt-number | L50a | W1 | 7 | 93/2000 | 87/2000 | 25 | 31 | 0.5044 | no mark |
| hunt-number | L50a | W1 | 29 | 94/2000 | 85/2000 | 18 | 27 | 0.2327 | no mark |
| hunt-number | L50b | W1 | 7 | 109/2000 | 97/2000 | 25 | 37 | 0.1619 | no mark |
| hunt-number | L50b | W1 | 29 | 103/2000 | 93/2000 | 13 | 23 | 0.1325 | no mark |
| hunt-number | L75a | W1 | 7 | 86/2000 | 100/2000 | 33 | 19 | 0.0704 | no mark |
| hunt-number | L75a | W1 | 29 | 102/2000 | 110/2000 | 27 | 19 | 0.3020 | no mark |
| hunt-number | L75b | W1 | 7 | 85/2000 | 83/2000 | 26 | 28 | 0.8919 | no mark |
| hunt-number | L75b | W1 | 29 | 96/2000 | 87/2000 | 15 | 24 | 0.1996 | no mark |
| other-locks | L25a | L25b | 7 | 95/2000 | 83/2000 | 25 | 37 | 0.1619 | no mark |
| other-locks | L25a | L25b | 29 | 111/2000 | 92/2000 | 18 | 37 | 0.0145 | marked-at-.05 |
| other-locks | L25b | L25a | 7 | 102/2000 | 131/2000 | 54 | 25 | 0.0015 | marked-at-.05 |
| other-locks | L25b | L25a | 29 | 102/2000 | 127/2000 | 41 | 16 | 0.0013 | marked-at-.05 |
| other-locks | L50a | L50b | 7 | 93/2000 | 101/2000 | 40 | 32 | 0.4096 | no mark |
| other-locks | L50a | L50b | 29 | 94/2000 | 104/2000 | 36 | 26 | 0.2529 | no mark |
| other-locks | L50b | L50a | 7 | 109/2000 | 123/2000 | 48 | 34 | 0.1507 | no mark |
| other-locks | L50b | L50a | 29 | 103/2000 | 126/2000 | 45 | 22 | 0.0067 | marked-at-.05 |
| other-locks | L75a | L75b | 7 | 86/2000 | 116/2000 | 50 | 20 | 0.0004 | marked-at-.05/40 |
| other-locks | L75a | L75b | 29 | 102/2000 | 122/2000 | 33 | 13 | 0.0045 | marked-at-.05 |
| other-locks | L75b | L75a | 7 | 85/2000 | 82/2000 | 28 | 31 | 0.7948 | no mark |
| other-locks | L75b | L75a | 29 | 96/2000 | 81/2000 | 13 | 28 | 0.0275 | marked-at-.05 |

### Plan word against paired mark

| Bench word | No mark | Marked at .05 | Marked at .05/40 |
| --- | --- | --- | --- |
| holds | 25 | 2 | 2 |
| too-generous | 2 | 4 | 4 |
| too-strict | 0 | 0 | 1 |

## Mean and spread of the worlds

**(a) The plan's sign.** On the exposure-false `SCORE` lines, the plan predicted that the line of W1 minus the line of W0 is positive. W1 is +0.002772 and W0 is −0.000155, so the gap is +0.002927. That prediction is right. Exposure true is the prefix grid. It is printed in [mismatch.txt](mismatch.txt) and it is not a cell. The sign uses exposure false only.

Mean is the `SCORE` line at exposure no, over 29 listeners. Mean sd is the `SPREAD` line: the mean, over those listeners, of the standard deviation of the list score across a listener's strangers.

| World | Listeners | Mean | Minimum | Maximum | Mean sd across strangers | Smallest sd | Largest sd |
| --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 29 | -0.000155 | -0.017658 | +0.021543 | 0.087017 | 0.058914 | 0.162415 |
| L25a | 29 | +0.000776 | -0.024480 | +0.043344 | 0.086794 | 0.057068 | 0.136367 |
| L25b | 29 | -0.001018 | -0.024218 | +0.043815 | 0.089259 | 0.051422 | 0.153136 |
| L50a | 29 | +0.004220 | -0.036588 | +0.066049 | 0.089378 | 0.054190 | 0.159207 |
| L50b | 29 | +0.000206 | -0.025309 | +0.065508 | 0.090135 | 0.055680 | 0.168437 |
| L75a | 29 | +0.003675 | -0.030540 | +0.076639 | 0.090815 | 0.044287 | 0.160401 |
| L75b | 29 | +0.002966 | -0.035286 | +0.079444 | 0.088655 | 0.057783 | 0.176770 |
| W1 | 29 | +0.002772 | -0.034289 | +0.090017 | 0.093493 | 0.052359 | 0.153654 |

**(c) Explanation only.** Gap is the cue world's exposure-false mean minus the reference world's. Spread ratio is the cue world's mean sd divided by the reference world's. A study is found on either side of the reference sets, so a gap of either sign would suggest more studies found under the other reference. A spread ratio above 1 would suggest more, because the reference strangers spread less, and a ratio below 1 fewer. When the two agree, that is the suggested direction. With a ratio below 1 they oppose each other, and the column says disagree. These are guesses about counts on made-up studies. They are not a cause. The remark that sets them beside the paired marks was added after the results. A first version of this column gave the gap a sign, as if a negative gap suggested fewer; a review of this pull request pointed out that the count is two-sided, and the column, the sentence below and the count for the ratio alone are the corrected ones.

Of 13 marked cells, 10 have the paired direction that the gap and the spread ratio both suggest. 3 marked cells have the gap and the ratio pointing opposite ways: hunt-number L25a size 29, other-locks L25a size 29, other-locks L75b size 29. The spread ratio alone gives the paired direction in 13 of 13 marked cells and in 34 of 40 cells. A ratio belongs to a cue world and a reference world and not to a size: the 40 cells are 20 such pairs of worlds, and the marked cells are 9 of them. The gap and the spread ratio do not sort the cells. L75b against the clock: size 7 gap +0.003121 ratio 1.0188 suggested more direction more 53 against 37 no mark holds; size 29 gap +0.003121 ratio 1.0188 suggested more direction more 38 against 33 no mark holds.

L75b against the clock is one place they miss. The gap is positive and the spread ratio is above 1 at both sizes, the suggested direction is more, and neither cell is marked. Both counts are 101 of 2,000, which holds. L75a against the same clock has a larger gap and a larger ratio, and both of those cells are marked and too generous. The same suggestion, more, also sits on clock cells that are not marked: L25b at both sizes, L50a at size 7, and L50b at both sizes. The spread ratio alone gives the direction of the split in all 13 marked cells, which are 9 pairs of worlds, two of them the reverse of two others (L25a with L25b, L75a with L75b). It gives the direction in 34 of all 40 cells. It does not say which cells are marked. The reason is not established.

| Group | Cue | Reference | Size | Gap | Spread ratio | Paired direction | Suggested | Mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clock | L25a | W0 | 7 | +0.000931 | 0.9974 | fewer | disagree | no mark |
| clock | L25a | W0 | 29 | +0.000931 | 0.9974 | fewer | disagree | no mark |
| clock | L25b | W0 | 7 | -0.000863 | 1.0258 | more | more | no mark |
| clock | L25b | W0 | 29 | -0.000863 | 1.0258 | more | more | no mark |
| clock | L50a | W0 | 7 | +0.004375 | 1.0271 | more | more | no mark |
| clock | L50a | W0 | 29 | +0.004375 | 1.0271 | more | more | marked-at-.05/40 |
| clock | L50b | W0 | 7 | +0.000361 | 1.0358 | more | more | no mark |
| clock | L50b | W0 | 29 | +0.000361 | 1.0358 | more | more | no mark |
| clock | L75a | W0 | 7 | +0.003830 | 1.0436 | more | more | marked-at-.05/40 |
| clock | L75a | W0 | 29 | +0.003830 | 1.0436 | more | more | marked-at-.05/40 |
| clock | L75b | W0 | 7 | +0.003121 | 1.0188 | more | more | no mark |
| clock | L75b | W0 | 29 | +0.003121 | 1.0188 | more | more | no mark |
| clock | W1 | W0 | 7 | +0.002927 | 1.0744 | more | more | marked-at-.05/40 |
| clock | W1 | W0 | 29 | +0.002927 | 1.0744 | more | more | marked-at-.05/40 |
| hunt-number | W0 | W1 | 7 | -0.002927 | 0.9307 | more | disagree | no mark |
| hunt-number | W0 | W1 | 29 | -0.002927 | 0.9307 | fewer | disagree | no mark |
| hunt-number | L25a | W1 | 7 | -0.001996 | 0.9283 | fewer | disagree | no mark |
| hunt-number | L25a | W1 | 29 | -0.001996 | 0.9283 | fewer | disagree | marked-at-.05/40 |
| hunt-number | L25b | W1 | 7 | -0.003790 | 0.9547 | more | disagree | no mark |
| hunt-number | L25b | W1 | 29 | -0.003790 | 0.9547 | fewer | disagree | no mark |
| hunt-number | L50a | W1 | 7 | +0.001448 | 0.9560 | fewer | disagree | no mark |
| hunt-number | L50a | W1 | 29 | +0.001448 | 0.9560 | fewer | disagree | no mark |
| hunt-number | L50b | W1 | 7 | -0.002566 | 0.9641 | fewer | disagree | no mark |
| hunt-number | L50b | W1 | 29 | -0.002566 | 0.9641 | fewer | disagree | no mark |
| hunt-number | L75a | W1 | 7 | +0.000903 | 0.9714 | more | disagree | no mark |
| hunt-number | L75a | W1 | 29 | +0.000903 | 0.9714 | more | disagree | no mark |
| hunt-number | L75b | W1 | 7 | +0.000194 | 0.9483 | fewer | disagree | no mark |
| hunt-number | L75b | W1 | 29 | +0.000194 | 0.9483 | fewer | disagree | no mark |
| other-locks | L25a | L25b | 7 | +0.001794 | 0.9724 | fewer | disagree | no mark |
| other-locks | L25a | L25b | 29 | +0.001794 | 0.9724 | fewer | disagree | marked-at-.05 |
| other-locks | L25b | L25a | 7 | -0.001794 | 1.0284 | more | more | marked-at-.05 |
| other-locks | L25b | L25a | 29 | -0.001794 | 1.0284 | more | more | marked-at-.05 |
| other-locks | L50a | L50b | 7 | +0.004014 | 0.9916 | more | disagree | no mark |
| other-locks | L50a | L50b | 29 | +0.004014 | 0.9916 | more | disagree | no mark |
| other-locks | L50b | L50a | 7 | -0.004014 | 1.0085 | more | more | no mark |
| other-locks | L50b | L50a | 29 | -0.004014 | 1.0085 | more | more | marked-at-.05 |
| other-locks | L75a | L75b | 7 | +0.000709 | 1.0244 | more | more | marked-at-.05/40 |
| other-locks | L75a | L75b | 29 | +0.000709 | 1.0244 | more | more | marked-at-.05 |
| other-locks | L75b | L75a | 7 | -0.000709 | 0.9762 | fewer | disagree | no mark |
| other-locks | L75b | L75a | 29 | -0.000709 | 0.9762 | fewer | disagree | marked-at-.05 |

## The two draws

**(a) The plan's reading of the draws.** At size 29, against the clock, draw a is the one the rule calls too generous at 50 (125 of 2,000) and at 75 (136 of 2,000). Draw b holds, at 104 and 101 of 2,000. **(b) The paired marks, added after the results,** mark draw a at both of those levels and do not mark draw b.

At size 7 the two draws also differ at 50 and at 75, and it is not the same draw. At 50, draw b is 124 of 2,000, too generous, and draw a is 110 of 2,000, which holds. Neither size-7 cell at level 50 is marked. At 75, draw a is 129 of 2,000, too generous, and it is marked. Draw b is 101 of 2,000, which holds, and it is not marked.

A level is not one thing in these worlds: two cue worlds of the same level gave different answers against the clock. What this run can and cannot say about that is narrow. A `SCORE` line uses no seed, so the gap between the two draws of a level in the mean list score is the locks alone: at 50, draw a is +0.004220 and draw b is +0.000206. The counts are another matter. Each draw's cells use that draw's own seeds, so a difference between the counts of draw a and draw b is the locks and the seeds together, as in T-5690. The paired split removes the seeds from the comparison of two references inside one draw, not from the comparison of two draws. The page does not say why the draws differ.

## Predictions one by one

Each line is one prediction, in the plan's words, judged as written. A line is right, wrong, or cannot be told. The 14 wrong lines are named in the lead.

27 predictions: 13 right, 14 wrong, 0 cannot be told.

| Prediction | Plan | Result | Verdict |
| --- | --- | --- | --- |
| Clock, size 29, level 25 | At cue level 25, `Rf` holds. | holds; L25a 97/2000 holds, L25b 106/2000 holds | right |
| Clock, size 29, level 50 | At 50, `Rf` holds. | too-generous, the draws disagree; L50a 125/2000 too-generous, L50b 104/2000 holds | wrong |
| Clock, size 29, level 75 | At 75, `Rf` holds. | too-generous, the draws disagree; L75a 136/2000 too-generous, L75b 101/2000 holds | wrong |
| Clock, size 29, level 100 | At 100, cue world W1, `Rf` holds. | holds; W1 117/2000 holds | right |
| Clock, size 29, move | The count does not rise with the distance from W0. | does-not-rise (101.5, 114.5, 118.5, 117.0) | right |
| Clock, size 29, first too-generous level | The first too-generous level is none. | 50 | wrong |
| Hunt-number, size 29, level 0 | At cue level 0, cue world W0, `Rf` holds. | holds; W0 93/2000 holds | right |
| Hunt-number, size 29, level 25 | At 25, `Rf` holds. | disagree, the draws disagree; L25a 77/2000 too-strict, L25b 98/2000 holds | wrong |
| Hunt-number, size 29, level 50 | At 50, `Rf` holds. | holds; L50a 85/2000 holds, L50b 93/2000 holds | right |
| Hunt-number, size 29, level 75 | At 75, `Rf` holds. | holds; L75a 110/2000 holds, L75b 87/2000 holds | right |
| Hunt-number, size 29, move | The count does not rise with the distance from W1. | does-not-rise (98.5, 89.0, 87.5, 93.0) | right |
| Hunt-number, size 29, first too-generous level | The first too-generous level is none. | none | right |
| Other locks, size 29, level 25 | At 25, `Rf` holds. | too-generous, the draws disagree; L25a 92/2000 holds, L25b 127/2000 too-generous | wrong |
| Other locks, size 29, level 50 | At 50, `Rf` holds. | too-generous, the draws disagree; L50a 104/2000 holds, L50b 126/2000 too-generous | wrong |
| Other locks, size 29, level 75 | At 75, `Rf` holds. | too-generous, the draws disagree; L75a 122/2000 too-generous, L75b 81/2000 holds | wrong |
| Other locks, size 29, no level distance | There is no level distance to rise along. | same-level (none) | right |
| Clock, size 7, holds at 25, 50, 75 and 100 | `Rf` holds at 25, 50, 75 and 100 | level 25 holds; L25a 83/2000 holds, L25b 113/2000 holds; level 50 too-generous, the draws disagree; L50a 110/2000 holds, L50b 124/2000 too-generous; level 75 too-generous, the draws disagree; L75a 129/2000 too-generous, L75b 101/2000 holds; level 100 too-generous; W1 144/2000 too-generous | wrong |
| Clock, size 7, move | the count does not rise with distance from W0 | does-not-rise (98.0, 117.0, 115.0, 144.0) | right |
| Clock, size 7, first too-generous level | The first too-generous level is none. | 50 | wrong |
| Hunt-number, size 7, holds at 0, 25, 50 and 75 | `Rf` holds at 0, 25, 50 and 75 | level 0 holds; W0 113/2000 holds; level 25 holds; L25a 84/2000 holds, L25b 109/2000 holds; level 50 holds; L50a 87/2000 holds, L50b 97/2000 holds; level 75 holds; L75a 100/2000 holds, L75b 83/2000 holds | right |
| Hunt-number, size 7, move | the count does not rise with distance from W1 | rise (91.5, 92.0, 96.5, 113.0) | wrong |
| Hunt-number, size 7, first too-generous level | The first too-generous level is none. | none | right |
| Other locks, size 7, holds at 25, 50 and 75 | `Rf` holds at 25, 50 and 75 | level 25 too-generous, the draws disagree; L25a 83/2000 holds, L25b 131/2000 too-generous; level 50 too-generous, the draws disagree; L50a 101/2000 holds, L50b 123/2000 too-generous; level 75 holds; L75a 116/2000 holds, L75b 82/2000 holds | wrong |
| The two draws share a word | The two draws of a level are predicted to share the word, so the level is not marked as disagreeing. | 10 of 18 two-draw levels disagree: clock size 29 level 50; clock size 29 level 75; hunt-number size 29 level 25; other-locks size 29 level 25; other-locks size 29 level 50; other-locks size 29 level 75; clock size 7 level 50; clock size 7 level 75; other-locks size 7 level 25; other-locks size 7 level 50 | wrong |
| All three references at 50 and at 75 | At 50 and at 75, all three references hold, | clock size 29 level 50 too-generous; clock size 29 level 75 too-generous; other-locks size 29 level 50 too-generous; other-locks size 29 level 75 too-generous; clock size 7 level 50 too-generous; clock size 7 level 75 too-generous; other-locks size 7 level 50 too-generous | wrong |
| Headline | The headline answer is that `Rf` is not too generous at size 29, clock reference, levels 50 and 75. | level 50 too-generous, the draws disagree; L50a 125/2000 too-generous, L50b 104/2000 holds; level 75 too-generous, the draws disagree; L75a 136/2000 too-generous, L75b 101/2000 holds | wrong |
| Sign of the gap | On the exposure-false `SCORE` lines, the line of W1 minus the line of W0 is positive. W1 sits above W0. | W1 +0.002772 minus W0 -0.000155 = +0.002927 | right |

## What this shows and does not show

With the reference strangers placed as the cues are, `Rf` holds in all 16 matched cells this page compares against ([T-5632](../tag-bench-runs/README.md) for W0 and W1, [T-5690](../tag-world-between/README.md) for the six `Lq` worlds). On a real pair the analyst cannot do that. In these made-up worlds, placing the reference by hunt number was not too generous in any of the 14 cells that were run. Placing it by the clock was too generous where the cue world shared half or more of its hunts, in some draws: at size 29, draw a at 50 and at 75; at size 7, draw b at 50, draw a at 75, and W1 at 144 of 2,000. W1 at size 29 is 117 of 2,000, which holds, and level 25 holds in both draws at both sizes. This is one extract, one way of sharing hunts, and null cells only. It says nothing about how often the hunt-number reference finds a real response. Every power count for `Rf` so far was made with a matched reference: the planted cells of [the bench page](../../tools/tag-onset-bench.md#responses-put-in), which use the bench's own count and not the nearer-side count of this page, and those of #5645 and #5655, which are open and not on this branch.

The plan's limit, in its words: "Locking whole hunts is one way of many for two whales to share hunts. The worlds are made-up, and the strangers never shared a sea hour with the listener. Two real encounters set the target levels. A reference that holds here is not shown to be safe on a real pair. One that fails here at a level real pairs reach has a named reason to be distrusted there. The cells are null cells: nothing here says how often any reference finds a real response. The three reference choices are read on the same studies."

The plan named two explanations before the run: a hunt-phase shift, and a reference band wide enough to cover a gap of a few thousandths of a buzz. **(c)** Those stay guesses. The gap and the spread do not sort the marked cells from the unmarked ones. The pairing isolates the reference and does not isolate why a reference fails. A cause is not claimed.

This is a check of methods on made-up worlds. It is exploratory. It claims nothing about whales. It cannot move the progress bar. No row of the discovery table changes.

## Counted once more

Check A reran the four published cells of [T-5632](../tag-bench-runs/README.md) through this task's builder, with the reference placed as the cues are, before any new cell. 90 of 90 comparisons passed. Check C, on the 40 new cells: each comparison other than `Rf` printed the count of the published matched cell, 588 PASS. An `Rf` line is marked allowed, because that comparison is the one that reads the reference.

| Check | Result |
| --- | --- |
| A | 90 of 90 PASS |
| C | 588 PASS |

The recount is a second count of `Rf`, written from the plan before the full run and without reading `mismatch.py`. It agrees on 40 of 40 new cells. The 16 published matched counts agree with the level lines.

| Group | Cells | The same |
| --- | --- | --- |
| clock | 14 | 14 of 14 |
| hunt-number | 14 | 14 of 14 |
| other-locks | 12 | 12 of 12 |

recount: 40 of 40 cells the same. The 16 published matched counts agree with the level lines.

## How to repeat it

No manual step. `test_mismatch.py` and `test_table.py` use no extract. `recount.py` and `paired.py` print and write nothing, so each is checked with `diff` against the committed file, and a matching run prints nothing. The full command took about 15 minutes on 12 processes. The same command with `--jobs 7` wrote the same bytes of `checks.txt` and `mismatch.txt`. Those two files contain no job count and no time. `table.py` reads the four output files, writes `tables.md`, and prints the same bytes. `table.py --check` writes nothing and exits with an error if `tables.md` is not that print.

```sh
python3 -I experiments/tag-ref-mismatch/test_mismatch.py
python3 -I experiments/tag-ref-mismatch/test_table.py
python3 -I -B experiments/tag-ref-mismatch/recount.py experiments/tag-ref-mismatch/mismatch.txt | diff experiments/tag-ref-mismatch/recount.txt -
python3 -I -B experiments/tag-ref-mismatch/paired.py | diff experiments/tag-ref-mismatch/paired.txt -
python3 -I experiments/tag-ref-mismatch/mismatch.py --jobs 12
python3 -I experiments/tag-ref-mismatch/table.py
python3 -I experiments/tag-ref-mismatch/table.py --check
```

## Credits

Sound: Alec Burslem, Patrick Miller and Saana Isojunno, and the Norwegian field and acoustic teams, [S2648R](../../SOURCES.md), CC BY 4.0, as [the bench](../../tools/tag-onset-bench.md) credits them. The program reads the committed extract and checks its SHA-256 before using it.

The parents are [T-5605](../../tools/tag-onset-bench.md), the bench, [T-5632](../tag-bench-runs/README.md), the nearer-side count, and [T-5690](../tag-world-between/README.md), the worlds between the clock and locked hunts. [#5677](https://github.com/DenisSergeevitch/whales2human/pull/5677) (track T-5677, not on this branch) supplied the two target levels, 0.57 and 0.84. The supervisor ran the full command, on 12 processes and on 7, wrote the recount, and after the results wrote the paired reading. The tables and this page were written afterwards from the outputs, with no study run for them. After a review led to changes in the program, the supervisor ran the full command once more, on 10 processes, and the two output files came out with the same bytes.

## Next steps

A reference placed by the measured overlap of the real pair, rather than by a made-up share of locked hunts.

The power of the hunt-number reference on planted responses. The cells on this page are null cells.

More draws of the locks, at the same levels, with the seeds held apart from the locks.

A second way of sharing hunts, other than locking whole hunts.
