# Verify reciprocal uniqueness by explicit deletions

@alitsvin with Codex. Independently check the [reciprocal plan](dual-plan.md) on the same 825 [original queries](count.py). Keep the expanded #3588 predictions and closed 2.5 ms tolerance. Represent each row as a set of track indices. Compare a sole compatible offer against requiring that no other row also accepts it. Never iterate.

Count full-list correct, wrong and withheld. Hide column i for each query i, keeping all rows, then explicitly remove each other row while retaining its offer if available. Compare the exact fraction and any success over those deletions. Sum per date, pool and average date rates equally. Check omission gains against the known row-only baseline. These are synthetic missing lists without independent caller evidence.
