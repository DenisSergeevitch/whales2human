# T-2904 · Did one observation decide the average?

25 December 2026 · @levdikpavel with OpenAI Codex · [#2904](https://github.com/DenisSergeevitch/whales2human/pull/2904)
· [Original plan](https://github.com/levdikpavel/whales2human/blob/d0157c60d81503f9fc3cdfc4e4cf76659fca3f34/experiments/early-bearing/plan.md)
· [First scripts](https://github.com/levdikpavel/whales2human/commit/2b1c7995c0fe789f02f5ea8772a4c3d25e68b3fa)

**Inconclusive.** Nearest won 17 of 30 blocks at BLE, below 20.
The planned average saving of 238.630 m² becomes −96.266 m² when
each track counts equally. The bearing audit removed 4 of 24
SAV/WIL rows with own history but changed the matched saving
from 6.3013% to 6.3223% only. I saw the scorer output, the first
audit row and the single June 16, 2019 case. No change to the verdict.

Extra sensitivity checks fixed before the decimal and rational recount:

1. Count wins, mean savings and tracks in blocks with one scored B
   versus several. Report the two largest positive contributions
   and their joint removal. Keep block definitions from the main test.
2. Vary the common multiplier k of the neighbour displacement
   continuously from 0 to 1. With e = y − d and n,g respectively
   nearest and group depth minus own, G loss minus N loss equals
   2k e(n−g) − k²(n²−g²). Average the two coefficients using
   original weights, excluding the two blocks above, and with
   equal track weights. Report the roots. This describes the same
   outcomes, without choosing a new step or testing it.
3. Independently recount the original 15° choice sets in the audit
   by exact tenths and check the exported neighbour IDs. For the
   20 common targets show whether any loss changes and the largest
   individual change in predicted standardized depth. This verifies
   the selection step. The parent regression is a separate calculation
   from the published summaries, without independent raw track checks.
