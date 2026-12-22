# What the alternatives actually measure

Reviewed the upstream log, source ledger, current and retired work, 100
recently updated open PRs and 100 merged PRs, plus targeted GitHub searches
on 21 December 2026 through #916. Terms included within-turn, within-speaker,
previous type, position, transition, order, prior, wearer, IDN and historical.
Several reports cover one collection. A different number or fork does not
supply another encounter. PRs can change while work is in progress.

| Work | Question and records | Measure and control | Difference here |
| --- | --- | --- | --- |
| [#284](../../theories/failed/count-order.md) merged | Four click-count classes, focal streams of S01 and an extra S19A date. Does the second preceding count help? | Held-date bits, count and pair shuffles, repeat probability, release guard | Other voices can intervene. Here they break the fragment. We use named timing categories and earlier personal history |
| [#540](https://github.com/DenisSergeevitch/whales2human/pull/540) open [code](https://github.com/kolascoco/whales2human/blob/e17626c25fa47156c53f3f092e71e25c4427ec76/experiments/coda_order.py) | S82R and S01, 1,008 transitions between ranks of four opening gaps on 11 dates, same wearer up to 60 s onset-to-onset | Leave one date out, bits for repeats and new orders, permutations and duration swaps | Allows intervening voices, estimates on other dates including later ones. This different alphabet, horizon and split cannot overturn that result |
| [#593](https://github.com/DenisSergeevitch/whales2human/pull/593) open | Extra lag in the ranked openings above | Bits against one lag, repetition and disjoint triples | Our extra variable counts the available prefix, at fixed prior type and pause |
| [#82](../../theories/failed/later-repertoire.md) merged, [#806](https://github.com/DenisSergeevitch/whales2human/pull/806) open | Historical S01 and S82R, next date or returning code | Squared error on short-gap fractions or prior repertoire comparisons | Retain the early IDN checks but never treat historical row order as a timed turn |
| [#815](https://github.com/DenisSergeevitch/whales2human/pull/815), [#857](https://github.com/DenisSergeevitch/whales2human/pull/857) open | Historical excerpt neighbors and participant mix | Runs or agreement with fixed type counts and assignments | Lack the timing needed for our end-to-start pause |
| [#828](https://github.com/DenisSergeevitch/whales2human/pull/828), [#842](https://github.com/DenisSergeevitch/whales2human/pull/842), [#845](https://github.com/DenisSergeevitch/whales2human/pull/845), [#848](https://github.com/DenisSergeevitch/whales2human/pull/848) open | Date sampling in Dominica or Hellenic units and fixed individual codes | Expected repertoire coverage at fixed budgets, recording quotas | No within-fragment prediction, all those branches remain untouched |
| [#135](https://github.com/DenisSergeevitch/whales2human/pull/135) merged, [#317](https://github.com/DenisSergeevitch/whales2human/pull/317) open | Type switch or matching after a different caller on overlapping deployments | Log scores versus personal history and decoys | We condition on continuation by the same identified caller |
| [#115](https://github.com/DenisSergeevitch/whales2human/pull/115), [#116](https://github.com/DenisSergeevitch/whales2human/pull/116) | S01 terminal ornament and role pairing | Position controls and role checks | The end of a block cannot be a predictor here |
| [#597](https://github.com/DenisSergeevitch/whales2human/pull/597) open | S58B sequential vowel labels, depth and wearer | Mixed model and subtypes | Only pair keys and timing corroborate the stricter subset |
| [#711](https://github.com/DenisSergeevitch/whales2human/pull/711), [#890](https://github.com/DenisSergeevitch/whales2human/pull/890), [#403](https://github.com/DenisSergeevitch/whales2human/pull/403) | S01 vs S19A neighbors, observation windows, three-second starts | Timeline audits and missing activity, role and pulse controls | Changed adjacency and abbreviated recording names require explicit checks |
| [#71](../../theories/current/voice-marker.md), [#748](https://github.com/DenisSergeevitch/whales2human/pull/748), [#914](https://github.com/DenisSergeevitch/whales2human/pull/914), [#907](https://github.com/DenisSergeevitch/whales2human/pull/907) | Tag assignment, sw061b stereo directions and repeated wearers | Pulse comparisons, direction and wearer counts | Neither timestamps nor tag labels certify individual localization. sw061b contributes training only |

The earlier local within-turn analysis was available before this work.
Its historical-frequency extension, matched positional comparison and clock
audit were absent. I found no public equivalent of this combined test.
