# W04 overlap and boundary audit · results

Owner: `@zom-2018` · [PR #494](https://github.com/DenisSergeevitch/whales2human/pull/494) · plan commit `4a82bf9`.

This is an **exploratory methodological reanalysis**, not a new biological replication. It uses the seven S01 development encounters and the retagged S19A view of the same encounters. The published W04 outcomes were already inspected before this plan was frozen.

## Question and frozen rule

The question is whether the W04 sharp-fourth-click association with reaching seven clicks survives overlapping annotations and researcher-drawn boundaries. The frozen W04 opening, sharp/mild labels, same-date peer matching and seven-click outcome are unchanged. The primary reading removes every eligible row whose first-to-last click interval strictly overlaps any other valid row in the same `REC`, including rows outside the W04 gates. The sensitivity readings instead chain later rows less than 600 ms apart, counting unique click times and trying both same-local-`Whale` and any-voice chains.

The frozen descriptive verdict is **annotation-robust** only with at least ten matched sharp cases on four dates, `O-E >= 3`, `O >= 2E`, and a positive O−E after removing the largest date contribution. It is **annotation-sensitive** when `O-E <= 1` or `O <= 1.25E`; otherwise it is inconclusive. These are calculation labels, not a claim that a whale heard or answered a call.

## Selection and primary result

The pinned S01 and S19A hashes passed. Before the new outcome calculations, S01 supplied 63 sharp and 368 mild eligible rows; S19A supplied 62 and 364. The cross-tag duplicate-view screen removed 268 and 262 views, respectively. S19A also had 12 nonpositive internal gaps and one missing start/ICI row.

| Reading | S01 | S19A |
| --- | --- | --- |
| As annotated, matched sharp vs expected | 29/62 vs 7.6667 | 29/62 vs 7.6667 |
| As annotated, raw sharp / mild | 30/63; 18/368 | 29/62; 20/364 |
| Eligible rows removed for strict overlap | 276 | 271 |
| Disjoint pool, sharp / mild | 21 / 134 | 21 / 134 |
| **Disjoint, matched sharp vs expected** | **12/21 vs 2.8333** | **12/21 vs 2.8333** |
| Disjoint O−E | 9.1667 | 9.1667 |
| Disjoint raw sharp / mild | 12/21; 13/134 | 12/21; 14/134 |
| Frozen verdict | annotation-robust | annotation-robust |
| Whole-date sign-flip p | 0.125 | 0.125 |

The disjoint matched cases occur on four dates:

| Date | Observed / matched | Expected | O−E | O−E after leaving out this date |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 0/1 | 0 | 0 | 9.1667 |
| 2015-03-02 | 9/17 | 2.8333 | 6.1667 | 3.0000 |
| 2015-03-26 | 1/1 | 0 | 1 | 8.1667 |
| 2015-03-31 | 2/2 | 0 | 2 | 7.1667 |

No disjoint matched cases remain on the other three development dates. Thus the small surviving sample is not a replicated biological effect, and the date-level uncertainty is substantial.

## Rejoining sensitivity

Peer selection stays fixed; only the seven-click outcome is replaced by the joined unique-click count.

| Reading | S01 matched vs expected | S01 changed outcomes (sharp / mild) | S19A matched vs expected | S19A changed outcomes (sharp / mild) |
| --- | --- | --- | --- | --- |
| Same local `Whale` | 29/62 vs 7.6667 | 0/63; 2/368 | 29/62 vs 7.6667 | 0/62; 0/364 |
| Any voice | 38/62 vs 23.3333 | 9/63; 106/368 | 38/62 vs 22.3333 | 9/62; 102/364 |

Any-voice rejoining changes many mild outcomes and raises the expected count, while the observed matched advantage remains positive (S01 O−E 14.6667; S19A O−E 15.6667). `Whale` is a local annotation label, not proof of caller identity; any-voice joining is therefore a sensitivity control, not a same-whale test.

## Verdict and next test

Overlap does **not completely explain** the published W04 association under these two annotation views: the frozen disjoint rule retains a smaller positive advantage. This qualifies, rather than replaces, W04. It does not show a genuine within-coda cue, because the same encounters are reused, only four dates contribute after exclusions, and unmarked clicks or alternative boundaries remain possible.

The next decisive test is a new multichannel recording with continuous post-click coverage and independently assigned callers, annotated blind to W04 and its boundary rule. Apply the frozen opening and matched-peer comparison without retuning on these seven development dates.

## Reproduce

Set `D` to the external input directory. The S19A path can be any copy of the pinned retagged CSV; the commands below use the local `pr78` layout.

```sh
D="$HOME/whales2human-inputs"
python3 -IB experiments/test_w04_overlap.py
python3 -I experiments/w04_overlap.py \
  --s01 "$D/S01/sperm-whale-dialogues.csv" \
  --s19a "$D/pr78/dswp-2014-2016-retagged-maor-2025.csv" --details
python3 -I experiments/w04_overlap_check.py \
  --s01 "$D/S01/sperm-whale-dialogues.csv" \
  --s19a "$D/pr78/dswp-2014-2016-retagged-maor-2025.csv"
```

`w04_overlap_check.py` independently parses the inputs and checks both the disjoint and rejoining counts without importing `w04_overlap.py`. Raw inputs remain outside the checkout; no source rows or credentials are redistributed.
