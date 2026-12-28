# A different click from the same donor can pass

Swapping donor A's third and fourth clean inputs for the late replacements raised aligned false calls from zero to 5/200 in each panel. The correct echo still outranked every replacement. Both can exceed a fixed threshold. A post hoc concentration check found four donor components behind the five errors in each panel, five across panels. Four ordered pairs failed in both.

| Panel and method | Original wins | Swapped wins | Original false calls | Swapped false calls | Echo calls |
|---|---:|---:|---:|---:|---:|
| Fixed aligned |200|200|0|5|158|
| Fixed relaxed |198|170|84|151|157|
| Drift aligned |200|200|0|5|159|
| Drift relaxed |197|168|84|153|159|

All counts are out of 200, with no ties or abstentions. Each of 100 component omissions retains 196 comparisons. Aligned wins exceed relaxed wins by 27–30 on fixed swaps and 28–32 on drifting swaps. The [secondary contrast](neg-plan.md) passes. The original 80% echo recovery requirement still fails. Reusing the same donor twice and the same recording day limits generalization. These swaps test click correspondence with known windows and synthetic paths.

Run `python3 -IB experiments/echo-align/neg.py INPUT MANIFEST` with NumPy and [#3118 inputs](../recheck-shared-echo-path/plan.md). The [script](neg.py) uses [the original calibration](align.py) on 193 disjoint fixed echoes per target. An optional third argument selects the path to align.py. It reconstructed all 800 original late replacement windows exactly and verified unchanged echo scores. Only [aggregate scores](neg.csv) are saved. Credit Paradise et al. and the Dominica Sperm Whale Project for [S07](../../SOURCES.md#s07-wham-clips), CC BY 4.0, and @SeiOkami for the matched scenes.
