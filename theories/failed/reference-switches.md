# A 5% reference error budget per receiver need not reverse the Bahamas result on 25 March

T-5977 · [#5977](https://github.com/DenisSergeevitch/whales2human/pull/5977) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/bbf08d14296367652c5179be6069d091102289ad/experiments/reference-switches/plan.md) · [Analysis](../../experiments/reference-switches/analysis.py) · [Output](../../experiments/reference-switches/result.txt) · Related [#4356](https://github.com/DenisSergeevitch/whales2human/pull/4356), [#3552](https://github.com/DenisSergeevitch/whales2human/pull/3552)

**The smallest common receiver cap needed for a strict vote lead ranges from 3.92% to 5.88% on 25 March. It is 16.95% on 30 March.**

[Local history beat votes](../../experiments/first-arrival-order/README.md) by 18 matches out of 292 on 25 March 2002 and 112 out of 349 on 30 March. Replacing a local-only reference with the joint choice subtracts two from the lead. Thus 10 and 57 such edits would suffice if they could be concentrated anywhere.

But the local-only cases are distributed across receivers. The parent’s *Disagreements* paragraph fixes 47 local wins on the first day and 118 on the second. For a receiver with local hits a, joint hits b, d disagreements and n cases, let w be local-only hits. Then a−w are common hits, at most n−d. Joint-only hits equal w−a+b. Each of these cells and the remaining misses must be nonnegative. Those constraints and the date totals alone leave 2,399 possible allocations on the 25th and one on the 30th.

For each allocation sort the cost of the kth edit at each receiver, k/n, and take the required order statistic. At a cap of 5% only **some** allocations on the 25th let the votes pull ahead. Leaving out A or C makes that possible for all allocations. Leaving out E or F makes it impossible. The 30th never flips at that cap even after deleting any one microphone. So the proposed sharp separation by date failed in its first half.

## What the comparison establishes

A direct count of available edits at and immediately below the critical fraction verifies each optimum. Receiver totals reconstruct the pooled scores. This is a worst case under separately editable references. The allocations use published summaries and ignore coupling across peaks and echo lines. There is no estimate of actual reference error. Only the selected margins enter. The parent’s original check.py --cases replay with the recordings can resolve the actual allocation. After scoring, the code also verifies the parent report containing the two totals in the plan (SHA-256 `ab511fe94a0e5d0b56740ba10494b58f6b43d736acdd77d2a68e4b5ae4212d3c`).

**Next test.** Independently label the disputed arrivals at each receiver, retaining the number of changed reference choices per physical echo line.

## Replay

Use Python 3.11 or later from the repository root. The script checks the [input version and rules](../../experiments/reference-switches/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/reference-switches/analysis.py | diff -u experiments/reference-switches/result.txt -
```

Expect no differences. See the [complete results](../../experiments/reference-switches/result.txt) for the comparisons and checks.

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings) (NAVSEA Newport and AUTEC, Adam et al., clock notes by Eva-Marie Nosal, original terms unspecified) via @ormeilu #4356, worst-case relabelling at fixed candidate sets.
