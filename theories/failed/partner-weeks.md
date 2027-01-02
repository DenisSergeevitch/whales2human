# Even the best exchange of partner weeks falls short

T-3412 · [#5888](https://github.com/DenisSergeevitch/whales2human/pull/5888) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**No one-to-one reassignment of whole weeks can give the observed matches.** Even picking late partners individually with unlimited reuse inside each assigned week gives at most 114 Atlantic and 40 Pacific matches, against 129 and 43 observed. The stronger prediction of a 25-point lead in expectation **fails in four Pacific week omissions**. Both full panels meet it.

[First plan](https://github.com/weals-theater/whales2human/blob/ec05976c27ab703804ccc492e6674846e76a4dd0/experiments/partner-weeks/plan.md) · [Optimal exchanges, checks and all omissions](../../experiments/partner-weeks/result.txt) · [Code](../../experiments/partner-weeks/analysis.py)

## What an exchange can reproduce

[@rskvazh’s #3412](../../discoveries/dual-viewpoint-ipi.md) compared early and late pulse spacing from disjoint paths of foraging clicks. The clearer pair was selected by its lower peak quality, requiring both ≥2, earlier direct versus later reflection winning a tie. The published all-pairs cross-week decoy gave 15.31% Atlantic and 18.75% Pacific. A separate randomization assigned another ISO week to every week in the same ocean, without reusing a week, and drew late readings uniformly with replacement. We choose that mapping with full hindsight. It can exploit differences in the spacing distribution between weeks.

| Fixed clear tracks | Atlantic, 154 in 14 weeks | Pacific, 50 in 19 weeks |
|---|---:|---:|
| Observed matches within 0.15 ms | 129 | 43 |
| Expected, uniform random week mapping | 14.92 | 9.66 |
| Largest expectation, one use of each week | 67.02 | 30.33 |
| Largest expectation, partner weeks reusable | 71.30 | 32.33 |
| Largest expectation, each early track chooses its own partner week | 99.20 | 35.43 |
| Most possible hits, one use of each week and targeted late draws | 114 | 40 |

The last row optimizes a different objective. For each early track it asks whether **any** late reading in the assigned week fits. Even here the observed counts exceed the ceiling. The probability of reaching them in a within-partner-week draw is therefore exactly zero under that restriction. The planned moment bounds are looser and appear in the [output](../../experiments/partner-weeks/result.txt). This explains a limit of that particular simulation. It cannot rule out similar spacings within the same week or file, mixing of tracks, or repeated animals.

## Where the planned margin breaks

One maximizing assignment sends Pacific 2009-W48, six clear tracks, to 2011-W39, just one. That one late reading matches all six early readings. Such exchanges are allowed in the original draw with replacement. They raise the best achievable expectation to 60.65% in the Pacific. The actual 86.00% beats it by 25.35 points. In the Atlantic the corresponding lead is 40.25 points. Equal weighting of weeks gives 30.31 and 34.23 points respectively.

| Dropped Pacific ISO week | Remaining hits | Best expected hits | Lead, points |
|---|---:|---:|---:|
| 2007-W44 | 41/48 | 29.83 | 23.28 |
| 2008-W22 | 42/49 | 30.33 | 23.82 |
| 2008-W34 | 36/42 | 26.95 | 21.54 |
| 2011-W36 | 40/47 | 28.66 | 24.13 |

These are the only week omissions below 25. All Atlantic week omissions keep at least 34.56 points. Omitting the Pacific SOCAL27 deployment gives the same 21.54-point low. Removing the 34.87 ms track gives 25.86 points. The original study did not require an adversarial cross-week lead on omissions. Its reported decision stands under its own criteria.

## Checks and scope

For each ordered pair of different weeks we count matching late readings per early track and divide by the partner week size. A linear assignment proposes the best sum. For each possible reassignment of one row to another's destination we bound the change by a difference of rational potentials. Around any cycle these differences sum to zero. Every competing assignment is a union of cycles. This checks optimality independently of the numerical solver. The same verification uses ratios for products. A small example checks every week permutation and every draw tuple directly.

We used the [published track table](../../experiments/dual-viewpoint-ipi/full-tracks.tsv) with its waves and quality choices. All 561 raw tracks enter screening. The three Pacific development-week seam rows contribute no clear track. The within-file detection seam caveat in #3412 remains. Swapping late measurements preserves early–late order but can mix paths when the chosen orientations differ, as in the original decoy. No new recordings, independent replication or source attribution.

MBARC, Scripps Institution of Oceanography, UC San Diego, via NOAA NCEI. [Onslow Bay](../../SOURCES.md#s-mbarc-onslow-mbarc-onslow-bay), [Point Sur](../../SOURCES.md#s-mbarc-ps-mbarc-point-sur-raw-audio) including J. A. Hildebrand, S. Wiggins and A. Read (Duke), [Southern California](../../SOURCES.md#s-mbarc-socal-mbarc-southern-california). A useful next control is a same-file rival with independent evidence of another source.

Run `python3 -IB experiments/partner-weeks/analysis.py` from the root with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0.
