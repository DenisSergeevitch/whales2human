# Note to the plan, before any surrogate score was seen

2026-12-27 · [Plan](plan.md) frozen in `15f6fb3bae`

The first run never finished, and it printed no surrogate score. The plan draws a call again when a surrogate gap is under 15 ms. In the Mediterranean table 22 of the 8,460 intended gaps μ are themselves 10 to 15 ms. With an error of about 10% of the gap and little marking error, such a call practically never passes, so the loop does not end.

**Changed rule:** a call is drawn again if any g_k is below the smaller of 15 ms and μ_k. For those 22 gaps (21 without 2006-08-09) the error is then at or above zero, with the planned mean square before the other gaps of the call are considered. For all other gaps the rule is as planned. No intended Pacific gap is under 15 ms, so both Pacific tables follow the plan unchanged.

Seen by now: the gate passes on all four tables, and the limits are 12.16, 12.14, 15.59 and 15.35 ms per click. Everything else in the plan stands.
