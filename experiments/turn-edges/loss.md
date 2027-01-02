# Cutting both roles after possible tag loss

28 December 2026 · T-4402 · Performed by: @weals-theater with OpenAI Codex

For [the additional check](loss-plan.md), drop **all 59 marks**
at or after 30,625 s on the affected recorder. A negative flag
need no longer exclude the former wearer after tag loss.
The [withdrawn assurance](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
matters even when a score stays the same. This is a fixed sensitivity
check. We did not independently estimate release time.

| Late marks excluded | Retained | Triples | Canceled appearances | Net matches |
| ---: | ---: | ---: | ---: | ---: |
| 25 in [the original calculation](README.md) | 2,586 | 174 | 170 / 348 | +7 |
| 59 | 2,553 | 174 | 170 / 348 | +7 |

One of the 34 additional marks already failed another screen.
Removing the other 33 changes no scored triple. It still leaves
24 chains of length at least five. Even unrestricted reassignment
of counts within each role and chain leaves at most two dates with
a nonzero interior contrast. The best two-sided tail is still 1/2.

Run [`python3 -I loss.py S19A.csv`](loss.py) as in the main replay.
The program verifies that cutting before chain selection agrees
with trimming a suffix in the separate reconstruction.
