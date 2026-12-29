# Six dates can erase the W01 margin. With a closer tempo match, one can.

[T-4537](https://github.com/DenisSergeevitch/whales2human/pull/4537) · Study 203 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**The Pacific result survives the loss of any five matched dates**
under the original three-peer rule and maximum single use. Requiring
the gap just before the forecast to match within 10 ms changes both
the cases and the result. Dropping either 16 April 1985 or 16 February
2013 then permits a tie. This is a sensitivity check of known outcomes.

## Which comparison?

[W01](../../discoveries/closing.md) forecasts no more than two further
marked clicks at a gap reaching 100 ms from click nine. Peers have reached
that click on that date without triggering, match elapsed time to 100 ms
and opening pace to 10 ms, and are among the three nearest. We use
@d0kukin's [original floating-point comparison](../../discoveries/closing-disjoint.md)
and @aklto's [replay and recent-tempo check](../recheck-closing-disjoint/score.txt).
No peers are selected anew. The exact-decimal alternative already
reported for W01 changes one peer and the minimum to +7. The thresholds
below refer to the original calculation only.

Of 285 forecasts on 47 dates, 129 on 28 dates have peers. Take a maximum
number of pairs with no row repeated in either role. Score +1 if only
the forecast succeeds, −1 if only its peer succeeds and 0 otherwise.
Every pair lies within one date. Thus any global maximum must attain
the local maximum size on every retained date. The published lower and
upper signed totals can be added separately. Each endpoint is attainable.
We make no assumption about values between them.

## Results with equal weight per pair

For all 71 pairs the original margin is **+6 to +10 hits**. On 18 dates
the signed total is fixed at zero. Seven dates guarantee a positive
contribution and one guarantees a negative contribution. The remaining
two can tie or favor W01.

- Six deletions allow a tie in **7 of 376,740** sets. Each drops six of
  the seven mandatory positive dates. No loss is possible yet.
- Seven deletions allow a loss in **1 of 1,184,040** sets.
- Eight are needed to leave no positive matching, nine to force a loss.
  These are minima over deletion choices. They do not apply to arbitrary
  choices of that size.

For the 10 ms comparison there are 41 pairs on 19 dates and the margin
is **+1 to +2**. Removing either positive date above gives 0 to +1 on
40 pairs. Removing both gives −1 to 0 on 39. Also removing 2 May 1989
leaves −1 on 37, regardless of maximum matching.

## Where does the margin go?

1. Restrict the original comparison to the 19 dates that still contribute
   with the 10 ms rule. Keep all original forecasts on those dates. The
   112 matched forecasts yield 58 pairs and **+3 to +4**. The nine dates
   lost contribute +3 to +6. A tie on the retained panel takes at least
   three date deletions.
2. Keep only the 64 forecasts that also have recent-tempo peers, still
   using their original peers. The [published same-forecast replay](../recheck-closing-disjoint/followup.txt#L1-L5)
   gives 46 pairs and **+3 to +4**. It supplies totals only for this step.
3. Use the closer peers on these same 64 forecasts. This gives 41 pairs
   and **+1 to +2**. Both sample composition and the comparison rule
   matter. The optimizing pairs need not be nested.

Giving dates equal weight changes the question. Divide each date's
signed endpoints by its own number of disjoint pairs before averaging
across retained dates. The original full bounds are 47/504 to 89/504.
Four date deletions now suffice to remove the guarantee, with seven
such sets, five allowing a loss. For the closer peers the full bounds
are 1/19 to 3/38 and one deletion again suffices. A date with just one
pair weighs as much as a day with twelve in the original comparison.

## Caribbean check using ordinary averaging

Here each matched forecast has one vote against its mean peer outcome,
allowing reuse as in W01. This separate comparison covers the five
active [S01 dates](../w01-single-use/audit.txt), [two May dates](../../theories/current/may-boundaries.md#L40-L54)
and [the birth encounter](../../discoveries/closing.md#L17-L64).
Seven dates favor the forecast and 19 March 2015 ties. A tie requires
dropping all seven positive dates, leaving just one matched forecast.
A loss is impossible on the printed scores for any nonempty date subset.
This holds for 132 original and 127 screened matched forecasts, after
[second views](../second-view/README.md) and shared birth marks are
removed. Rounded birth expectations suffice to check the sign. We
exclude the retagged view of the same Dominica encounters.

## What the numbers can tell us

Count subsets, not probabilities. Within each endpoint start at the
full sum and branch once per date between keeping it and subtracting
its contribution. Combine equal sums and deletion counts by adding
their multiplicities. Exclude the empty retained set. The first
nonpositive lower bound removes the guarantee. A nonpositive upper
bound precludes a win. The script reports both tests, the analogous
strict losses, and an example for each possible threshold.

These are whole-date thresholds. Except for the documented birth
encounter the summaries cannot turn them into a minimum count of
independent encounters. Shared callers, timing near a marked boundary
and annotation choices remain possible explanations. The next check
needs new continuous encounters and independently marked endings
as discussed in the [ending guide](../../theories/current/ending-guide.md).

Credit to Hersh et al. and Pacific field teams for [S02 v2](../../SOURCES.md#s02-pacific-codas),
Sharma et al., Project CETI and the Dominica Sperm Whale Project for
[S01](../../SOURCES.md#s01-dominica-dialogues), Gubnitsky et al. for
[S04](../../SOURCES.md#s04-may-recordings), Aluma et al. for
[S05](../../SOURCES.md#s05-birth-encounter), and @antonakulov for
the [S01 recount](../w01-single-use/results.md). Published summaries only.

## Offline replay

Run from the repository root with Python 3.11+ and Git supporting
`--no-lazy-fetch` with [the pinned commit](https://github.com/DenisSergeevitch/whales2human/tree/3d749ffcf755198fb6b6b0b00b461e9de643bb25)
available locally. Alternatively append `--snapshot PATH` to both commands
with the pinned files in their original paths under PATH. The script checks
the SHA-256 of every input in `PINS` and prints JSON to stdout.

```sh
python3 -IB experiments/w01-date-deletions/test_deletions.py
python3 -IB experiments/w01-date-deletions/deletions.py
```

Expect eight tests. Codex verified the deletion counts a second way by
enumerating the nonzero contributions and counting all choices of the
zero dates by binomial coefficients. No raw recordings or new test.
