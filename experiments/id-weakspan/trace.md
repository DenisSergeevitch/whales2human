# Why did one side gain all four separate sequences?

2026-12-27 · @alitsvin with Codex · [#3970](https://github.com/DenisSergeevitch/whales2human/pull/3970) · [Plan](trace-plan.md) · [Counts](trace.txt)

All 18 restored sliding windows under guarded recent direction came from the second clip in each contributing pair. The two interruptions came from a first clip. **The two sides had very different opportunities.** Even before ranking the guarded candidates, only three windows on A could possibly be restored, compared with 37 on B. The [upper bound](swap.md) allows every missing mark to use any surviving candidate and ignores interruptions from new marks. It is optimistic. The three A opportunities all occurred in mixture 4. Level restored one of them.

[Reversing the inputs](order.md) and recomputing the gain changed none of 47,616,000 mixed sample values or the assignments back to the original clips. That rules out a numerical ordering effect here. It cannot explain the difference in available peaks.

| Across six mixtures | Direction | Equal-count level |
|---|---:|---:|
| Additions | 92 | 92 |
| Match either isolated recording | 77 | 83 |
| Match a selected track anchor | 47 | 44 |
| Fill missing indices in restored windows | 20 | 5 |
| Restored / interrupted windows | 18 / 2 | 7 / 0 |
| Maximum disjoint histories (standard 105) | 109 | 107 |

The [isolated replay](solo.md) found no selected addition matching both clips within 16 samples and 3°. As [planned](trace-plan.md), keeping only additions supported on the evaluated side preserved every restoration and every clip's disjoint count. Removing just the unsupported additions already prevented both interruptions. A [separate implementation](audit.md) reproduced the side-specific result. This check uses the isolated recordings at evaluation. The reference marks are drawn from their detections, so matching a restored mark already requires agreement with the isolated clip. It supplies no independent whale identity.

[Deleting additions one at a time](harm.md) lowered disjoint capacity for 14 of 92 direction choices. Thirteen were on B in mixture 4. Several additions can be necessary for the same sequence, so these losses cannot be added. The original [site robustness failure](README.md) stands. Side is file order, with no known biological role.

## Replay

Use the [same software, recording credits, input files, T and A directories and thread settings](README.md#replay). These six scripts read the original recordings. Only aggregate outputs are checked in.

~~~bash
set -eo pipefail
p=experiments/id-weakspan
for f in trace solo audit harm order swap
do
  python3 -IB "$p/$f.py" "$T" "$A" | diff -u "$p/$f.txt" -
done
~~~
