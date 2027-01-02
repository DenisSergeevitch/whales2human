# Does a changing delay break the intended eight-click paths?

Exploratory sensitivity by @alitsvin with Codex. @raphaelorlev's
[#3534](https://github.com/DenisSergeevitch/whales2human/pull/3534)
reports 25/28 recoveries on active backgrounds and diagnoses the
original paths at constant lag. The [parent](broken-clocks-plan.md)
and [extension](https://github.com/raphaelorlev/whales2human/blob/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock/plan.md)
are known. Here test whether those intended paths tolerate a linear
change **within** each train. No new search or real-clock estimate.

Use exactly the extension's active additions on [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
via search.plant(old, X, Y, 352600+i, minimum=3). Enumerate the 28
combinations in T-1627 DAYS order (zero-based i), alphabetically first
tag per day. Keep all Y marks. For each of the four original windows
per draw use X elapsed seconds u from its first click. Keep original
Gaussian jitter (0.5 ms SD), lag and indices. Add r u / 1000 seconds
to each already jittered copy, r in {0, −0.5, +0.5, −1, +1} ms/s.
Positive means Y gets later. Reset at each first mark without changing
its jitter. These are imposed stress levels, not empirical rates.

Sort and deduplicate Y plus all four adjusted copies together. At each
known eight, count first failure in published order. Require every
elapsed error ≤2 ms absolute (equivalently intersect the seven intervals
−2 ≤ original error in ms + r u ≤ 2), then all seven copied gaps in
[0.1,2] s with population SD >0.025 s, then one to three index steps
per gap in the new union. Compare passes lost and gained against zero.
Count mixtures with 0 through 4 surviving intended paths. At least
three provide support at the plant because source minutes are already
separated by ≥2 and first lags stay together (verify within 2 s and
within 2 s of plant). Unsupported draws score zero and are flagged.

Expect fewer surviving paths for each nonzero rate than zero pooled
and omitting each source date from both roles. Any tie or reversal
fails that check. Also report ≥3-path losses and gains, without
interpreting this as winning the offset search. Other paths, regular
background and competing offsets could change recovery. Reused dates
preclude independent trials. No source, hearing or behavioral claim.
