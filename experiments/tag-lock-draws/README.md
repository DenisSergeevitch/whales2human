@lari4 · [#5737](https://github.com/DenisSergeevitch/whales2human/pull/5737) · T-5737 · 2 January 2027 · Exploratory · [Plan](plan.md) · [Program](locks.py) · [Tests](test_locks.py) · [Output](locks.txt) · [Checks](checks.txt) · [Worlds](worlds.txt) · [Table program](table.py) · [Table tests](test_table.py) · [Tables](tables.md) · [Recount program](recount.py) · [Recount](recount.txt)

*Claude Code (Opus 5.6) wrote the plan with its predictions, the program, the tables and this page, in two sessions from two briefs. A supervising session of Claude Code (Fable 5.2) wrote the briefs, which fixed the lock draws, the seed sets, the cells and the checks. It checked from the history that the plan was committed before the program, ran the full command between the two sessions, wrote [the recount](#counted-once-more) from the plan, and afterwards reran the tests, the table check and the recount, and held every number in the prose against the output files. No person recounted anything.*

# Which hunts are locked moves the false-alarm count of 10 of 15 comparisons at a half and of 10 of 15 at three quarters (made-up studies of 29 encounters on Norwegian tag records, eight lock draws on two seed sets)

**The question.** [T-5690](../tag-world-between/README.md) built made-up worlds between the clock and hunts locked by number, in two draws of the locks per level. Each draw had its own study seeds, so a difference between the two cells of a level could be the locks or the seeds. Here, at each of the levels 50 and 75, eight draws of the locks all run on the same two sets of 2,000 seeds, with 29 encounters and nothing planted.

**The result, by the plan's rule.** The locks move the count of 10 of the 15 comparisons at 50 and of 10 of 15 at 75. About 0.9 and 0.7 would cross the line if the lock draws were paired at random. Of the 40,320 pairings, a share of 0.000422 gives 10 or more at 50 and 0.000198 at 75. `Ck` at 75, which T-5690 left open, is **split**: too generous on both seed sets in 3 of 8 lock draws, on one in 3, on neither in 2. At 50 `Ck` is too generous on both sets in 5 of 8 and on one in 3, and `In` in 7 of 8 and on one in 1. The other 13 comparisons at 50 and the other 14 at 75 are on one side of the too-generous line in all eight draws on both sets: the locks move many counts and seldom that word.

**Wrong predictions.** 25 of 72 are wrong, 46 right, and 1 cannot be told. The plan said the locks would cross the line for `In` at both levels and `Mr` at 75 only, with 2 to 8 crossings of 30. There are 20, and 17 of the 30 calls are wrong: `Zs`, `Ta`, `Tn`, `S2`, `S20` and `Me` at both levels, `Zt`, `Oh` and `Mr` at 50, `Ck` and `Mp` at 75. The plan put `Ck` at 75 on both sets in 0 of 8 draws and on neither in at least 5, and `Ck` at 50 on both in 3 of 8 and "split". All four are wrong. So are the size of the lock spread and the median positions of `L50f` and `L50h`.

**The limits.** This is a check of methods on made-up studies. It claims nothing about whales. It is eight draws of one way of locking whole hunts, on one extract, at one size and two levels. "Not shown" is not "no effect": the test is blunt. Why a lock draw moves a comparison was not tested.

## Key

- **The made-up study.** A study pairs each of 29 listeners with a stranger, a tag of another encounter, whose buzz starts are the cues. The listener cannot have heard it. Nothing is planted, so every study a comparison "finds" is a false alarm.
- **W0** places the stranger's buzz by the clock. **W1** puts a buzz in the stranger's hunt `k` at the same fraction of the listener's hunt `k`.
- **Lq**, here `L50` and `L75`: each hunt of a stranger is locked with chance q of 100. A buzz of a locked hunt is placed as in W1, any other as in W0.
- **A lock draw** is one choice of which hunts are locked, for all pairs. There are eight, `a` to `h`. `a` and `b` are T-5690's. The same draw serves both levels: a hunt locked in `L50c` is locked in `L75c`.
- **A seed set** is the 2,000 study seeds of a cell. Set A is the seeds T-5690 used for draw `a` at that level, set B those for draw `b`. The seed picks the strangers.
- **The bench's words** for a count of 2,000: 80 or fewer is **too strict**, 81 to 119 **holds**, 120 or more is **too generous**. They are used for nothing else here.
- **Found** means p ≤ .05, by the nearer-side count for the eleven comparisons with a control, and by the only p of `Zb`, `Zf`, `Zs` and `Zt`.

The fifteen comparisons are described [on the bench page](../../tools/tag-onset-bench.md#what-each-comparison-does), `Mr` and `Zt` in [T-5632](../tag-bench-runs/README.md). In short:

- `Zb`, `Zf`, `Zs`, `Zt` read the encounter means against zero: a bootstrap, sign flips, a sign test, a t-test.
- `Ta`, `Tn`, `S2`, `S20` move all cues of a listener round the record. The last three refuse offsets under 60, 120 and 1,200 s.
- `Ck` moves them by 2 to 20 minutes. `In` turns them inside each hunt and gap.
- `Me` takes another second in the same third of the hunt or gap. `Mp` pools those cues. `Mr` moves each run of cues as one piece.
- `Oh` takes the same fraction of another hunt. `Rf` draws another stranger, placed by the same world.

## What was run

Eight lock draws by two seed sets by two levels is 32 cells of 2,000 studies. Four of them were published in T-5690: `a` on A and `b` on B at each level. They were run again first. 28 cells are new. The score is buzzing in the 120 s after the cue minus the 120 s before. There is no gap rule, and each band has 200 chance sets. Size 7 and level 25 were not run.

| Level | Seed set | Seeds | Lock draws | Published in T-5690 | New |
| --- | --- | --- | --- | --- | --- |
| 50 | A | 310,000 to 311,999 | a to h | a | 7 |
| 50 | B | 314,000 to 315,999 | a to h | b | 7 |
| 75 | A | 318,000 to 319,999 | a to h | a | 7 |
| 75 | B | 322,000 to 323,999 | a to h | b | 7 |

Check W compared this task's own cue lists for the four published worlds with those of T-5690: 9,184 of 9,184 lists and 232 of 232 blocks of stranger means are the same. Check A ran the four published cells through this task's path: 60 of 60 counts are the published ones. Either check would have stopped the run.

**What the design separates.** The two cells of a lock draw differ only in their seeds. The eight cells of a seed set differ only in their locks. So a difference between lock draws that comes back on the other seed set is the locks, up to chance. The design says nothing about why.

**What the cells share.** All 32 draw listeners and strangers from the same 29 encounters. The unit is the made-up study, and no count here is a sample of whales. The fifteen comparisons of a cell read the same 2,000 studies. The eight cells of a seed set use the same strangers.

## The reading rule

These are the plan's words, fixed before any new cell was run.

- `T[d] = A[d] + B[d]` and `D[d] = A[d] − B[d]` are the sum and the difference of the two counts of lock draw `d`. **F** is the spread of the eight sums over the spread of the eight differences, each about its own mean. "If a draw of the locks runs high, it runs high on both seed sets, and the sums spread more."
- **The line is F ≥ 3.787**, the upper 5% point of F with 7 and 7 degrees of freedom. At or over it, "the locks move this comparison's count". Below it, "not shown".
- **The lock spread** is the root of the covariance of the two columns, in studies of 2,000. **The seed spread left** is what remains between the two cells of a draw once the shift shared by all eight is taken out. "Lock over seed at most" is a one-sided 95% limit of the first over the second.
- **How blunt it is:** "If the lock spread equals the seed spread left, F crosses in 38% of tries. At half of it, 12%. At one and a half times, 68%. At twice, 86%."
- **The headline** counts the lock draws that are too generous on both seed sets, on one, on neither. Five or more on both is "mostly too generous", five or more on neither is "mostly not too generous", anything else is "split".
- **The orders.** The lock draws of set A are paired with those of set B in each of the 40,320 orders, the same order for all fifteen comparisons. That keeps the dependence between the comparisons.
- **An assumption the plan does not name** (found in review, after the results). The 5% of the F line, the powers above and the one-sided limit also need the noise of the eight counts of a seed set to be independent between the lock draws once the part shared by the set is taken out. The eight share their 2,000 seeds, so that is not given, and a single F reading could cross more or less often than 5% by chance. The count over the orders needs less: only that, with no effect of the locks, the noise is exchangeable between the lock draws. The draws are drawn alike and independently, so any two are expected to agree on the same share of hunts, which is a reason to expect that. It is not a measurement: if some of the realized draws resembled each other more than others, a small share would come up more often than it says. *Qualified on 2 January 2027 after a review of T-5805, which uses the same count; the first version said the orders do not need the assumption.* The mean number of crossings over the orders, 0.8954 and 0.7438 of 15, is near the 0.75 the line promises.

In the count tables **bold** is too generous, *italic* is too strict, and plain holds. "One sample" is the spread independent samples of one rate would have. "Two samples" is the same for a difference of two.

## Level 50

| Comparison | Set | a | b | c | d | e | f | g | h | Mean | SD | Min | Max | One sample |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Zb | A | **171** | **126** | **135** | **135** | **147** | **153** | **136** | **122** | 140.625 | 15.865 | 122 | 171 | 11.434 |
| Zb | B | **160** | **138** | **154** | **139** | **144** | **161** | **160** | **147** | 150.375 | 9.606 | 138 | 161 | 11.793 |
| Zf | A | 112 | 90 | 97 | 90 | 97 | 110 | 88 | *79* | 95.375 | 11.186 | 79 | 112 | 9.530 |
| Zf | B | 108 | 91 | 107 | 87 | 88 | 104 | 98 | 97 | 97.500 | 8.332 | 87 | 108 | 9.631 |
| Zs | A | *49* | *59* | *61* | *56* | *52* | 91 | *55* | *44* | 58.375 | 14.262 | 44 | 91 | 7.528 |
| Zs | B | *52* | *41* | *64* | *65* | *51* | 92 | *49* | *59* | 59.125 | 15.524 | 41 | 92 | 7.575 |
| Zt | A | 101 | 83 | 91 | 84 | 85 | 96 | *79* | *79* | 87.250 | 8.013 | 79 | 101 | 9.135 |
| Zt | B | 101 | 81 | 96 | 84 | 83 | 95 | 94 | 91 | 90.625 | 7.190 | 81 | 101 | 9.302 |
| Ta | A | **157** | **134** | **158** | **120** | **185** | **158** | **142** | **147** | 150.125 | 19.387 | 120 | 185 | 11.784 |
| Ta | B | **153** | **147** | **181** | **129** | **171** | **140** | **158** | **169** | 156.000 | 17.312 | 129 | 181 | 11.993 |
| Tn | A | **155** | **152** | **165** | **120** | **178** | **159** | **129** | **160** | 152.250 | 18.972 | 120 | 178 | 11.860 |
| Tn | B | **155** | **135** | **180** | **128** | **180** | **164** | **171** | **161** | 159.250 | 19.300 | 128 | 180 | 12.107 |
| S2 | A | **160** | **147** | **165** | **131** | **182** | **157** | **138** | **159** | 154.875 | 16.048 | 131 | 182 | 11.953 |
| S2 | B | **158** | **147** | **170** | **138** | **169** | **148** | **157** | **152** | 154.875 | 10.986 | 138 | 170 | 11.953 |
| S20 | A | **167** | **143** | **167** | **129** | **179** | **154** | **139** | **155** | 154.125 | 16.626 | 129 | 179 | 11.927 |
| S20 | B | **160** | **150** | **178** | **138** | **171** | **154** | **160** | **156** | 158.375 | 12.305 | 138 | 178 | 12.076 |
| Ck | A | **134** | **122** | **131** | **124** | **163** | **126** | **120** | **133** | 131.625 | 13.679 | 120 | 163 | 11.089 |
| Ck | B | **137** | 114 | **149** | 108 | **151** | 113 | **147** | **142** | 132.625 | 17.960 | 108 | 151 | 11.128 |
| In | A | **133** | **192** | **206** | **167** | **190** | 110 | **128** | **208** | 166.750 | 38.325 | 110 | 208 | 12.363 |
| In | B | **141** | **189** | **216** | **189** | **193** | **120** | **155** | **213** | 177.000 | 34.620 | 120 | 216 | 12.702 |
| Me | A | **258** | **277** | **303** | **262** | **301** | **308** | **280** | **297** | 285.750 | 19.256 | 258 | 308 | 15.650 |
| Me | B | **258** | **272** | **309** | **275** | **314** | **291** | **310** | **333** | 295.250 | 25.466 | 258 | 333 | 15.864 |
| Mp | A | **190** | **218** | **215** | **194** | **230** | **225** | **233** | **202** | 213.375 | 16.353 | 190 | 233 | 13.806 |
| Mp | B | **227** | **208** | **210** | **194** | **228** | **190** | **243** | **210** | 213.750 | 17.926 | 190 | 243 | 13.817 |
| Oh | A | **157** | **178** | **190** | **148** | **222** | **129** | **165** | **178** | 170.875 | 28.246 | 129 | 222 | 12.501 |
| Oh | B | **173** | **184** | **209** | **151** | **198** | **160** | **177** | **188** | 180.000 | 19.064 | 151 | 209 | 12.798 |
| Rf | A | 94 | 96 | 104 | 86 | 101 | 86 | 82 | 105 | 94.250 | 8.828 | 82 | 105 | 9.477 |
| Rf | B | 102 | 103 | 119 | 106 | 94 | 87 | 115 | 101 | 103.375 | 10.350 | 87 | 119 | 9.901 |
| Mr | A | **283** | **253** | **298** | **239** | **303** | **299** | **286** | **309** | 283.750 | 25.064 | 239 | 309 | 15.604 |
| Mr | B | **267** | **249** | **307** | **242** | **275** | **308** | **288** | **314** | 281.250 | 27.567 | 242 | 314 | 15.547 |

| Comparison | Mean A − B | SD of A − B | Two samples | F | Plan's word | Lock spread | Seed spread left | Lock over seed at most | F, draws c to h | Against 5.050 | Both | A only | B only | Neither | Headline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Zb | -9.750 | 12.848 | 16.426 | 3.167 | not shown | 9.458 | 9.085 | 2.345 | 1.966 | under | 8 | 0 | 0 | 0 | mostly-too-generous |
| Zf | -2.125 | 9.493 | 13.549 | 3.317 | not shown | 7.226 | 6.713 | 2.404 | 2.018 | under | 0 | 0 | 0 | 8 | mostly-not-too-generous |
| Zs | -0.750 | 9.867 | 10.679 | 8.129 | **the locks move it** | 13.173 | 6.977 | 3.859 | 17.062 | over | 0 | 0 | 0 | 8 | mostly-not-too-generous |
| Zt | -3.375 | 6.675 | 13.037 | 4.203 | **the locks move it** | 5.973 | 4.720 | 2.731 | 2.005 | under | 0 | 0 | 0 | 8 | mostly-not-too-generous |
| Ta | -5.875 | 15.941 | 16.814 | 4.317 | **the locks move it** | 14.516 | 11.272 | 2.770 | 4.270 | under | 8 | 0 | 0 | 0 | mostly-too-generous |
| Tn | -7.000 | 16.818 | 16.948 | 4.179 | **the locks move it** | 14.993 | 11.892 | 2.723 | 6.326 | over | 8 | 0 | 0 | 0 | mostly-too-generous |
| S2 | 0.000 | 10.268 | 16.905 | 6.175 | **the locks move it** | 11.679 | 7.260 | 3.346 | 5.771 | over | 8 | 0 | 0 | 0 | mostly-too-generous |
| S20 | -4.250 | 9.721 | 16.973 | 8.054 | **the locks move it** | 12.910 | 6.874 | 3.841 | 9.185 | over | 8 | 0 | 0 | 0 | mostly-too-generous |
| Ck | -1.000 | 15.892 | 15.710 | 3.036 | not shown | 11.338 | 11.238 | 2.291 | 2.655 | under | 5 | 3 | 0 | 0 | mostly-too-generous |
| In | -10.250 | 9.852 | 17.726 | 53.957 | **the locks move it** | 35.849 | 6.967 | 10.083 | 65.895 | over | 7 | 0 | 1 | 0 | mostly-too-generous |
| Me | -9.500 | 17.574 | 22.285 | 5.600 | **the locks move it** | 18.847 | 12.427 | 3.179 | 2.997 | under | 8 | 0 | 0 | 0 | mostly-too-generous |
| Mp | -0.375 | 20.304 | 19.532 | 1.856 | not shown | 9.394 | 14.357 | 1.736 | 3.958 | under | 8 | 0 | 0 | 0 | mostly-too-generous |
| Oh | -9.125 | 15.932 | 17.891 | 8.150 | **the locks move it** | 21.301 | 11.266 | 3.864 | 8.096 | over | 8 | 0 | 0 | 0 | mostly-too-generous |
| Rf | -9.125 | 13.239 | 13.706 | 1.112 | not shown | 2.212 | 9.361 | 1.267 | 1.115 | under | 0 | 0 | 0 | 8 | mostly-not-too-generous |
| Mr | 2.500 | 13.126 | 22.027 | 15.114 | **the locks move it** | 24.656 | 9.281 | 5.303 | 13.232 | over | 8 | 0 | 0 | 0 | mostly-too-generous |

## Level 75

| Comparison | Set | a | b | c | d | e | f | g | h | Mean | SD | Min | Max | One sample |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Zb | A | **158** | **161** | **155** | **149** | **151** | **157** | **145** | **152** | 153.500 | 5.237 | 145 | 161 | 11.905 |
| Zb | B | **145** | **136** | **147** | **136** | **144** | **175** | **140** | **132** | 144.375 | 13.405 | 132 | 175 | 11.574 |
| Zf | A | 100 | 105 | 112 | 89 | 102 | 101 | 97 | 101 | 100.875 | 6.534 | 89 | 112 | 9.787 |
| Zf | B | 95 | 87 | 103 | 86 | 106 | 108 | 104 | 82 | 96.375 | 10.239 | 82 | 108 | 9.578 |
| Zs | A | *54* | *63* | *53* | *65* | *74* | *73* | *50* | *47* | 59.875 | 10.371 | 47 | 74 | 7.621 |
| Zs | B | *49* | *61* | *55* | *56* | *62* | *68* | *59* | *48* | 57.250 | 6.714 | 48 | 68 | 7.457 |
| Zt | A | 94 | 102 | 99 | 89 | 95 | 85 | 91 | 91 | 93.250 | 5.471 | 85 | 102 | 9.429 |
| Zt | B | 92 | 84 | 96 | 83 | 96 | 104 | 93 | *75* | 90.375 | 9.180 | 75 | 104 | 9.289 |
| Ta | A | **182** | **148** | **166** | **186** | **141** | **184** | **164** | **206** | 172.125 | 21.490 | 141 | 206 | 12.542 |
| Ta | B | **167** | **150** | **163** | **177** | **145** | **186** | **167** | **187** | 167.750 | 15.332 | 145 | 187 | 12.397 |
| Tn | A | **175** | **142** | **167** | **190** | **144** | **175** | **167** | **193** | 169.125 | 18.712 | 142 | 193 | 12.443 |
| Tn | B | **163** | **146** | **174** | **169** | **142** | **194** | **163** | **183** | 166.750 | 17.466 | 142 | 194 | 12.363 |
| S2 | A | **182** | **148** | **180** | **188** | **142** | **182** | **157** | **213** | 174.000 | 23.513 | 142 | 213 | 12.604 |
| S2 | B | **161** | **146** | **160** | **181** | **147** | **200** | **165** | **192** | 169.000 | 20.029 | 146 | 200 | 12.439 |
| S20 | A | **185** | **139** | **172** | **193** | **158** | **178** | **177** | **221** | 177.875 | 24.145 | 139 | 221 | 12.730 |
| S20 | B | **167** | **146** | **162** | **187** | **147** | **197** | **160** | **200** | 170.750 | 21.352 | 146 | 200 | 12.497 |
| Ck | A | **120** | 91 | **129** | **130** | 96 | **127** | **125** | **146** | 120.500 | 18.307 | 91 | 146 | 10.641 |
| Ck | B | 107 | 97 | 99 | **121** | *78* | **130** | 117 | **128** | 109.625 | 17.792 | 78 | 130 | 10.179 |
| In | A | **202** | **232** | **230** | **289** | **217** | **211** | **208** | **296** | 235.625 | 36.617 | 202 | 296 | 14.418 |
| In | B | **198** | **206** | **209** | **258** | **213** | **200** | **214** | **291** | 223.625 | 33.093 | 198 | 291 | 14.093 |
| Me | A | **278** | **292** | **288** | **301** | **252** | **300** | **279** | **326** | 289.500 | 21.488 | 252 | 326 | 15.735 |
| Me | B | **277** | **262** | **265** | **285** | **271** | **286** | **268** | **307** | 277.625 | 14.774 | 262 | 307 | 15.462 |
| Mp | A | **211** | **228** | **250** | **215** | **222** | **212** | **237** | **203** | 222.250 | 15.471 | 203 | 250 | 14.055 |
| Mp | B | **197** | **222** | **228** | **191** | **229** | **205** | **222** | **210** | 213.000 | 14.422 | 191 | 229 | 13.795 |
| Oh | A | **168** | **165** | **166** | **212** | **166** | **163** | **160** | **182** | 172.750 | 17.144 | 160 | 212 | 12.563 |
| Oh | B | **145** | **140** | **164** | **169** | **141** | **154** | **151** | **150** | 151.750 | 10.389 | 140 | 169 | 11.842 |
| Rf | A | 102 | 104 | 104 | 106 | 105 | 98 | 104 | 105 | 103.500 | 2.507 | 98 | 106 | 9.907 |
| Rf | B | 105 | 96 | 96 | 88 | 95 | 106 | 100 | 94 | 97.500 | 5.952 | 88 | 106 | 9.631 |
| Mr | A | **306** | **273** | **289** | **291** | **272** | **315** | **295** | **324** | 295.625 | 18.608 | 272 | 324 | 15.872 |
| Mr | B | **282** | **251** | **282** | **271** | **256** | **315** | **254** | **286** | 274.625 | 21.421 | 251 | 315 | 15.392 |

| Comparison | Mean A − B | SD of A − B | Two samples | F | Plan's word | Lock spread | Seed spread left | Lock over seed at most | F, draws c to h | Against 5.050 | Both | A only | B only | Neither | Headline |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Zb | 9.125 | 12.867 | 16.604 | 1.502 | not shown | 4.559 | 9.098 | 1.531 | 2.069 | under | 8 | 0 | 0 | 0 | mostly-too-generous |
| Zf | 4.500 | 10.365 | 13.694 | 1.747 | not shown | 4.478 | 7.329 | 1.676 | 2.369 | under | 0 | 0 | 0 | 8 | mostly-not-too-generous |
| Zs | 2.625 | 6.653 | 10.663 | 5.896 | **the locks move it** | 7.361 | 4.705 | 3.265 | 5.180 | over | 0 | 0 | 0 | 8 | mostly-not-too-generous |
| Zt | 2.875 | 11.519 | 13.236 | 0.721 | not shown | 0.000 | 8.145 | 0.930 | 0.984 | under | 0 | 0 | 0 | 8 | mostly-not-too-generous |
| Ta | 4.375 | 8.911 | 17.635 | 16.552 | **the locks move it** | 17.571 | 6.301 | 5.553 | 17.993 | over | 8 | 0 | 0 | 0 | mostly-too-generous |
| Tn | 2.375 | 12.455 | 17.541 | 7.447 | **the locks move it** | 15.813 | 8.807 | 3.688 | 5.723 | over | 8 | 0 | 0 | 0 | mostly-too-generous |
| S2 | 5.000 | 14.871 | 17.708 | 7.628 | **the locks move it** | 19.142 | 10.515 | 3.734 | 7.178 | over | 8 | 0 | 0 | 0 | mostly-too-generous |
| S20 | 7.125 | 13.705 | 17.839 | 10.062 | **the locks move it** | 20.629 | 9.691 | 4.307 | 8.605 | over | 8 | 0 | 0 | 0 | mostly-too-generous |
| Ck | 10.875 | 11.716 | 14.727 | 8.495 | **the locks move it** | 16.038 | 8.285 | 3.948 | 9.503 | over | 3 | 3 | 0 | 2 | split |
| In | 12.000 | 12.762 | 20.162 | 28.915 | **the locks move it** | 33.713 | 9.024 | 7.366 | 31.947 | over | 8 | 0 | 0 | 0 | mostly-too-generous |
| Me | 11.875 | 15.104 | 22.062 | 4.961 | **the locks move it** | 15.031 | 10.680 | 2.982 | 6.569 | over | 8 | 0 | 0 | 0 | mostly-too-generous |
| Mp | 9.250 | 11.829 | 19.695 | 5.394 | **the locks move it** | 12.398 | 8.364 | 3.117 | 4.543 | under | 8 | 0 | 0 | 0 | mostly-too-generous |
| Oh | 21.000 | 13.575 | 17.268 | 3.361 | not shown | 10.430 | 9.599 | 2.422 | 2.898 | under | 8 | 0 | 0 | 0 | mostly-too-generous |
| Rf | 6.000 | 8.229 | 13.817 | 0.232 | not shown | 0.000 | 5.819 | 0.000 | 0.181 | under | 0 | 0 | 0 | 8 | mostly-not-too-generous |
| Mr | 21.000 | 13.949 | 22.112 | 7.276 | **the locks move it** | 17.472 | 9.863 | 3.644 | 5.425 | over | 8 | 0 | 0 | 0 | mostly-too-generous |

## What the locks do to each comparison

### The plan's reading

| Level | Over the line | Which | Mean over the 40,320 orders | Orders with at least as many | Their share | Word |
| --- | --- | --- | --- | --- | --- | --- |
| 50 | 10 of 15 | Zs, Zt, Ta, Tn, S2, S20, In, Me, Oh, Mr | 0.8954 | 17 | 0.000422 | more-than-chance |
| 75 | 10 of 15 | Zs, Ta, Tn, S2, S20, Ck, In, Me, Mp, Mr | 0.7438 | 8 | 0.000198 | more-than-chance |
| 50+75 | 20 of 30 | both lists | 1.6391 | 1 | 0.000025 | more-than-chance |

The comparisons of a cell share its studies, so 10 of 15 is not ten separate findings. The plan counts `Ta`, `Tn`, `S2` and `S20` over the line together as one sign, and groups `Me`, `Mp` and `Mr` in the same way. The orders are its answer to that dependence: with the same studies and the same counts, 10 or more crossings come in 17 of the 40,320 orders at 50 and in 8 at 75. For the two levels together only the true order gives as many as 20. The two levels share their lock draws and are not two independent looks.

| Comparison | At 50 | Six unseen draws, 50 | At 75 | Six unseen draws, 75 |
| --- | --- | --- | --- | --- |
| Zb | not shown, at most 2.345 | under | not shown, at most 1.531 | under |
| Zf | not shown, at most 2.404 | under | not shown, at most 1.676 | under |
| Zs | **the locks move it** | over | **the locks move it** | over |
| Zt | **the locks move it** | under | not shown, at most 0.930 | under |
| Ta | **the locks move it** | under | **the locks move it** | over |
| Tn | **the locks move it** | over | **the locks move it** | over |
| S2 | **the locks move it** | over | **the locks move it** | over |
| S20 | **the locks move it** | over | **the locks move it** | over |
| Ck | not shown, at most 2.291 | under | **the locks move it** | over |
| In | **the locks move it** | over | **the locks move it** | over |
| Me | **the locks move it** | under | **the locks move it** | over |
| Mp | not shown, at most 1.736 | under | **the locks move it** | under |
| Oh | **the locks move it** | over | not shown, at most 2.422 | under |
| Rf | not shown, at most 1.267 | under | not shown, at most 0.000 | under |
| Mr | **the locks move it** | over | **the locks move it** | over |

Eight comparisons are over the line at both levels: `Zs`, `Ta`, `Tn`, `S2`, `S20`, `In`, `Me`, `Mr`. `Zt` and `Oh` are over it at 50 only, `Ck` and `Mp` at 75 only. That is not evidence that those four differ between the levels. `Ck` at 50 (F = 3.036) and `Oh` at 75 (3.361) are just under the line, and `Zt` at 50 (4.203) is just over it. `Zb`, `Zf` and `Rf` are over it at neither.

Among the comparisons over the line the lock spread runs from 5.973 (`Zt`) to 35.849 (`In`) studies of 2,000 at 50, and from 7.361 (`Zs`) to 33.713 (`In`) at 75. The seed spread left runs from 4.720 to 12.427 and from 4.705 to 10.680. Where the table says "not shown", the number beside it is how many times the seed spread left the lock spread could still be.

"Six unseen draws" is F on `c` to `h` alone, against 5.050. The plan prints it because draws `a` and `b` had been seen, and it decides nothing. Of the ten over the line at 50, seven are over on the unseen draws too: `Zt`, `Ta` and `Me` are not. At 75 nine of ten are: `Mp` is not.

| Level | Too generous on both sets in 8 of 8 | On both sets in 0 of 8 and on neither in 8 of 8 | Neither of these |
| --- | --- | --- | --- |
| 50 | 9: Zb, Ta, Tn, S2, S20, Me, Mp, Oh, Mr | 4: Zf, Zs, Zt, Rf | 2: Ck, In |
| 75 | 10: Zb, Ta, Tn, S2, S20, In, Me, Mp, Oh, Mr | 4: Zf, Zs, Zt, Rf | 1: Ck |

### Read after the results

These two points are not in the plan.

- **One lock draw makes most of the spread of `Zs` at 50.** Draw `f` has 91 and 92 of 2,000, which holds. The other seven run from 41 to 65, too strict. It came back on both seed sets, so the plan's rule counts it as the locks.
- **A single lock draw is not the level's count.** At 50, `In` runs from 110 to 208 of 2,000 over the eight draws on set A and from 120 to 216 on set B. A bench that reports one draw reports one place in that range.

### Guesses

Nothing here was tested.

- The plan argued that the locks could move a count only where the cues' scores and the chance sets are off centre from each other, which would be `In`, `Me`, `Mp` and `Oh` and not the turns and slides. `In` does have the largest lock spread at both levels. But `Ta`, `Tn`, `S2` and `S20` are over the line at both levels, so that argument is not enough.
- One possible reason is that a lock draw moves the average score of a listener's strangers, and with only 29 listeners in every study that average does not wash out. Another is that it changes how much the encounter means scatter, which a control made from moved cues need not follow. This run cannot choose between them.

## Ck at three quarters

T-5690 had 120 of 2,000 on draw `a` and 97 on draw `b`, and did not settle on which side `Ck` falls at 75.

**The plan's reading.** The locks move it (F = 8.495), and the headline is split. Draws `d`, `f` and `h` are too generous on both seed sets. Draws `a`, `c` and `g` are too generous on A and hold on B. Draws `b` and `e` are too generous on neither, and `e` on B is too strict (78). So the side of the line depends on which hunts are locked, and for three draws on the seeds as well. No one word fits `Ck` at 75 over these eight draws.

At 50 the headline is mostly too generous. All eight draws are too generous on A, and five of them on B. F is 3.036, under the line: not shown, with a lock spread of at most 2.291 times the seed spread left.

| Lock draw | 50 on A | 50 on B | 50, too generous on | 75 on A | 75 on B | 75, too generous on |
| --- | --- | --- | --- | --- | --- | --- |
| a | 134 too-generous | 137 too-generous | both | 120 too-generous | 107 holds | A only |
| b | 122 too-generous | 114 holds | A only | 91 holds | 97 holds | neither |
| c | 131 too-generous | 149 too-generous | both | 129 too-generous | 99 holds | A only |
| d | 124 too-generous | 108 holds | A only | 130 too-generous | 121 too-generous | both |
| e | 163 too-generous | 151 too-generous | both | 96 holds | 78 too-strict | neither |
| f | 126 too-generous | 113 holds | A only | 127 too-generous | 130 too-generous | both |
| g | 120 too-generous | 147 too-generous | both | 125 too-generous | 117 holds | A only |
| h | 133 too-generous | 142 too-generous | both | 146 too-generous | 128 too-generous | both |

## Rf

`Rf` compares the stranger with other strangers from the same list, placed by the same locks as the cues. The plan used it as a control: its true rate is 10 of 201 or a little less in every lock draw, so a crossing would have been chance. It does not cross: F is 1.112 at 50 and 0.232 at 75. All 32 of its counts hold, from 82 to 119 of 2,000 at 50 and from 88 to 106 at 75.

At 75 the printed limit on its lock spread is 0.000. That is what the plan's formula gives when F is far below 1. It is a low draw of F and not a measured absence. The reason to expect no effect is the construction.

This says nothing about a reference placed another way than the cues. That is the question of [#5734](https://github.com/DenisSergeevitch/whales2human/pull/5734), and no cell here has such a reference.

## What T-5690's two draws were

[T-5690 marked](../tag-world-between/README.md#are-two-draws-enough) eight pairs of cells at 29 encounters as 1.96 spreads or more apart. Four of them are at the two levels read here: `In` at 50, and `S2`, `S20` and `Mr` at 75. `Ck` was not marked, but its two draws had different words at both levels.

**Read after the results; not in the plan.** The gap between `a` on A and `b` on B can now be split, because `a` on B and `b` on A were run. One part is half the difference between the sums of the two draws. It goes with the locks. The other is the mean of their two differences A − B. It goes with the seed sets. The two add up to the gap. Each part carries the noise of the four counts it is made from.

| Level | Comparison | a on A and b on B | Gap | Part with the lock draw | Part with the seed set | Rank of a | Rank of b | A + B over the eight draws |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | In | 133 and 189 | -56 | -53.5 | -2.5 | 2 of 8 | 5 of 8 | 230 to 422 |
| 75 | S2 | 182 and 146 | +36 | +24.5 | +11.5 | 5 of 8 | 2 of 8 | 289 to 405 |
| 75 | S20 | 185 and 146 | +39 | +33.5 | +5.5 | 5 of 8 | 1 of 8 | 285 to 421 |
| 75 | Mr | 306 and 251 | +55 | +32.0 | +23.0 | 6 of 8 | 1 of 8 | 524 to 630 |
| 50 | Ck | 134 and 114 | +20 | +17.5 | +2.5 | 5 of 8 | 2 of 8 | 232 to 314 |
| 75 | Ck | 120 and 97 | +23 | +19.5 | +3.5 | 3 of 8 | 2 of 8 | 174 to 274 |

Rank 1 is the lowest of the eight sums A + B. In all six rows the larger part goes with the lock draw. For `In` at 50 it is 53.5 of 56 studies. For `Mr` at 75 it is 32 of 55, and the seed sets carry the other 23. Draw `b` is the lowest of the eight for `S20` and `Mr` at 75, and the second lowest for `S2`. For `In` at 50, `a` is the second lowest and `b` the fifth.

## Predictions one by one

| Predictions | Right | Wrong | Cannot be told | All |
| --- | --- | --- | --- | --- |
| crossings of the line | 13 | 17 | 0 | 30 |
| how many cross | 0 | 1 | 0 | 1 |
| Ck | 0 | 4 | 0 | 4 |
| Rf, Zf, Zt, Zs and the other ten | 14 | 0 | 0 | 14 |
| seed sets at 75 | 4 | 0 | 0 | 4 |
| median positions | 14 | 2 | 0 | 16 |
| sizes | 1 | 1 | 1 | 3 |
| all | 46 | 25 | 1 | 72 |

Each line below is one prediction in the plan's own words. The plan's table of crossings gives 30 of them.

- **The crossings.** 13 of 30 are right. 17 are wrong, and all 17 are a "no" that crossed. The three "yes" are right.
- **How many cross.** The plan said 2 to 8 of 30. It is 20.
- **Ck.** Four lines, four wrong.
- **Rf, Zf, Zt, Zs and the other ten.** All 14 are right.
- **The seed sets at 75.** All four signs are right, but the reason given was mostly wrong. The plan read the published gaps of 29 to 39 studies as set A running high. Over the eight draws set A runs higher by 2.375 to 7.125 studies.
- **Positions.** 14 of 16 are right. `L50f` (0.551904) and `L50h` (0.556701) are more than 0.05 above 0.50. A note in the plan, and the first session's report, named only `L50h`. That was an error of reading, and a later note in the plan corrects it.
- **The sizes.** The plan expected a lock spread of about 5 to 8 studies for most comparisons. It is in that range in 3 of the 28 readings other than `In`. "A seed spread of 9 to 15" cannot be told, because the plan does not say which spread it means.

| Prediction | The plan's words | Result | Verdict |
| --- | --- | --- | --- |
| Zb crosses the line at 50 | no | F = 3.167, not shown | right |
| Zf crosses the line at 50 | no | F = 3.317, not shown | right |
| Zs crosses the line at 50 | no | F = 8.129, the locks move it | wrong |
| Zt crosses the line at 50 | no | F = 4.203, the locks move it | wrong |
| Ta crosses the line at 50 | no | F = 4.317, the locks move it | wrong |
| Tn crosses the line at 50 | no | F = 4.179, the locks move it | wrong |
| S2 crosses the line at 50 | no | F = 6.175, the locks move it | wrong |
| S20 crosses the line at 50 | no | F = 8.054, the locks move it | wrong |
| Ck crosses the line at 50 | no | F = 3.036, not shown | right |
| In crosses the line at 50 | **yes** | F = 53.957, the locks move it | right |
| Me crosses the line at 50 | no | F = 5.600, the locks move it | wrong |
| Mp crosses the line at 50 | no | F = 1.856, not shown | right |
| Oh crosses the line at 50 | no | F = 8.150, the locks move it | wrong |
| Rf crosses the line at 50 | no | F = 1.112, not shown | right |
| Mr crosses the line at 50 | no | F = 15.114, the locks move it | wrong |
| Zb crosses the line at 75 | no | F = 1.502, not shown | right |
| Zf crosses the line at 75 | no | F = 1.747, not shown | right |
| Zs crosses the line at 75 | no | F = 5.896, the locks move it | wrong |
| Zt crosses the line at 75 | no | F = 0.721, not shown | right |
| Ta crosses the line at 75 | no | F = 16.552, the locks move it | wrong |
| Tn crosses the line at 75 | no | F = 7.447, the locks move it | wrong |
| S2 crosses the line at 75 | no | F = 7.628, the locks move it | wrong |
| S20 crosses the line at 75 | no | F = 10.062, the locks move it | wrong |
| Ck crosses the line at 75 | no | F = 8.495, the locks move it | wrong |
| In crosses the line at 75 | **yes** | F = 28.915, the locks move it | right |
| Me crosses the line at 75 | no | F = 4.961, the locks move it | wrong |
| Mp crosses the line at 75 | no | F = 5.394, the locks move it | wrong |
| Oh crosses the line at 75 | no | F = 3.361, not shown | right |
| Rf crosses the line at 75 | no | F = 0.232, not shown | right |
| Mr crosses the line at 75 | **yes** | F = 7.276, the locks move it | right |
| how many cross | between 2 and 8 of the 30 readings in all | 20 of 30 | wrong |
| Ck at 75, on both seed sets | Too generous on both seed sets in **0 of 8** draws | 3 of 8 | wrong |
| Ck at 75, on neither | on neither in at least five | 2 of 8 | wrong |
| Ck at 50, on both seed sets | Too generous on both in 3 of 8. | 5 of 8 | wrong |
| Ck at 50, the word | "Split". | mostly-too-generous | wrong |
| Rf, no draw on both sets | No draw is too generous on both seed sets, at 50 or at 75. | 0 of 8 at 50, 0 of 8 at 75 | right |
| Zf, no draw on both sets | No draw is too generous on both seed sets, at 50 or at 75. | 0 of 8 at 50, 0 of 8 at 75 | right |
| Zt, no draw on both sets | No draw is too generous on both seed sets, at 50 or at 75. | 0 of 8 at 50, 0 of 8 at 75 | right |
| Zs, no draw on both sets | Zs neither. | 0 of 8 at 50, 0 of 8 at 75 | right |
| Zb, too generous on both sets | in at least 7 of 8 draws at both levels | 8 of 8 at 50, 8 of 8 at 75 | right |
| Ta, too generous on both sets | in at least 7 of 8 draws at both levels | 8 of 8 at 50, 8 of 8 at 75 | right |
| Tn, too generous on both sets | in at least 7 of 8 draws at both levels | 8 of 8 at 50, 8 of 8 at 75 | right |
| S2, too generous on both sets | in at least 7 of 8 draws at both levels | 8 of 8 at 50, 8 of 8 at 75 | right |
| S20, too generous on both sets | in at least 7 of 8 draws at both levels | 8 of 8 at 50, 8 of 8 at 75 | right |
| In, too generous on both sets | except In at 50, in at least 6 | 7 of 8 at 50, 8 of 8 at 75 | right |
| Me, too generous on both sets | in at least 7 of 8 draws at both levels | 8 of 8 at 50, 8 of 8 at 75 | right |
| Mp, too generous on both sets | in at least 7 of 8 draws at both levels | 8 of 8 at 50, 8 of 8 at 75 | right |
| Oh, too generous on both sets | in at least 7 of 8 draws at both levels | 8 of 8 at 50, 8 of 8 at 75 | right |
| Mr, too generous on both sets | in at least 7 of 8 draws at both levels | 8 of 8 at 50, 8 of 8 at 75 | right |
| Ta, set A runs higher at 75 | At 75 the mean of the eight differences is above 0 for Ta, Tn, S2 and S20 | mean difference +4.375 | right |
| Tn, set A runs higher at 75 | At 75 the mean of the eight differences is above 0 for Ta, Tn, S2 and S20 | mean difference +2.375 | right |
| S2, set A runs higher at 75 | At 75 the mean of the eight differences is above 0 for Ta, Tn, S2 and S20 | mean difference +5.000 | right |
| S20, set A runs higher at 75 | At 75 the mean of the eight differences is above 0 for Ta, Tn, S2 and S20 | mean difference +7.125 | right |
| L50a median position | within 0.05 of the level | 0.538367, +0.038367 from 0.50 | right |
| L50b median position | within 0.05 of the level | 0.546567, +0.046567 from 0.50 | right |
| L50c median position | within 0.05 of the level | 0.526852, +0.026852 from 0.50 | right |
| L50d median position | within 0.05 of the level | 0.546616, +0.046616 from 0.50 | right |
| L50e median position | within 0.05 of the level | 0.549136, +0.049136 from 0.50 | right |
| L50f median position | within 0.05 of the level | 0.551904, +0.051904 from 0.50 | wrong |
| L50g median position | within 0.05 of the level | 0.544471, +0.044471 from 0.50 | right |
| L50h median position | within 0.05 of the level | 0.556701, +0.056701 from 0.50 | wrong |
| L75a median position | within 0.05 of the level | 0.787792, +0.037792 from 0.75 | right |
| L75b median position | within 0.05 of the level | 0.776360, +0.026360 from 0.75 | right |
| L75c median position | within 0.05 of the level | 0.769809, +0.019809 from 0.75 | right |
| L75d median position | within 0.05 of the level | 0.777355, +0.027355 from 0.75 | right |
| L75e median position | within 0.05 of the level | 0.788688, +0.038688 from 0.75 | right |
| L75f median position | within 0.05 of the level | 0.780844, +0.030844 from 0.75 | right |
| L75g median position | within 0.05 of the level | 0.793069, +0.043069 from 0.75 | right |
| L75h median position | within 0.05 of the level | 0.781427, +0.031427 from 0.75 | right |
| size of the lock spread | a lock spread of about 5 to 8 studies for most comparisons | 3 of the 28 readings other than In are between 5 and 8 | wrong |
| size of the seed spread | against a seed spread of 9 to 15 | the plan does not say which spread; the seed spread left is between 9 and 15 in 16 of 30 readings | cannot be told |
| In has more | and more for In | lock spread 35.849 at 50 and 33.713 at 75, the largest at each level | right |

| World | Median | Minimum | Maximum |
| --- | --- | --- | --- |
| L50a | 0.538367 | 0.237477 | 0.670797 |
| L50b | 0.546567 | 0.397718 | 0.673551 |
| L50c | 0.526852 | 0.301185 | 0.688648 |
| L50d | 0.546616 | 0.416284 | 0.682577 |
| L50e | 0.549136 | 0.274736 | 0.682253 |
| L50f | 0.551904 | 0.423018 | 0.671924 |
| L50g | 0.544471 | 0.370779 | 0.687236 |
| L50h | 0.556701 | 0.225354 | 0.679788 |
| L75a | 0.787792 | 0.505001 | 0.881916 |
| L75b | 0.776360 | 0.694736 | 0.875378 |
| L75c | 0.769809 | 0.539428 | 0.866679 |
| L75d | 0.777355 | 0.706250 | 0.848767 |
| L75e | 0.788688 | 0.575124 | 0.829011 |
| L75f | 0.780844 | 0.599443 | 0.858240 |
| L75g | 0.793069 | 0.664225 | 0.870074 |
| L75h | 0.781427 | 0.409445 | 0.847576 |

## What this shows and does not show

It shows that at levels 50 and 75, with 29 encounters, which hunts are locked moves the false-alarm count of most of these comparisons, on two sets of seeds. So part of what T-5690 saw between its two draws was the locks. It also shows that the too-generous line is seldom crossed by that: 13 of 15 comparisons at 50 and 14 of 15 at 75 are on one side of it in all eight draws on both sets.

It does not show why. It does not show what happens at 25, at another level, at 7 encounters or on another extract. Real companions may share parts of every hunt instead of whole hunts. A comparison that holds here is not shown to be safe on real pairs. One below the line is not shown to be free of the locks.

This is a check of methods, and exploratory: four of the 32 cells had been seen, and the question came from them. It cannot move the progress bar. No row of the discovery table changes. The work sits on [#5690](https://github.com/DenisSergeevitch/whales2human/pull/5690), which is open.

## Counted once more

- **Check W:** 9,184 of 9,184 lists and 232 of 232 blocks of means.
- **Check A:** 60 of 60 counts of the four published cells.
- **The recount.** The supervisor wrote [`recount.py`](recount.py) from the plan, without reading the program beyond the names of its worlds and cells. It builds the cue lists of all 16 worlds with its own placement and its own locks: 2,296 of 2,296 lists are the same in each world. It counts `Rf` in all 32 cells with its own draw of strangers, its own reference sets and its own nearer-side count. `recount.txt` ends "recount: 32 of 32 cells the same".
- **Not recounted:** the other fourteen comparisons. They go through the bench's functions, and check A ties those to published counts in four of the 32 cells.
- **The reading:** `table.py` works out every line of `locks.txt` again from the counts, the `ORDERS` lines included, and stops at the first that does not follow. None did.

| World | Lists the same | Lists that differ | Hunts locked | Rf on A, run and recount | Rf on B, run and recount |
| --- | --- | --- | --- | --- | --- |
| L50a | 2296 | 0 | 9245 of 18508 | 94 and the same | 102 and the same |
| L50b | 2296 | 0 | 9261 of 18508 | 96 and the same | 103 and the same |
| L50c | 2296 | 0 | 9413 of 18508 | 104 and the same | 119 and the same |
| L50d | 2296 | 0 | 9187 of 18508 | 86 and the same | 106 and the same |
| L50e | 2296 | 0 | 9234 of 18508 | 101 and the same | 94 and the same |
| L50f | 2296 | 0 | 9181 of 18508 | 86 and the same | 87 and the same |
| L50g | 2296 | 0 | 9226 of 18508 | 82 and the same | 115 and the same |
| L50h | 2296 | 0 | 9393 of 18508 | 105 and the same | 101 and the same |
| L75a | 2296 | 0 | 13876 of 18508 | 102 and the same | 105 and the same |
| L75b | 2296 | 0 | 13980 of 18508 | 104 and the same | 96 and the same |
| L75c | 2296 | 0 | 13893 of 18508 | 104 and the same | 96 and the same |
| L75d | 2296 | 0 | 13832 of 18508 | 106 and the same | 88 and the same |
| L75e | 2296 | 0 | 13978 of 18508 | 105 and the same | 95 and the same |
| L75f | 2296 | 0 | 13851 of 18508 | 98 and the same | 106 and the same |
| L75g | 2296 | 0 | 14018 of 18508 | 104 and the same | 100 and the same |
| L75h | 2296 | 0 | 13975 of 18508 | 105 and the same | 94 and the same |

## How to repeat it

No manual step. The programs need `numpy` and `scipy`. `table.py` and its tests need neither. The full run took about 21 minutes on 12 processes of a busy machine. `locks.txt` and `checks.txt` hold no time and no job count. The full run was made once; only the first 10 studies of each cell were compared between two job counts.

```sh
python3 -I experiments/tag-lock-draws/test_locks.py
python3 -I experiments/tag-lock-draws/locks.py worlds
python3 -I experiments/tag-lock-draws/locks.py --jobs 12
python3 -I -B experiments/tag-lock-draws/recount.py experiments/tag-lock-draws/locks.txt | diff experiments/tag-lock-draws/recount.txt -
python3 -I experiments/tag-lock-draws/test_table.py
python3 -I experiments/tag-lock-draws/table.py --check
```

`recount.py` prints and writes nothing, and the `diff` line prints nothing when it agrees. `table.py` without `--check` writes `tables.md`.

## Credits

Sound: Alec Burslem, Patrick Miller and Saana Isojunno, and the Norwegian field and acoustic teams, [S2648R](../../SOURCES.md), CC BY 4.0, as [the bench](../../tools/tag-onset-bench.md) credits them. The program reads the committed extract and checks its SHA-256 before using it.

The parents are [T-5605](../../tools/tag-onset-bench.md), the bench; [T-5632](../tag-bench-runs/README.md), the runs and the nearer-side count; and [T-5690](../tag-world-between/README.md), the worlds, two of the eight lock draws and both seed sets.

## Next steps

- The same eight lock draws with a reference placed another way than the cues. That is #5734's question.
- Levels other than 50 and 75.
- A way of sharing hunts other than locking whole hunts.
- A second program for the fourteen comparisons other than `Rf`.
