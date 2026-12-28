# Two more clicks reject 95 of 99 substitutes and cost 37 catalogue hits

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-centre-pathabsent-plan.md) · [Code](id-centre-pathabsent.py) · [Counts and transitions](id-centre-pathabsent.csv)

On **446 identical queries**, deleting the listed partner produced 99 prefix calls, of which four survived confirmation by both final arrivals. With the intact roster, confirmation removed all five disagreements and 37 of 331 agreements. The removal rejection fraction exceeds the intact hit loss overall (95/99 versus 37/331) and outside March 31 (48/49 versus 16/141), meeting the planned comparison. The catalogue already uses full timing, including the withheld suffix.

| Date | Eligible / listed | Intact correct | Intact wrong | Called after removal |
|---|---:|---:|---:|---:|
| 2014-04-29 | 90 / 94 | 69 → 61 | 1 → 0 | 24 → 0 |
| 2015-03-19 | 24 / 27 | 19 → 13 | 0 → 0 | 8 → 0 |
| 2015-03-31 | 254 / 254 | 190 → 169 | 4 → 0 | 50 → 3 |
| 2015-04-01 | 68 / 70 | 46 → 45 | 0 → 0 | 13 → 1 |
| 2016-05-12 | 10 / 10 | 7 → 6 | 0 → 0 | 4 → 0 |
| All | 446 / 455 | 331 → 294 | 5 → 0 | 99 → 4 |
| Except March 31 | 192 / 201 | 141 → 125 | 1 → 0 | 49 → 1 |

Arrows compare prefix alone with confirmation. All calls after removal are errors **against the artificially absent catalogue link**. As in [echo retrieval](id-echoretrieve.md) and [pulse assignment](id-pulseassign.md), high agreement with a complete roster can hide problems when a partner disappears. These data cannot calibrate rejection on naturally absent partners.

## What changes when the partner leaves?

Of 455 links, two had short prefixes on both sides and seven lacked two usable rivals. Intact, 102 queries tied across candidates and eight more tied on winning alignment. This left 336 calls. After removal, 36 queries lacked a score of two, 301 tied across candidates and ten tied on alignment. Of the 99 remaining calls, **47 came from prior abstentions**, 47 replaced correct calls and five repeated earlier errors. After confirmation the four residual substitutions comprise one prior abstention and three prior hits, comparing confirmed decisions across rosters. One missing suffix in each arm counted as abstention. The other suffix losses were 41 intact and 94 after removal.

Restricting further to 354 queries with at least two rivals scoring two or more, intact agreements fell from 252 to 226 and disagreements from five to zero. Removal calls fell from 53 to one. The remaining April 1 substitution followed an intact abstention.

## Replay and limits

Use [the #3335 files](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) at S19A/retagged.csv and coda-pairs-62225543.csv under INPUTS. Run `python3 -IB experiments/id-centre-pathabsent.py INPUTS`. Standard library only, input hashes verified.

Follow [within-bout retrieval](id-bandcopy-pathcandidate-plan.md) on S19A #3074 links unique within tag pair, A and B in lexicographic tag order. The catalogue supplies the B tag, REC and Bout. Use every row in that roster with two or more complete prefix marks. Build from zero through nClicks minus two using only positive finite gaps. No collision mask. Keep the same usable A, reference and rivals in both arms except for removing the reference from competition.

Score maximum increasing one-to-one pairing with skips and lag range ≤2 ms. Require a unique top candidate scoring at least two and one maximizing alignment. Scan possible minimum lags and deduplicate index sequences. A separate recursive search during verification reproduced all optima in 8,344 query-candidate comparisons. Apply [suffix confirmation](id-masterpeak-pathsuffix-plan.md) only to the winner. Freeze the midpoint of the extreme matched prefix lags and require both ordered suffix lags within ±1 ms inclusive. Missing suffixes abstain. No reranking.

Bouts and candidate rows recur. Full-click catalogue selection, known row lengths and supplied bout membership all favor agreement. The next check needs independently selected candidates. The test says nothing about individual animals, recipients or behavior.
