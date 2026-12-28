# Stable pulse ranks still disagree across recorders

[Plan and amendment](id-rankhold-plan.md) · [Code](id_rankhold.py) · [Counts](id-rankhold.csv) · [Split clicks](id-ranksplit.csv)

**One of eight disagreements survived, at the cost of withholding three agreements.** In the harder of two conversations the tags agreed on 10/11 retained series. Keeping the same number of series farthest from the fitted boundaries gave 5/11. But demanding stability from tag a alone retained all eight disagreements. This is a poor basis for assigning a caller from an arbitrary recorder.

## What is stable?

We reused the paired series of [#3321](../theories/current/paired-profiles.md). The two influential training examples identified by [#3327](../theories/current/pulse-anchor.md) motivated the deletion budget. We did not remove those two specifically. Each tag independently splits earlier series into low and high groups using median pulse spacing inside a click. A series gets the nearer rank after its own clicks are measured. Withhold if removing any one or two prior examples changes that rank or prevents the fit. Unlike the earlier omission audit, the target and evaluation set stay fixed.

The two tags already had to be linked by timing. The [parent mask](paired-profiles/views.py) aligns clicks to within 1 ms relative to each series start, rejects ambiguous matches and nearby marks on another series, and requires at least three usable spacings on each tag. The [forward sample](paired-profiles/models.py) requires at least nine eligible prior pairs completed on both tags and the original model fits in both directions. Each abstention decision uses one side's values, conditional on that joint eligibility. Testing stability on both sides requires both recordings. Low and high refer to a changing split of measurements, not known whales.

## Results

| Bout and required stability | Retained | High on a / b | Disagreements | Agreements lost | Disagreements at equal count by margin |
|---|---:|---:|---:|---:|---:|
| First, both | 22/22 | 19 / 19 | 0 | 0 | 0 |
| Second, no test | 21/21 | 13 / 5 | 8 | 0 | 8 |
| Second, a | 20/21 | 12 / 4 | 8 | 1 | 8 |
| Second, b | 12/21 | 4 / 3 | 1 | 2 | 3 |
| Second, both | 11/21 | 3 / 2 | 1 | 3 | 6 |

One deletion and two gave identical decisions on all 43 tests. The joint rule met the coverage, rank diversity and margin criteria but failed the planned zero-disagreement requirement. Choosing the largest margins over the whole bout is a retrospective comparison. It cannot be used to set a real-time threshold. The [independent integer implementation](id-rankind.md) matched the digest of all ranks and stability flags.

* **Prevalence matters.** Preserving the high and low counts in each quarter of the second bout gives just six [reassignments of retained labels](id-ranknull.md). Two reach 10/11. Only five retained slots can change the total. Selection and serial dependence preclude treating these as independent trials.
* **A simpler alternative kept more.** Requiring [four examples per group](id-rankmin.md) instead of three gave one disagreement in all 21 second-bout series. Five gave two. Neither consistently improved absolute prediction error over adding the median past offset. These settings were already examined on this date.
* **Split-click sensitivity, added after scoring.** Using alternating aligned clicks on opposite tags as in #3321 reduces the minimum to two usable readings per side and changes the sample. In one orientation the second bout went from eight disagreements in 18 to zero in ten retained, versus six at equal count by margin. Swapping the halves gave two in 18 before selection and one in 17 after, tied with margin. Both orientations retained 21/22 first-bout agreements. These are repeated measurements of the same bouts.
* **Synthetic contamination.** Repeating [the first-bout stress test](id-rankstress.md) kept all 555 decisions on clean or singly shifted training histories. With two extreme shifts it withheld all 4,590 decisions across 306 placements. This leaves no accepted cases for assessing accuracy in that arm.

No caller or listener was localized. The two bouts share 31 March 2015 and the training histories overlap. To test identification, require independent source labels and new recordings before assigning identities or choosing a preferred tag.

## Replay

Credit the Dominica Sperm Whale Project field teams and Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant for [S19A](../SOURCES.md#s19a-retagged-deployment), @lemonleks for the #3074 pair catalogue and @weals-theater for #3321 and #3327. Follow [the original sources](paired-profiles/README.md#inputs) and [input hashes](pulse-anchor/README.md#replay). The pairing table derives from the same recordings. Dataset terms are unclear. Keep both inputs outside the checkout. No input rows are redistributed.

Set D to a directory containing S19A/dswp-2014-2016-retagged-maor-2025.csv and the pinned LF catalogue named coda-pairs-62225543.csv. The wrappers provide temporary aliases for the parent loaders. Use Python 3.11 on a system supporting symlinks.

```sh
for check in hold ind null min stress
do
    python3 -IB "experiments/id_rank$check.py" "$D" || exit 1
done
git diff --exit-code -- 'experiments/id-rank*.csv'
```

Expect unchanged tables and matching digests in the main and independent calculations.

## Other paired dates

[Outside sw090](id-ranktransfer.md), the stability and equal-count margin rules kept exactly the same ten comparisons. Their nine agreements were forced by rank counts within each group.
