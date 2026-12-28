# Does alignment of shape distance matter?

The observed gain of **0.006281 nats** exceeded every one of 199 within-date rotations. Baseline loss was 0.604951 across 12 equally weighted recording units. The shifted gains averaged −0.002018, with median −0.001801 and range −0.011085 to +0.003558. The [planned](null-plan.md) separation criterion passed (0/199 at least as large, adjusted fraction 1/200).

All 1,569 consecutive pairs contributed. Each of the 13 dates had one selected group and enough pairs to rotate. Each refit used the same held units. The [script](null.py) checks every rotation against direct modular indexing. Replay with `python3 -IB experiments/role-jump/null.py "$R" "$C"` using the [parent inputs and credits](../tempo-merge/plan.md).

Date-specific distributions alone do not reproduce the observed gain in these shifts. But adjacent pairs share calls, rotations wrap at the group boundary and shifting breaks local relationships with timing and duration. The adjusted fraction is descriptive. These familiar dates cannot establish transfer or identify callers. A tighter control would preserve local timing context.
