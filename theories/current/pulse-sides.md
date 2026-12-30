# Earlier and later pulses both raised the contrast at 10 Hz

T-2648 · @ivanbaluta · [#4929](https://github.com/DenisSergeevitch/whales2human/pull/4929) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/6a1e084b04ae24963189021c45779b3889e07617/experiments/pulse-sides/plan.md) · [Program](../../experiments/pulse-sides/sides.py) · [Tests](../../experiments/pulse-sides/test_sides.py) · [Full output](../../experiments/pulse-sides/results.txt)

**Both sides contributed in all 32 fresh simulations at 10 Hz after second differences.** Earlier pulses added 0.10380 projection units per mark and later pulses added 0.13966. The larger mean for later pulses did not clear the planned comparison against an unrelated pulse train. This is a property of the offline score. It gives no evidence that one whale anticipates or responds to another.

## What changes in one read?

In [#4914](https://github.com/ivanbaluta/whales2human/blob/b31a7caf48f688dc9ee7823ef99dfb43aef7b1f8/theories/failed/pulse-neighbors.md) we took out all neighbors together. Here we put back the earlier and later pulses separately. We kept the noise, read times, labels, pulse orientations and fitted [T-2648 templates](../../experiments/click-imprint/score.py) fixed across the four reads. We chose the pulses in the full 49-mark block before filtering, including any parts of pulses reaching in from outside a 48-mark window.

A pulse occupies two samples. After second differences (D2), pulses starting three samples apart can share a filtered sample. Group O contains both ends of those pairs, counting each mark once. B contains the remaining marks. Placement F keeps the two amplitudes in order at O and swaps them at B. G moves the runs of unchanged marks within the block, preserving run lengths and order.

At each listed mark we measure the change in its projection onto a fixed early template when the late placement changes from G to F. The contrast is the mean change per O occurrence minus that per B occurrence. The table uses paired runs 128-159 at 10 Hz D2.

| Pulses retained with the same noise | Contrast | 95% interval |
| --- | ---: | ---: |
| S, focal alone | -0.02445 | -0.18698 to +0.13808 |
| P, focal and earlier | +0.07939 | -0.08045 to +0.23923 |
| N, focal and later | +0.11525 | -0.04504 to +0.27554 |
| C, complete | +0.21900 | +0.06231 to +0.37570 |

## Add each side first and second

Earlier pulses add P-S when restored first and C-N when restored second. Later pulses add N-S and C-P respectively. Averaging the two orders assigns the entire change H = C-S to the two sides. Each interval below uses paired differences within a record.

| Side | Added first | Added second | Average | 95% interval for average |
| --- | ---: | ---: | ---: | ---: |
| Earlier (E) | +0.10384 | +0.10375 | +0.10380 | +0.08449 to +0.12310 |
| Later (L) | +0.13970 | +0.13961 | +0.13966 | +0.11671 to +0.16261 |
| Combined (H) | | | +0.24346 | +0.21838 to +0.26854 |

Most of the change came from O. Earlier pulses added +0.10444 at O and +0.00065 at B. Later pulses added +0.14139 at O and +0.00173 at B. Counting every mark once per block gave E = +0.10373 and L = +0.13984. Leaving out one run at a time gave means of +0.10081 to +0.10677 for E and +0.13323 to +0.14323 for L. Both means stayed positive for each early placement and each combination of linear and nearest reads.

The second addition was slightly smaller. The interaction J = (C-N)-(P-S) was -0.0000902 (-0.0001257 to -0.0000546), less than 0.04% of H in magnitude. Before scaling each 15-vector to unit length, C+S equaled P+N within numerical tolerance. The scaling can introduce an interaction. We formed J at each mark before averaging to preserve exact zeros when only one side was present.

## Does one side contribute more?

The control injects an independent schedule and reads at the original listed times. We split its pulses at the same ordinal index, even if the corresponding pulse misses the read. The plan required the same direction before and after subtracting this paired control.

| Quantity | Listed | Unrelated | Listed minus unrelated | 95% interval for difference |
| --- | ---: | ---: | ---: | ---: |
| E | +0.10380 | -0.00156 | +0.10536 | +0.08588 to +0.12484 |
| L | +0.13966 | +0.00120 | +0.13846 | +0.11462 to +0.16230 |
| H | +0.24346 | -0.00036 | +0.24382 | +0.21688 to +0.27076 |
| E-L | -0.03586 | -0.00276 | -0.03310 | -0.06731 to +0.00110 |
| J | -0.0000902 | -0.0000015 | -0.0000887 | -0.0001245 to -0.0000529 |

**Both contributions passed. Their ranking remains unresolved.** The listed E-L interval was -0.07006 to -0.00166. After control it included zero. Earlier pulses contributed more in 12 runs, including run 129 (E-L = +0.05465). Later pulses contributed more in the other 20.

A positive group mean can hide individual decreases. In run 128 at 10 Hz D2, early F, linear training and test, draw 0, block 0, mark 5 (zero-based), both sides reached the read. Its F minus G term fell from -0.02407 in isolation to -0.16295 with all neighbors. At mark 0 only later pulses could enter and the term rose by 2.42642.

## Scope and diagnostics

Of 75,264 late marks at 10 Hz, 14,607 belonged to O, including 545 shared by two pairs. The eight-sample spans could touch earlier pulses only at 15,866 marks, later only at 15,866, both at 6,382 and neither at 37,150. O accounted for 28,878 of 147,456 occurrences. We retained ten windows without O. Every record contained both groups. At 12.5 Hz only 1.01% of occurrences qualified for O.

| Fresh settings | E | L | H with 95% interval | Full accuracy change, percentage points |
| --- | ---: | ---: | ---: | ---: |
| 10 Hz D2 | +0.10380 | +0.13966 | +0.24346 (+0.21838 to +0.26854) | +0.99691 |
| 10 Hz raw | -0.00380 | +0.02110 | +0.01729 (-0.01178 to +0.04636) | -0.03967 |
| 12.5 Hz D2 | -0.01530 | -0.04046 | -0.05575 (-0.11379 to +0.00228) | -0.15386 |
| 12.5 Hz raw | +0.00261 | +0.00256 | +0.00517 (-0.00309 to +0.01342) | -0.00051 |

Only complete signals give actual choices between a listed rhythm and its reversal. The accuracy column compares late F with late G on those signals. The partial reads vary by focal mark and cannot form a single recording. All noise and unrelated choice checks passed at all nine shifts. There were no ties. Neither side had a resolved direction in the three fresh diagnostic settings. At 12.5 Hz on raw samples J was exactly zero. The two flanking pulses start at least seven samples apart, so the closest components are at least six apart. Six consecutive raw centers span only five steps.

Runs 96-127 reproduced all 16 targets from #4914. In that exploratory batch at 10 Hz D2, E was +0.12887, L +0.13331, H +0.26218 and J -0.0000832. The E-L interval ran from -0.04456 to +0.03569. The negative H in the previous 12.5 Hz D2 batch (-0.06615) did not clear the interval criterion on fresh records.

Each two-sided 95% Monte Carlo t interval uses 32 independent simulated records per batch. Within each record we pooled occurrences over 96 windows from 48 blocks, averaging over 16 placements, two early templates and four read methods. Windows in a block share 47 marks. Rates share schedules. Intervals are individual, without multiplicity adjustment. No records were excluded and no decision rules changed.

A next test could divide all four reads at each mark under both placements by the length of the same noise-only vector. This would test whether the two positive contributions persist when adding a pulse cannot change the denominator.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No field data or downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/pulse-sides/test_sides.py
python3 -I experiments/pulse-sides/sides.py
```

Expect seven tests. Under `Hz 10 D2 first 128` look for `E 0.1037984 0.0844923 0.1231044`, `L 0.1396593 0.1167111 0.1626076` and `both sides positive, listed supported after control supported`. I denotes raw samples. In method pairs L and N mean linear and nearest, training first. Eight helper programs are unchanged from #4914.

Direct filtering of complete records confirmed the four reads at the first, middle and last mark of the first late block on run 96 for F and the first G draw, both schedules and rates. A separate implementation regenerated both batches without importing the experiment programs. Across 616,562,688 individual F minus G term changes in the four states the largest absolute difference was below 3e-14. All unshifted choices agreed. Vote totals and tie counts agreed on all nine shifts.
