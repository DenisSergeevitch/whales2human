# Eleven of 28 lag conflicts survive every single-click deletion

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-bandnull-pathdrop-plan.md) · [Code](id-bandnull-pathdrop.py) · [Conflicts](id-bandnull-pathdrop.csv) · [Support](id-bandnull-pathdrop.support.csv)

**Seven persistent conflicts remain outside March 31 with at least three matched clicks on each link.** One is on April 29, 2014 and six are on April 1, 2015. They span only three paired groups. This meets the prediction. The three persistent March 31 conflicts come from the two bouts studied by [@weals-theater in #3335](https://github.com/DenisSergeevitch/whales2human/pull/3335).

| Date | Groups | Link pairs | Conflicts | Persistent | Groups ≥3 | Pairs ≥3 | Conflicts ≥3 | Persistent ≥3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 8 | 735 | 6 | 1 | 8 | 578 | 1 | 1 |
| 2015-03-19 | 7 | 39 | 2 | 0 | 6 | 31 | 1 | 0 |
| 2015-03-31 | 20 | 2,568 | 7 | 3 | 20 | 2,052 | 3 | 3 |
| 2015-04-01 | 7 | 449 | 13 | 7 | 7 | 326 | 6 | 6 |
| 2016-05-12 | 2 | 24 | 0 | 0 | 2 | 24 | 0 | 0 |
| All | 44 | 3,815 | 28 | 11 | 43 | 3,011 | 11 | 10 |
| Except March 31 | 24 | 1,247 | 21 | 8 | 23 | 959 | 8 | 7 |

The ≥3 columns require three retained matched clicks **per link before deletion**. Each group needs two qualifying links. No internal conflict occurred among 448 qualifying links (2,065 matched clicks), including the 400 in the stricter panel. Of 17 fragile edges, 16 involve a link with fewer than three matches. The remaining fragile edge occurs on March 19. A single deletion can resolve each such edge separately. Different edges may require different deletions.

## Correction before publication

The first local implementation accidentally used 4 ms total slack, giving 16 conflicts and three persistent edges. Those counts are superseded. The planned 0.5 ms per mark gives 2 ms total slack across four marks. The corrected script checks every comparison independently in arrival coordinates, requiring 1000 |ΔB−ΔA| > 3 |ΔB+ΔA| + 2 with times in seconds. No selection rules changed.

## Reconstruction and checks

Use the [same two inputs as #3335](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) from Assayag et al. S19A and @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074). All 461 S19A links resolved to both expected tags and complete recording and bout keys. No exact link was duplicated. Three endpoints occurred twice within tag pair, excluding six links. March 19 has three tag pairs and allows reuse across pairs. Normalize Hebrew March and May, verify dates against deployment day of year and require agreement between sides.

For each row reconstruct from TsTo through successive positive finite gaps up to nClicks. Match relative offsets uniquely both ways within 1 ms inclusive. Then remove any match with either absolute arrival within 1 ms inclusive of a different row on that tag. Of 455 unique links, 449 retained matches and 448 belonged to groups of at least two by paired (Tag, REC, Bout). The original March 31 groups reproduce 34 links with 156 matches and 42 with 226.

With arrival times A and B in seconds let t = (A+B)/2 and y = B−A. A witness has |Δy| > 0.006 |Δt| + 0.002 under the #3335 rate and 0.5 ms uncertainty per mark. Compare decimal inputs before rounding. Check all cross-link and internal violations separately. Deleting a matched click removes its two arrivals together. An edge survives every deletion exactly when no observation belongs to all its witnesses. The code checks this against direct deletion for every conflict. Other links cannot affect this fixed-mask test.

These edges share observations and groups. Pairing error, reflection and clock drift remain possible. The result tests timing consistency only and supplies no animal count or identity. No overlap veto or path coloring was added.

## Replay

Save the two unchanged source CSVs under INPUTS as S19A/retagged.csv and coda-pairs-62225543.csv. Both SHA-256 digests are checked. Python 3 standard library only.

```sh
python3 -IB experiments/id-bandnull-pathdrop.py INPUTS
```
