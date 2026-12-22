# Can two outer gaps retrieve a hidden interior from another call?

T-824 · [#824](https://github.com/DenisSergeevitch/whales2human/pull/824) · @weals-theater with OpenAI Codex · 22 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/blob/be5cbe3c1176bdfd93dd5419c86ffd8928361077/experiments/outer-key-plan.md) · [Replay](../../experiments/README.md#coda-824) · [Code](../../experiments/coda_824.py) · [Second calculation](../../experiments/coda_824_check.py)

Pacific mean absolute log span error fell to 0.1174 from 0.1313 using ratio alone. Dominica reversed that gain against the pool, 0.1072 versus 0.0973. All four predictions failed at least one planned comparison.

## Question and sources

Can the two outside intervals of a six-click coda locate a same-day donor for its three hidden intervals? See also [#694](https://github.com/DenisSergeevitch/whales2human/pull/694). After the copy screen, 2,966 queries on 143 Pacific dates and 221 on 17 Dominica dates clear both floors. The four Galápagos dates provide only a diagnostic. The Pacific H1 gain over ratio was 0.0139 with a paired date interval of 0.0062 to 0.0213.

We reuse [S01](../../SOURCES.md#s01-dominica-dialogues), [S02](../../SOURCES.md#s02-pacific-codas), [S03](../../SOURCES.md#s03-galapagos-codas). Credit to Sharma et al., Project CETI and DSWP (S01), Hersh et al. and Pacific contributors (S02), Gašper Beguš (S03). Only derived summaries are included.

## Design

Given a complete marked row with gaps a,b,c,d,e, hide b,c,d. Select the other row on the same date minimizing the sum of absolute log differences in a and e. The two simpler searches use the absolute log difference in geometric mean or ratio. Use rational equivalents to preserve exact ties, then earliest CSV line.

Use six-click rows with every required gap at least 15 ms. For S01 use 2005–12, for S02 omit 36 unavailable dates and one year disagreement before filtering by count, and for S03 use the final nonzero gap to infer count. In file order remove rows within 2 ms inclusive on all gaps of any earlier retained row that day. The counts before and after this screen were 289 to 289, 3,142 to 3,134 and 74 to 74. Require at least four other candidates per query, leaving 221, 2,966 and 38 queries. Equal queries within each date and equal dates within each archive. Nothing was fitted.

- H1 transfers (b+c+d)/√(ae) at the query scale. Score absolute log error. Compare with the median of ratios and a fixed ratio of three.
- H2 transfers sign(d−b), scoring accuracy with half for either tie. Compare with the sign of summed donor signs, sign(e−a) and chance.
- H3 predicts c greater than both b and d. Average each neighbor indicator with the pool probability and score squared error against the binary target. The pool uses its own probability.
- H4 transfers log(max/min) of b,c,d and scores absolute error. Compare with the pooled median and absolute log outer ratio.

Require 100 queries and ten dates in S01 and S02. The Pacific requirement is at least 5% less error than every comparison, or three accuracy points in H2. Demand positive gains in Dominica and after every Pacific year omission. S03 carries no gate.

## Results

|Archive|Test|Both|Scale|Ratio|Pool|Fixed|Chance|
|---|---|---:|---:|---:|---:|---:|---:|
|S01|H1|0.107158|0.102428|0.132236|0.097332|0.124267|—|
|S01|H2|0.774531|0.767907|0.739622|0.754928|0.796484|0.500000|
|S01|H3|0.120564|0.117029|0.121381|0.118304|—|—|
|S01|H4|0.170748|0.172045|0.206841|0.159974|0.290839|—|
|S02|H1|0.117434|0.138037|0.131318|0.144172|0.222094|—|
|S02|H2|0.775379|0.740584|0.758446|0.749511|0.759692|0.500000|
|S02|H3|0.141501|0.151204|0.136942|0.126294|—|—|
|S02|H4|0.162875|0.184188|0.171762|0.171666|0.386719|—|
|S03|H1|0.168744|0.178815|0.174216|0.201022|0.365133|—|
|S03|H2|0.937500|0.968750|0.937500|0.793750|0.937500|0.500000|
|S03|H3|0.114286|0.114286|0.104241|0.098214|—|—|
|S03|H4|0.215593|0.227291|0.264674|0.341376|0.494443|—|

H1 cleared the Pacific margin by reducing error 10.6% against its closest rival. H4 narrowly cleared 5% at 5.12%. Both lost to pooling in Dominica. H2 gained only 1.57 points over the Pacific outer trend. H3 lost to pooled probabilities in every archive.

Each row below shows the strongest rival on that archive, selected descriptively. Positive absolute gains favor both outer gaps. The 95% percentile intervals resample paired dates 9,999 times with seed 824 plus test number. They do not account for selection or repeated animals. All rivals and all year omissions appear in replay output.

|Archive|Test|Rival|Gain|95% paired interval|Pacific year omission range|
|---|---|---|---:|---:|---:|
|S01|H1|Pool|-0.009826|-0.027470 to 0.008344|—|
|S01|H2|Fixed|-0.021953|-0.100940 to 0.047992|—|
|S01|H3|Scale|-0.003535|-0.017946 to 0.014551|—|
|S01|H4|Pool|-0.010774|-0.037971 to 0.016276|—|
|S02|H1|Ratio|+0.013884|0.006234 to 0.021276|0.011250 to 0.015633|
|S02|H2|Fixed|+0.015687|-0.014932 to 0.046864|0.006638 to 0.018586|
|S02|H3|Pool|-0.015206|-0.024148 to -0.006351|-0.017591 to -0.009217|
|S02|H4|Pool|+0.008791|-0.008128 to 0.025377|0.000213 to 0.015212|
|S03|H1|Ratio|+0.005472|-0.009957 to 0.019875|—|
|S03|H2|Scale|-0.031250|-0.093750 to 0.000000|—|
|S03|H3|Pool|-0.016071|-0.032143 to 0.000000|—|
|S03|H4|Scale|+0.011698|-0.006832 to 0.038473|—|

Without the copy screen, S02 has 2,974 queries and H1 error 0.117344. Making the screen strictly below 2 ms gives the same primary scores. Barring neighbors within 5 ms inclusive on all five gaps after the primary screen gives S02 H1–H4 scores 0.118105, 0.774214, 0.143173 and 0.163178. Dominica H1 still loses to pooling at 0.108601 versus 0.097328. On Pacific line 703, the donor from line 692 costs 1.3073 more log error than pooling. On Dominica line 733, donor 687 costs 0.7581 more H4 error. Header is line one.

## Checks and limits

The second program rereads the CSVs by column position, ranks log distances with exact tie checks and reconstructs losses separately. All 48 rows of counts and means agreed to six decimals. The strict boundary diagnostic was added after initial scoring. No thresholds changed.

Complete annotations inform eligibility and the copy screen. Shared repertoire, repeated animals and annotators can drive apparent retrieval. Some Pacific recordings come from Galápagos. No independent encounter, caller, receiver, hearing or subsequent action is established.

## Next test

Repeat span retrieval with callers identified independently and exclude donors from the same bout.
