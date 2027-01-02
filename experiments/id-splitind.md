# Independent replay of competing timing choices

The [planned check](id-splitind-plan.md) falls short on support and specificity. Of 795 trains with eligible neighbours, 656 have only one. Among 139 with alternatives on seven nights, reciprocal unique maxima at S ≥ 0.90 retain 48 on six nights. These yield 29 distinct flags. Nineteen have competition at both ends and ten have a single-option neighbour.

| Receiver rule and unit | Similar | Separated | Unresolved | Few |
|---|---:|---:|---:|---:|
| Original, directed |15|13|7|13|
| Original, flags |8|8|6|7|
| Original, flags with competition at both ends |7|5|1|6|
| Skip anchor, directed |13|7|3|25|
| Skip anchor, flags |7|5|2|15|
| Skip anchor, flags with competition at both ends |6|2|1|10|

Only three nights offer both similar and separated alternatives under each definition, below the required four. Reciprocal timing chooses similar paths for 15/15 such focal trains (eight flags) and 13/13 skipping the anchor (seven flags). Minimum IPI gap gets 14/15 and 12/13. Night-weighted pairwise credit is 1 versus 0.958333 under either definition. Omitting one night gives advantages from zero to 0.0625, missing strict superiority. The mixed subset depends on the evaluation labels. Its perfect choices coexist with separated flags outside it.

Run `python3 -IB experiments/id_splitind.py` with NumPy. The [script](id_splitind.py) shares [sampling and labels](split-timing/anchor.py) on the four hash-checked [S09 WhaleSonic exports](who-clicks) from Jörg Rychen et al. It sweeps two closed arcs of 1,901 phases per within-block click pair, checking every integer rank against [#3339's exact replay](split-timing/check.py) before attaching labels. The 473 sorted edge records in the planned format give SHA-256 `a69005ae8968f538bb4c557cd660247606ecce58996e15323b0750de96fc9d62`.

[Counts](id-splitind.csv) collapse flags within each focal subset. A flag can recur across subsets. This validates computation on reused full-minute exports. Shared detection and path filtering may shape the choices. Neither path labels nor reciprocal decisions establish animal identity.
