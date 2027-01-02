# Can seven consecutive clicks rescue a missing endpoint without false clocks?

The previous [transfer](id-clocktransfer.md) recovered no first-click challenges. All dates and that failure are known. Test new insertions on the same S429C lists, no new-day claim. Use the same 38 pairs omitting 27 and 37 without renumbering. Run #3534 plant minimum 3 seed 364100+i. Retain the entire receiving background. The lag is hidden during search. Arms:

* blank unchanged, two first two original trains only, both negative.
* first, last, interior remove respectively click 1, 8 or 4 of each of the first two copies. random removes one ordinal per train in all four copies using numpy default_rng(364300+i).integers(0,8,4) zero-based. In each positive add +0.0005 times within-train elapsed source seconds since the original first mark to each copied time before deletion. Keep original jitter.
* rival superposes two sets of four intact jittered copies, from the first draw and a second independent plant with seed 364200+i, on the same original background. Require lag difference >4 s. This arm has no unique answer. A declaration of either clock is a failure of abstention. Report missing placements for each arm. Count unavailable positives as misses. No retry beyond the original 40 tries.

Compare frozen [cap](id-clockflex.md) versus its union with paths from an eligible consecutive source seven (six gaps in [0.1,2] seconds, population SD >25 ms). Require all seven in order, at most three receiver steps per gap, ±2 ms elapsed tolerance and one fitted slope within ±0.001 per train. Both directions, deduplicate X,Y starts. For each observed lag lower edge count separated X minutes in the next closed two seconds using #3534. Require at least three, strongest count then smallest edge. For both algorithms veto a decision if any qualifying lower edges differ by more than two seconds. Report vetoes, raw triggers, accepted hits and wrong offsets (outside ±2 s of plant). Require improved first and last, at least 23/28 fraction on first, last and interior separately, no blank, two or rival declarations, no wrong positives. Random is a stress test. Report leave-one-pair ranges. Repeat known sw14_119a/b as one reference only. Repeated trains or extra paths may create spurious support. No estimate of caller identity or natural overlap.

## Computation check before first scores

Use an exhaustive blank scan. For each insertion rescan all receiver origins within 21 preceding index steps of any added mark, including the marks themselves. Carry over all other blank matches by elapsed timestamp. Both directions use at most 21 steps (six receiving gaps of three plus one extra three across an omission, or at most seven source steps). Compare exact sets with complete rescans on the three shortest pairs by combined lengths, ties by pair index. Stop on disagreement.

## After scoring

Recompute the two rival failures (11 and 31) and the extra union hits on pair 20 (first, last and interior) with exhaustive scans. Count separated minutes within ±2 seconds of each injected offset and compare to the decision. For pair 20, restrict the scan to the actual additions with background removed on the receiving side, forward only, to distinguish support from incidental marks or other source starts. No changes to the decision rule.
