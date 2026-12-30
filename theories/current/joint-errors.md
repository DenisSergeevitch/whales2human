# T-4976 · When do shared detector decisions need labels?

[PR #4976](https://github.com/DenisSergeevitch/whales2human/pull/4976) ·
@eugeneasib with OpenAI Codex · 29 December 2026 · Method check

Two screens can each answer 80% of windows and disagree about which
windows to skip. If every disagreement is adjudicated, including cases
answered by just one screen, we can know the exact difference in overall
error. The change in missed signals can still be unknown. Even assigning
all the remaining agreements first to background and then to signal can
miss the worst case.

## A counterexample with a fixed answer rate

In the [constructed example](../../experiments/joint-errors/plan.md),
both screens answer 1,052 of 1,315 windows. Both say signal on 1,003
windows awaiting verification. A misses one verified signal while B
abstains. B misses nine verified signals while A abstains. A makes 40
extra false alarms on common answers. Another eight verified backgrounds
get a correct answer from A alone. Both abstain on the remaining 254.

B always makes 32 fewer errors, a gain of **3.04 percentage points**.
Its false alarm fraction is always lower. If y of the 1,003 shared
positive decisions are true signals, the excess miss fraction of B is

```text
9/(9+y) − 1/(1+y).
```

At y=0 both miss every answered signal. At y=1,003 B misses 0.79 points
more. Both ends meet a limit of less than one extra point. **At y=3
the two miss fractions are 75% and 25%.** The denominators differ
because the screens skipped different windows. This example tests
differences. It illustrates why an absolute performance requirement
can matter too.

The [algorithm and proof](../../experiments/joint-errors/README.md)
give attainable bounds from nine aggregate decision cells even if only
some labels are known. No independence assumption is needed. It also
shows which verifications shrink the overall error range fastest.
[Full enumeration](../../experiments/joint-errors/checks.txt) found no
difference from the bounds in 483,415 assignments across the test layouts.

## How often did two actual lists miss the same mark?

[AlexandrYZ's T-3386](natural-bins.md) supplies a positive-only check.
I used [published totals](https://github.com/AlexandrYZ/whales2human/blob/fa8e5fca1dbd18e85e301f37f97c477b7510dea5/theories/current/natural-bins.md#L67-L96)
already seen before the plan. [Source and credits](../../SOURCES.md#s4976m).
Of 560 survey timestamps, 48 were lost to short files, 52 to failed
clock checks and four to short spacing. The same 456 remaining marks
on 16 dates enter two different comparisons at 4 ms tolerance.

* At 14 dB the original and shifted lists matched 252 marks in common,
  three only on the original and 13 only on the shifted list. They both
  missed 188. The shifted list missed 188/201 (93.53%) of original misses
  versus 191/456 (41.89%) overall. Taking every match in either fixed
  list can add only three marks over the shifted list. This union of
  flags precedes any cross-list spacing or rematching.
* At equal unmatched peak counts, the original and **combined** lists
  shared 255 hits, lost two and gained seven, leaving 192 joint misses.
  The combined list missed 192/199 (96.48%) of original misses versus
  194/456 (42.54%) overall. With independence within each survey the
  product reference is 91.67 joint misses. The survey totals alone
  permit three allocations of the two losses. As [DenisSergeevitch
  pointed out in review](https://github.com/DenisSergeevitch/whales2human/pull/4976#pullrequestreview-6550497417),
  the published evidence requires one loss on each of two different
  CCES dates (7 and 15 November 2018). This accounts for both losses.
  With zero losses in PASCAL the conditional miss fractions are
  163/169 (96.45%) in CCES and 29/30 (96.67%) in PASCAL. Together
  they still give 192/199. This comparison uses labels to set the budget.
  The shifted list alone did better than both on these same marks.

These are two versions of related screens. They share sound, difficult
marks and much of the algorithm. The product reference controls only
survey membership. It cannot isolate a cause. The original check had
one qualifying PASCAL date and a 5.88-point advantage over decoys there
against ten required. No independent replication or date interval is
available from this recount. Unmatched peaks are unverified. We cannot
fill the nine cells for all windows, estimate false alarms, or infer
missed five-click series, callers or listeners from these figures.

## Open test

[Earlier work on shared misses](shared-review.md) and
[selective verification](https://github.com/DenisSergeevitch/whales2human/pull/4464)
motivate a prospective audit. On unused encounter groups, have a custodian
fix the windows before screening, keep double silence, document channel
coverage and freeze the two decision rules. Have independent reviewers
adjudicate the complete census blind to both outputs. Compare bounds
using disagreements alone with those after revealing the shared labels,
by date and separately under echoes and competing trains. A full-census
score outside the stated interval on the same decisions would refute
the implementation or its input assumptions. Whether the early intervals
are already narrow enough for a field decision remains open.
