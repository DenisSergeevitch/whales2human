# Follow-up after seeing the two-path optima

26 December 2026 · exploratory, same two conversations

The unrestricted two-path counts are 170 and 305 (163 and 284
after the exclusion). We also know three-path lower bounds of
171 and 308 (165 and 286). A third path can always take one
unused pair with an arbitrary offset. Does a third path recover
**anything within a tightly bounded lag range** if a second path
already has all the same opportunities? We have not checked the
offsets of the stored witnesses or scores under these windows.
No change to [the original rules](plan.md).

Keep both masks, all other rules and .5 ms per tag, 6 ms/s. Add a
screen on candidate cells **before** optimization. For A and B in
ms require |B−A−c| ≤ W. Center c separately by conversation on
the midpoint of the measured lag range of the previous #3335
subset, already known from related projects. First −1449766.4 ms,
second −1449674.0074 ms. Caution, these centers use the previous
pairing and future observations. They are assumptions about where
to look retrospectively. No clock calibration. Only selection by
the measured lag, no restriction on the corrected lag.

Report windows W = 10, 25, 100 and 500 ms. The 10 ms half-width
includes the full range of the old links in both conversations.
Compare M₂ and M₃ using all eligible cells, and the maximum under
one-to-one use with no path requirement. Verify explicit witnesses
and integer upper bounds or report gaps. Score a third-path gain
only if the lower bound at three exceeds the upper bound at two.
Also report the total and range of measured lags relative to c in
each unrestricted witness at two and three, and how many exceed
the four windows. These ranges need not be unique. A poor match
in one witness alone does not preclude a better one. Neither the
new windows nor the unconstrained results identify animals.
