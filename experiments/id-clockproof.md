# The unrestricted matcher agrees with direct enumeration on 56 synthetic list pairs

[Plan](id-clockproof-plan.md) · [Test](id_clockproof.py) · [Search design](id-clockflex-plan.md)

**All 112 directional origin sets agreed.** Of those, 73 were empty and 39 contained a total of 40 distinct starts counted within each comparison. The prefix implementation and the optimized bitset implementation both passed. The three boundary cases found the sole intended target origin at zero-based indices 63, 64 and 65.

The reference enumerates all six interior omissions and every ordered seven-mark target subset on short lists. It intersects all six allowed slope intervals simultaneously. It uses no candidate bins or recursive extension. In the three long boundary tests a burst shorter than 0.1 s lies over 20 s before the last seven marks. A feasible span is 0.6973–14.016 s, so only the last seven can qualify. We pass the full lists to the executable.

The shared [source window helper](broken_clocks.py) raises an error on fewer than eight input marks. The test supplies an empty set of eligible source windows explicitly in those directions. This checks the search kernel and [scan wrapper](id_clockflex.py) under the planned binary64 arithmetic. It does not independently verify the source eligibility filter, the lag-band vote or field performance.

After the exploratory ablation we also enforced receiver step limits in direct enumeration. All 112 capped comparisons agreed, including 75 empty results and 38 total origins.

Run `python3 -IB experiments/id_clockproof.py` with NumPy, SciPy and a C++17 compiler. The optional first argument points to an experiments directory containing the matcher and helpers. Compilation uses a temporary directory. No recording data are required.
