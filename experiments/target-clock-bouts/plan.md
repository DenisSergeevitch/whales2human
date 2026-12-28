# T02 · Can a fast opening predict an early return within one conversation?

26 December 2026 · @raphaelorlev with OpenAI Codex · Exploratory audit, before the new calculations.

[Our #270](../../theories/failed/target-clock.md) gave a .0040 shuffle tail on 103 forecasts on these same seven Dominica development dates. If local tempo and return time simply vary together between conversations, a shuffle **inside** conversations should lose that advantage even with every forecast fixed.

The [original plan](../target-clock-plan.md) and outcomes are known, including the failed May transfer.
[T-2595](../../theories/current/one-name.md) and [T-2623](../number-scope/README.md) show how one file can contain 31 conversations.
Renaming callers alone cannot affect #270, which pools all labels other than 1. The issue is **which tempos the comparison exchanges**.
[T-269](../../theories/current/joint-cue-controls.md) shows why to hold the forecast fixed first.
I checked the [log](../../LOG.md), [source overlap](../../SOURCES.md#which-recordings-overlap), open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Before this plan I read published work and code and checked the two input headers and hashes. I have not scored the new comparisons.

## Fixed cases and score

- Use Sharma et al., DSWP and Project CETI [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue CSV and Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged CSV, full hashes in [the original reader](../target_clock.py). Link only. S19A supplies conversation labels on the **same** recordings.
- One S01 view per date, Apr 16, 24, 29 of 2014 and Mar 2, 19, 26, 31 of 2015 (`106a 114b 119b 061b 078a 085a 090b`, respectively). Other tags that day enter only the credit veto. No later dates, May, external recordings or reserved batch. No new listener test or progress check.
- Within each REC sort by decimal start (`TsTo` seconds), then CSV row. B is label 1. Take the immediate successor of each B if non-1 (A) and within (0,8] s. Fix the first following B within (0,8] s of A, including across intervening A rows. Never substitute. Require A's first four gaps to sum to at most 1 s. Drop tied starts in the triple and either B with a same-day focal row on another tag with equal nonzero gap count and every gap within 2 ms inclusive. Use the main sample without the extra near-mark screen.
- Recount the 142 triples, B already started by A5, by A+0.500 s and by both (equality counts). At A+1 s score only the targets still ahead. Early means by A+3 s inclusive, conditional on being marked by A+8 s. A missing target is unknown. No silence inferred.
- History cell at A onset is time since B <2 s and fewer than three starts of any role in [A−8 s,A), two binary flags. Within cell, train on all scored rows of the other dates, `p=(early+1)/(rows+2)`. Use `q=p+0.10` if A5 is strictly before 0.500 s and `p−0.10` otherwise, clipped to [0,1]. Gain is squared error of p minus that of q, averaged within date then equally over nonempty dates.

## Change only the comparison

1. Replay the exact tail within REC × history cell. **Primary audit** adds conversation to that key, using A's row. As in [T-2623](../number-scope/make.py), split only `sw061b002/003/004` on these dates. Assign every call the S19A Bout minimizing (absolute start difference, numeric Bout) on the same tag, using decimal seconds. Flag ties across Bouts. Other files each count as one conversation. Never join RECs. Report assignments beyond 2 ms and repeat with such A rows fixed in singleton groups.
2. Keep targets, eligibility, p and counts of fast openings fixed in each group. Give every placement of its fast flags equal weight, independently across groups. Count placements with gain **at least** observed, including ties and identity. With n cases, f fast and e early, k fast-and-early has multiplicity `choose(e,k) × choose(n−e,f−k)`. Each extra overlap adds `2(q_fast−q_slow)` to summed gain. Convolve exactly with date weights. Report mean, upper tail, mass at the maximum (smallest attainable tail), rows with movable flags and those whose group can actually change the total, by date. Show the decisive groups and drop each scored date in turn, refitting.
3. As checks, rotate the fast flags through every offset in each conversation × REC × history group in A onset order, including zero and repeated arrangements. Separately, keep the REC and history fixed and randomly reorder each split file's contiguous conversation lengths in **all calls** 999 times (Python Random seed 20261226, files in name order per draw, fresh list per file). Assign by chronological rank. Report the share with exact permutation tail at least as large as the tail for the real cuts. This tests fragmentation descriptively.
4. Finally rebuild the entire risk set and histories inside REC × Bout, refit and rerun the primary comparison. List changed triples and histories to distinguish selection from the comparison. Independently reconstruct the key counts and tail from the two inputs.

Use the parent's .05 upper-tail benchmark as a diagnostic. A change from ≤.05 for REC × history to >.05 for the primary comparison means the small tail does not survive. If even the best placement cannot reach .05, call the comparison too coarse to decide. Otherwise report whether the small tail survives and where it comes from. The checks cannot rescue a failed primary comparison.

As the [chance guide](../../theories/current/chance-summary.md) cautions, the shuffles are reference distributions. Rows can share calls. Even a small exact tail cannot establish exchangeability, independent callers, cue arrival, hearing or replication. No source time, motion, echo or path correction is inferred from these single-view annotations. The failed transfer stands.

Replay from the repository root with Python 3.11+ and the two pinned local files, in that order.

```sh
python3 -I experiments/target-clock-bouts/score.py S01.csv S19A.csv
```
