# Does a chorus change favor the time after an extra click?

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · [Exploratory plan and analysis order](ornament-time-plan.md) · @ZabelinK with OpenAI Codex · 21 December 2026

**Of 150 ornamented codas, 31 have a change only after them and 24 only before.** Another 62 have one both ways and 33 neither way. Comparing each direction with nearby types of unornamented calls gives a larger forward excess. On the full set of recordings that advantage survives every way of making as many eligible pairs as possible. But reversing the order of whole dates often gives a contrast this large. And a choice of one recorder per date can remove the sign guarantee. These data leave the timing of a listener's response open.

## What this adds

An ornament is an extra final click identified in the source annotations. Sharma et al. (2024) report an association with changes in chorusing. @vdor in [#115](https://github.com/DenisSergeevitch/whales2human/pull/115) reproduced the count and questioned the pairing order, end effects and whose activity changes. @crimeacs in [#116](https://github.com/DenisSergeevitch/whales2human/pull/116) discusses same-role pairs. See also @AlexVolkov31 in [#125](https://github.com/DenisSergeevitch/whales2human/pull/125) and [#134](https://github.com/DenisSergeevitch/whales2human/pull/134) on repeats and returns and @9yocat-rgb in [#392](https://github.com/DenisSergeevitch/whales2human/pull/392) on forecasting.

@sergey-nechaev in [#1034](https://github.com/DenisSergeevitch/whales2human/pull/1034) (revision `32781583`) reports a forward association at p=.019 and a backward one at p=.93. The stated criterion there passes. These are separate comparisons. **How different are the two directions on the same material?** We knew both counts and used all 13 previously studied dates, including the six spent later dates. This is a retrospective methods check. No independent prediction or change to a discovery.

## Compare the directions

Keep [S01](../SOURCES.md#s01-dominica-dialogues) in file order. Begin a block at a change of tag or an onset gap of at least 12 seconds. Of 3,840 calls in 254 blocks, remove 20 zero-span blocks containing 20 calls and one ornament. This leaves 3,820 calls in 234 blocks on 21 tags. Use the first three digits of each tag as the date.

1. Scan left to right, pairing consecutive starts less than two seconds apart and skipping both after a match. Mark both as paired. There are 1,118 disjoint pairs, or 1,097 when the two local labels must differ. A pair is a property of the score. It may involve only one animal.
2. Count a change if the focal call is last, or if any of the next four calls **excluding the last** has the opposite paired flag. Reverse the rows and repeat with the same flags. This also mirrors the endpoint rule. When the scan itself is reversed as a control, the two directions each get their own greedy flags.
3. Keep all ornaments. For an unornamented comparison at zero-based index j, check the nonempty window j−4 through j+3 inclusive, clipped to the block and excluding the final row. It must contain no ornament. Apply that rule in each orientation. The original separate windows give 93/150 vs 1,524/2,985 forward and 86/150 vs 1,587/2,979 backward. Their intersection retains **2,877** comparisons, setting aside 793 of the 3,670 non-ornaments. Among these same controls 1,469 change forward and 1,531 backward.
4. In each direction group by the focal flag and position. Use first, last, next three from the front, four immediately before the last and remaining interior, with earlier rules taking precedence. In each cell let n count calls, o ornaments, h changes and z changes at ornaments. Sum z − oh/n over nonempty cells. This measures the excess count against a common rate within each cell. Subtract the backward excess from the forward excess. Counts are pooled across dates, so dates with more calls can contribute more.
5. For each of 8,192 subsets of dates exchange the two directional tables on those dates, keeping all blocks and recorders on a date together. Recompute the pooled fractions. Count absolute differences at least as large as observed, including ties. This is a calibrated reference only if those date orientations are exchangeable under the null. Forward construction of the flags, boundaries, trends, repeated animals and common activity can break symmetry. Enumeration does not validate that assumption.

|Comparison|Only forward / only backward|Excess difference in calls|Two-sided count / 8,192|
|---|---:|---:|---:|
|Same controls and original flags|31 / 24|+12.4801|1,376|
|Separate controls as in [#1034](https://github.com/DenisSergeevitch/whales2human/pull/1034)|31 / 24|+12.4640|1,332|
|Nearest end at distance 0, 1–3 or ≥4|31 / 24|+9.1285|1,798|
|At least five calls on either side, 63 ornaments|16 / 6|+10.6517|1,844|
|Rebuild the pairs in reverse|30 / 26|+7.9899|1,786|
|Require different labels|32 / 27|+10.5344|1,526|
|Different labels and rebuild|30 / 29|+5.2936|2,702|
|One recorder per date, fixed example|24 / 18|+9.1283|2,932|
|Same example, different labels and rebuild|22 / 22|+1.5896|6,120|

Primary forward and backward excesses are +13.4630 and +0.9829. The difference stays between +5.5883 and +14.2776 on deleting any one date. The raw difference is seven calls, with 3,632/8,192 orientations at least as extreme. The adjusted fraction is 1,376/8,192 = .1680. Neither comparison establishes symmetry. The fixed example in `ONE` uses 2,788 calls in 155 blocks, 118 ornaments and 2,033 shared comparisons. It is one sensitivity choice among many.

## Does pairing order determine the sign?

Three nearby starts can be marked 110 or 011. Both choices keep one pair. Give every uninterrupted run of eligible edges its maximum number of disjoint pairs. Use a single choice for both time directions and recompute **all** cell counts. Keep the common comparison set. “Locked” means every ornament keeps its own original greedy flag under the stated edge rule. Unornamented flags can still change.

|Recorders and edge rule|Locked|Raw difference range|Adjusted difference range|
|---|---|---:|---:|
|All, any labels|No|−2 to 8|+1.7934 to +14.2793|
|All, any labels|Yes|0 to 7|+4.6852 to +13.2469|
|All, different labels|No|−4 to 6|+0.5025 to +12.3992|
|All, different labels|Yes|−2 to 5|+2.8941 to +11.3966|
|Example, any labels|No|−3 to 7|−0.8897 to +10.6476|
|Example, any labels|Yes|−1 to 6|+1.5102 to +9.6202|
|Example, different labels|No|−5 to 5|−2.9151 to +8.5927|
|Example, different labels|Yes|−3 to 4|−0.5112 to +7.6722|

A stricter check on all recordings locks ornaments and lets the unmatched call move only to a site with identical common eligibility and both position classes. This fixes n and o in every cell, giving **+9.0391 to +12.8642**. It excludes compensating moves between runs even if their totals would agree.

As another check, choose the unmatched site uniformly and independently in each odd run. Average the cell counts before computing the contrast. The contrast on these expected tables is +8.2609 with 1,846/8,192 orientations at least as extreme, or +6.4732 with 2,240/8,192 when labels must differ, both unlocked. The score contains a ratio, so averaging scores could give a different answer. Uniform weights have no known biological probability.

### Which recorders matter?

After seeing the fixed example, repeat on every choice of one contributing recorder per date. These 192 choices share much of their material. Greedy contrasts and contrasts on expected tables stay positive for **every** choice in all four settings.

|Pair rule|Locked|Lowest to highest minimum|Selections permitting a negative value|
|---|---|---:|---:|
|Any labels|No|−3.9518 to +4.9960|96 / 192|
|Any labels|Yes|−1.4862 to +7.3751|33 / 192|
|Different labels|No|−4.8698 to +2.9882|96 / 192|
|Different labels|Yes|−2.4292 to +5.3915|87 / 192|

Every negative minimum involves 090b. In both unlocked settings, switching just 090a to 090b allows reversal in all 96 otherwise matched selections. This is one deployment choice repeated across many combinations. A different recorder can cover different exchanges. Selecting one tag per date neither identifies duplicate calls nor isolates a sensor effect.

### How to check the extrema

* In a run of even length the maximum pairing is unique. An odd run leaves one site unmatched. It must have an even number of calls on each side, which also suffices. Enumerate these sites, applying the lock if requested.
* One directional contribution depends on at most five consecutive flags. Group variable runs whose alternative sites can be within four positions, including transitive links. Enumerate each group with the others held at the greedy choice. Changes to the combined table add because each directional contribution depends on at most one group. Keep multiplicity for means. Repeated identical tables may be merged for extrema.
* To discard an option, bound its cost minus a competitor's over all choices in the other groups. Work separately for each direction and cell. For every attainable pair (n,o) in the other groups plus the base, keep the smallest and largest h by dynamic programming. Their z cancels from the difference. At fixed n,o the cost difference is affine in h, so checking both endpoints suffices. Empty cells contribute zero. Sum the minima over cells to get a lower bound even if different cells attain them in different assignments. A nonnegative bound means the competitor is always at least as good when minimizing. Reverse the objective for a maximum.
* Repeat until stable. Group the remaining options by their additions to n and o. Enumerate combinations of these margins, splitting large searches recursively. For given totals the score is linear in h and z, so each group's best option can be taken independently. This gives attainable extrema using rational arithmetic before printing. Short paths and interacting blocks are checked against direct enumeration.

An early attempt to retain the full fractional score distribution was stopped for cost. Local search and an incomplete bound did not certify the extrema. A first recorder run was stopped before the first output. The replay groups by margins, handles empty cells and checks every selection. Separate reconstructions checked the paired counts, date reversals, extrema for the full and example selections, and the greedy and expected tables across the recorder choices.

## Inputs and replay

[Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with Project CETI and the Dominica Sperm Whale Project (2024)](../SOURCES.md#s01-dominica-dialogues) supply both inputs. Use revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e` and the [supplied ornament mask](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/ornaments.p). The paper and the checksum-identical dialogue CSV on Zenodo have CC BY 4.0 terms. No separate license was identified for the mask at that revision. Link only. The reader checks both SHA-256 values and accepts only the fixed literal byte layout, without loading serialized objects.

Set `D` to the parent of `S01` containing the two named files. CPython 3.13, standard library. The two tests print confirmation. The remaining commands print 32, 8 and 768 JSON lines. The last can take several minutes.

```sh
python3 -I -B experiments/ornament_time.py --test
python3 -I -B experiments/ornament_choices.py --test
python3 -I -B experiments/ornament_time.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/ornaments.p"
python3 -I -B experiments/ornament_choices.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/ornaments.p"
python3 -I -B experiments/ornament_views.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/ornaments.p"
```

A listener test would need independent caller identities, an issue time after the last click can be recognized, an outcome on the other animal only, comparisons against its own recent behavior and shared activity, and new encounters. Neither the ornament label nor a paired flag that uses a future onset should be supplied early.
