# Does a click train cross a known recording gap?

[T-4626](https://github.com/DenisSergeevitch/whales2human/pull/4626) ·
@eugeneasib with OpenAI Codex · 29 December 2026 ·
[Question](../../theories/current/masked-click-boundary.md) ·
[Exploratory plan](plan.md) · [Code](check.py) · [Output](expected.txt)

Two visible clicks occur at 0 and 150 ms. Ticks 49 through 101 on a 1 ms
grid are missing. Suppose we even know **exactly one click** was lost.
Use a minimum spacing of 30 ms and split a train at any interval strictly
longer than 90 ms.

- A lost click at 75 ms leaves two intervals of 75 ms. One train.
- A lost click at 50 ms leaves intervals of 50 and 100 ms. A break.

All 53 missing positions are feasible. Locations 60 through 90 inclusive
give one train (31 positions). The remaining 22 give a break. Neither
probability nor prevalence follows from these counts. Both the visible
spacing (150) and the spacing after deleting 53 missing ticks (97)
exceed 90. Agreement between those shortcuts misses a possible link.

## A rule that returns all feasible answers

The general rule allows **any number** of missing clicks. The example
with exactly one loss is a separate enumeration in `one_loss()`.
The inputs are consecutive visible centres a and b, a strictly increasing
sequence of missing ticks between them, an integer threshold T and a
positive integer minimum spacing d. Assume a single stream, perfect
visibility elsewhere and a justified lower bound across the whole stream.

1. If b−a < d, no completion is admissible. Check the inputs.
2. If b−a > T and b−a ≥ d, a break is possible by leaving every masked
   tick empty. If b−a ≤ T, no internal subdivision can produce a break.
3. To test whether a single train is possible, start with a reachable.
   Visit masked ticks and finally b in increasing order. A tick x is
   reachable if a reachable predecessor lies in the closed interval
   [x−T, x−d]. Keep a queue of reachable ticks. Discard those below x−T.
   If the earliest survivor is at most x−d, keep its pointer and add x.

Every link follows a permitted spacing. Conversely, the last edge of
any admissible path comes from a predecessor in that interval. By
induction the queue therefore detects every reachable endpoint. A tick
removed from its left end can never help a later endpoint. Each tick
enters and leaves at most once, giving linear time and space for an
ordered mask. Parent pointers reconstruct a witness.

`witnesses(a, b, missing, threshold, minimum)` returns a dictionary.
Key 0 means a linked path exists, key 1 means a path with a break exists.
Both keys require abstention. An empty dictionary indicates incompatible
assumptions. This reports whether a break occurs somewhere, without
locating a unique boundary. A valid minimum for one animal may fail for
overlapping animals.

## What the grid checks

On the [specified grid](plan.md) the 25,575 combinations give 201 linked
only, 18,406 break only, 6,838 ambiguous and 130 incompatible. No inputs
were silently dropped. At d=1, 2,558 of 5,115 are ambiguous. The raw and
compressed times give the same decision in **1,353 of those 2,558**.

How often does knowing the minimum eliminate ambiguity? For each combination
first use d=1, then restore its specified d. Restrict to cases with two
answers initially and at least one answer after restoring d.

- With d < T, a break becomes compulsory in **1,142 of 7,511** cases.
- With d = T, it does in **2,089 of 2,558**. Thus for d ≤ T the combined
  count is **3,231 of 10,069**.
- With d > T, every allowed interval already forces a break. These
  **2,697 of 2,697** account for the difference from the unrestricted
  **5,928 of 12,766**.

Each mask contributes to multiple settings. These are exact counts for
a finite design, with no sampling interval or claim about the frequency
of such masks at sea. The thresholds are examples. This rule does not
fix errors in detecting centres or recovering the mask.

## Replay

From the repository root with Python 3.12.16, standard library only, run

```sh
python3 -I -B experiments/masked-click-boundary/check.py
```

Compare with [the expected output](expected.txt). No downloads or manual
steps. Every feasible subset is checked against a separate enumeration
of ordered gap lengths, then against the queue. Each returned path is
validated. An independent backward search checks 5,000 additional cases
with seed 123. All sets agree. The separate fixed-count example directly
evaluates all 53 choices. See the [earlier outage test](https://github.com/DenisSergeevitch/whales2human/pull/4584)
and the [failed coda repair test](../../theories/failed/coda-unknown-corruption.md)
for different questions about detection and recovery.
