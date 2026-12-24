# Neither singleton survives removing earlier deployments of its own ID

[Plan e57a3c7fa](id-sourcecross-plan.md) · [Sessions](id-sourcecross-sessions.csv) · [Date omissions](id-sourcecross-summary.csv)

On the 12 primary queries over nine dates, removing the same catalogue
ID from rhythm donors changes correct / incorrect / withheld unit calls
from 3 / 6 / 3 to 1 / 8 / 3. Both correct name suggestions disappear.
All 12 lists are empty, including all eight newcomers. The unchanged
full IPI lists still contain both names. Zero false singletons here
comes with zero coverage.

| Returning query | Removed / available same-length codas | Target remaining | Original → cross-ID unit |
|---|---:|---:|---|
| sw085a |144 / 1229|0|U → J|
| sw090b |1 / 5|0|A → A|
| sw091a |87 / 2136|0|J → J|
| sw133a |48 / 2595|184|J → A|

Only sw133a tests retention with another member available. Its nearest
donor changes from sw114b line 3446 to sw061b line 776. Removing any
48 of the 184 other J codas instead leaves the original winner.
For sw085a the only U donor was sw078a. Losing that hit is structural.

Deleting equally many other-ID donor sessions gives 3 expected correct
and 0.10 wrong singletons, deleting equally many other-ID codas gives
2 and 0.041. These controls retain the original two nearest donors by
construction. They check library size, without identifying why those
donors ranked first. Within-unit size matching is feasible on only one
of four returns. The other eight primary matches there delete zero.
Session masks are enumerated and coda masks counted by first surviving
distance. Zero masks denotes unavailable controls. The chance column
always gives expected unit hits drawing uniformly from the cross-ID
library, restricted to the indicated matched queries.

Only three primary queries retain both target and competitors. One
unit hit versus 0.135 expected comes from nonfocal sw091b. Omitting
2015-04-01 leaves 0 versus 0.101. Every omission leaves zero cross-ID
singleton hits versus one or two original. At 16+ the 19 queries give
2 correct units on 7 competitive queries versus 0.652 expected.
Three lists are ambiguous, including two of 13 newcomers. All others
are empty. Neither screen supports the proposed transfer criterion.

These are reused deployment labels, with potentially shared calls
across tags. The first coda need not come from the named individual.
Only one supported primary return leaves cross-member recognition
unresolved. A decisive replay needs new dates with several independently
localized members per unit at matching lengths.

## Replay

Use Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
and Beguš et al. [S58B](../SOURCES.md#s58b-spectral-labels) from the
Dominica Sperm Whale Project. Supply the two hashed tables specified
in the plan from sibling #2353 commit 3d96fc398. The second command
reruns scoring, recomputes donors from floating-point raw gaps and
checks tied masks by exhaustive toy enumeration. An initial unavailable
control returned the wrong container and the first check attempted
ICI41 before validation. Both execution errors were fixed.

```sh
../inputs/env/bin/python -IB experiments/id_sourcecross.py ../inputs ../research-id-sourceledger/experiments
../inputs/env/bin/python -IB experiments/id_sourcecross_check.py ../inputs ../research-id-sourceledger/experiments
```
