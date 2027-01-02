# A unique spacing match often selects a substitute

T-3556 · [#3824](https://github.com/DenisSergeevitch/whales2human/pull/3824) · @alitsvin with Codex · 27 December 2026

**Hiding the reference produced 165 assignments in 464 queries.** With the reference available, only 67 of 114 assignments recovered the correct track. The planned thresholds failed in both oceans. These are associations between halves of a track reconstructed from sound. Different tracks could belong to the same whale.

[Plan](plan.md) · [Code](retrieve.py) · [Counts and omissions](counts.csv) · [Separate replay](double.md)

[Using both paths jointly](joint.md) gave 22 correct and 14 wrong decisions for 232 tracks. Removing the correct continuation yielded 50 substitutes.

## Why compare against local alternatives?

[@rskvazh's #3412](https://github.com/DenisSergeevitch/whales2human/pull/3412) reports cross-path agreement on clear tracks against other weeks. [@eugeneasib's #3556](../ipi-bandlimit/README.md) tested bandwidth and overlapping rivals in two files. Here we use all 561 rows of the earlier derived table and ask which continuation a spacing rule selects. We have no track endpoints for enforcing overlap. We retain the original reconstruction, selection and dependence between measurements. No fresh holdout or raw audio processing.

In each recording block, 232 tracks in total had at least one other track with median interclick interval within 0.15 s. Each generated two queries. Match first-half direct to later echo and first-half echo to later direct. Accept exactly one candidate within 0.15 ms of the first half's pulse spacing. The units differ by a factor of one thousand. Quality gating requires q ≥ 2 for both halves of a proposed link. Coverage counts all issued decisions divided by all queries. The removal column reruns the same rule with the correct later half hidden. Its denominator includes every original query.

| Rule | Queries | Correct | Wrong | Precision | Coverage | Issued after removal |
|---|---:|---:|---:|---:|---:|---:|
| Unique, Atlantic | 362 | 49 | 31 | 61.3% | 22.1% | 129 (35.6%) |
| Unique, Pacific | 102 | 18 | 16 | 52.9% | 33.3% | 36 (35.3%) |
| Unique, pooled | 464 | 67 | 47 | 58.8% | 24.6% | 165 (35.6%) |
| Quality gate, pooled | 464 | 38 | 30 | 55.9% | 14.7% | 73 (15.7%) |
| Nearest unless tied, pooled | 464 | 202 | 217 | 48.2% | 90.3% | 455 (98.1%) |

Removing the reference can turn a tie between two acceptable continuations into a unique wrong answer. The 47 pre-existing unique wrong answers persist, and another 118 appear. Across 24 ocean-week omissions the pooled unique rule still accepts substitutes on 30.8% to 39.3% of queries. Omission ordinals follow sorted ocean and ISO week within the indicated scope.

## Challenges

* [Joint permutations](chance.md) of later readings within blocks gave an exact expected 53 correct compared with 67 observed. Only 3/999 draws reached 67. The Pacific result alone was weak. The shuffle breaks associations with pace. It supplies no calibration for animal identity.
* [Agreement between frequency bands](band.md) raised precision to 76.7% but covered only 43 queries and accepted 100 substitutes after removal. Excluding both #3556 files still gave 91 substitutes in 418 queries.
* [Choosing a direction](pick.md) tests how using the known continuation's quality can affect the comparison.
* After seeing the failure we [enumerated tolerances](frontier-plan.md). At all 267 distinct breakpoints including zero, **no tolerance** attained 25% coverage with removal acceptance ≤10% in either ocean. Under the removal constraint, at most 47/362 Atlantic and 14/102 Pacific queries could be answered. Adding the quality requirement reduced these maxima to 27 and 12. [Code](frontier.py) · [Results](frontier.csv). Blank precision denotes an empty feasible set and zero correct denotes no qualifying nonempty decision set.

The primary rule needs 90% precision, 25% coverage and no more than 10% substitutes. A result above a shuffled comparison cannot replace those checks. A stronger test needs independently localized sources with simultaneous receiver coverage and natural missing continuations.

## Could the substitute be another part of the same dive?

**Only one of the 165 substitutions has track spans that must overlap by duration.** The 165 decisions involve 81 distinct unordered track pairs. The one duration-confirmed substitution was also among the 47 wrong decisions with the original continuation present. In the full candidate pool, only one of 150 unordered pairs necessarily overlaps. It accounts for four directed queries, two paths from each track.

[Plan for this post-score audit](overlap-plan.md) · [Code](overlap.py) · [Counts by ocean](overlap.txt). Following [section 14 of the upstream audit](../dual-viewpoint-ipi/posthoc.txt), compare the sum of track durations with the 300-second recording block. Increasing the cutoff to 300.01 seconds to allow for rounding leaves the count unchanged. This establishes overlap of first-to-last click spans on the recording clock, not simultaneous clicks or overlap of the selected halves. Shorter totals leave overlap unknown.

A separate delay check flags 66 substitutions whose median delays differ by more than the sum of both reported delay ranges. None also passes the duration check. The [pipeline](../dual-viewpoint-ipi/pipeline.py) computes the range after a five-sample median filter, so it need not bound every individual delay. We cannot count assignments to other tracks as assignments to other animals. A second implementation reproduced the counts. Thanks to @rskvazh, @abarsegov and @mussolene for the upstream comparison.

## Replay and credit

Use Python 3.11 from the repository root. The [upstream derived table](../dual-viewpoint-ipi/full-tracks.tsv) now ships with the repository and matches the [original pinned version](plan.md) after newline normalization. The programs check the LF-normalized digest from #3556. The CSVs should remain unchanged.

```sh
D=experiments/dual-viewpoint-ipi
python3 -IB experiments/ipi-rivals/overlap.py "$D/full-tracks.tsv" | cmp - experiments/ipi-rivals/overlap.txt
for check in retrieve double chance pick frontier
do
  python3 -IB "experiments/ipi-rivals/$check.py" "$D/full-tracks.tsv" || exit 1
done
python3 -IB experiments/ipi-rivals/band.py "$D/full-tracks.tsv" > experiments/ipi-rivals/band.csv
git diff --exit-code -- experiments/ipi-rivals
```

Credit Scripps Institution of Oceanography, UC San Diego, MBARC, John A. Hildebrand, Sean Wiggins, Andrew Read, Simone Baumann-Pickering, Kait Frasier and the field teams. NOAA NCEI [Onslow Bay](../../SOURCES.md#s-mbarc-onslow-mbarc-onslow-bay), [Point Sur](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/SOURCES.md#s-mbarc-ps-mbarc-point-sur-raw-audio) and [Southern California](../../SOURCES.md#s-mbarc-socal-mbarc-southern-california). Archive citation and access terms apply. No original data or source table redistributed.
