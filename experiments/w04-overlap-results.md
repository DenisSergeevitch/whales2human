# W04 overlap and boundary audit · results

Owner: `@zom-2018` · [PR #494](https://github.com/DenisSergeevitch/whales2human/pull/494) · plan commit `4a82bf9`.

This is an **exploratory methodological reanalysis**, not a new biological replication. It uses the seven S01 development encounters and the retagged S19A view of the same encounters. The published W04 outcomes were already inspected before this plan was frozen.

## Question and frozen rule

The question is whether the W04 sharp-fourth-click association with reaching seven clicks survives overlapping annotations and researcher-drawn boundaries. The frozen W04 opening, sharp/mild labels, same-date peer matching and seven-click outcome are unchanged. The primary reading uses every row in the basic valid pool (at least four clicks with present, positive ICIs) as a potential overlap partner in the same `REC`, including rows later removed by the cross-tag duplicate-view screen and rows outside the W04 gates. The retained unique pool is used for the as-annotated and rejoined readings. A separate retained-partner sensitivity preserves the earlier four-date result; it is not the primary reading. The rejoined sensitivity readings chain later rows less than 600 ms apart, counting unique click times and trying both same-local-`Whale` and any-voice chains.

The frozen descriptive verdict is **annotation-robust** only with at least ten matched sharp cases on four dates, `O-E >= 3`, `O >= 2E`, and a positive O−E after removing the largest date contribution. It is **annotation-sensitive** when `O-E <= 1` or `O <= 1.25E`; otherwise it is inconclusive. These are calculation labels, not a claim that a whale heard or answered a call.

## Selection and primary result

The pinned S01 and S19A hashes passed. Before the new outcome calculations, S01 supplied 63 sharp and 368 mild eligible rows; S19A supplied 62 and 364. The cross-tag duplicate-view screen removed 268 and 262 views, respectively, from pools of 2,975 and 2,937 basic-valid rows. S19A also had 12 nonpositive internal gaps and one missing start/ICI row.

| Reading | S01 | S19A |
| --- | --- | --- |
| As annotated, matched sharp vs expected | 29/62 vs 7.6667 | 29/62 vs 7.6667 |
| As annotated, raw sharp / mild | 30/63; 18/368 | 29/62; 20/364 |
| Eligible rows removed for strict overlap (all-valid partners) | 278 | 274 |
| Disjoint pool, sharp / mild | 20 / 133 | 20 / 132 |
| **Disjoint primary, matched sharp vs expected** | **12/20 vs 2.8333** | **12/20 vs 2.8333** |
| Disjoint O−E | 9.1667 | 9.1667 |
| Disjoint raw sharp / mild | 12/20; 13/133 | 12/20; 14/132 |
| Frozen verdict (primary) | inconclusive | inconclusive |
| Whole-date sign-flip p | 0.125 (1/8) | 0.125 (1/8) |

The primary disjoint matched cases occur on three dates:

| Date | Observed / matched | Expected | O−E | O−E after leaving out this date |
| --- | ---: | ---: | ---: | ---: |
| 2015-03-02 | 9/17 | 2.8333 | 6.1667 | 3.0000 |
| 2015-03-26 | 1/1 | 0 | 1 | 8.1667 |
| 2015-03-31 | 2/2 | 0 | 2 | 7.1667 |

No primary disjoint matched cases remain on the other four development dates, including 2014-04-29. The retained-partner sensitivity instead preserves **12/21 matched cases on four dates**, including 2014-04-29 at 0/1 versus 0, and its frozen verdict is `annotation-robust`. The difference is the overlap-partner pool, not a changed outcome or threshold.

The largest date, 2015-03-02, supplies 17 of the 20 primary matched cases and all of the 17/6 expected count; its O−E is 37/6 of the total 55/6. Removing it leaves 3/3 versus 0. Thus the small surviving sample is highly concentrated and is not a replicated biological effect. Overlap exclusion is also outcome-dependent: in S01, 18/30 sharp rows reaching seven versus 25/33 others were excluded; for mild rows the corresponding counts are 5/18 and 230/350.

## Rejoining sensitivity

Peer selection stays fixed; only the seven-click outcome is replaced by the joined unique-click count.

| Reading | S01 matched vs expected | S01 changed outcomes (sharp / mild) | S19A matched vs expected | S19A changed outcomes (sharp / mild) |
| --- | --- | --- | --- | --- |
| Same local `Whale` | 29/62 vs 7.6667 | 0/63; 2/368 | 29/62 vs 7.6667 | 0/62; 0/364 |
| Any voice | 38/62 vs 23.3333 | 9/63; 106/368 | 38/62 vs 22.3333 | 9/62; 102/364 |

Any-voice rejoining changes many mild outcomes and raises the expected count, while the observed matched advantage remains positive (S01 O−E 14.6667; S19A O−E 15.6667). The matched O/E falls from 3.78 as annotated to 1.63 in S01 and 1.70 in S19A. On 2015-03-02, S01 changes from 17/44 versus 3.8333 to 26/44 versus 18.5 (S19A expected 17.5). `Whale` is a local annotation label, not proof of caller identity; any-voice joining is therefore a sensitivity control, not a same-whale test.

## Verdict and next test

The plan-primary all-valid reading is **inconclusive** under the frozen rule: only three dates contribute, so it cannot meet the four-date robust condition. The retained-partner sensitivity retains the earlier `annotation-robust` label, but that label depends on excluding duplicate views as potential partners. The primary disjoint O/E is 4.24 (12 divided by 17/6), not a smaller relative advantage than the annotated 3.78; the sample and absolute O−E shrink, while any-voice rejoining reduces O/E to about 1.6–1.7. This qualifies, rather than replaces, W04. It does not show a genuine within-coda cue, because the same encounters are reused and unmarked clicks or alternative boundaries remain possible.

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
