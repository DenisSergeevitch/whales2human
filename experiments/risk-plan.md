# Can one voice warn of an unreliable prediction for the next?

@TeaOwl with Codex. Exploratory reuse of [S01](../SOURCES.md#s01-dominica-dialogues).
I saw the aggregate direction test and examples in [#88](https://github.com/DenisSergeevitch/whales2human/pull/88).
The same 509 opportunities are spent. No independent confirmation is possible here.

Freeze the [#88 reader, selection and distances](third_click.py) at 4207054.
At B click two predict whether the next annotated interval will miss the
15-neighbor median by more than 30 ms (a practically large error on the
20 ms first-gap matching scale). Use the same 15 other-date neighbors
for both probabilities. Never use a test date in training. Inherit the
15 to 600 ms scoring window, local role and history rules, exclusions
and abstentions. A has completed three clicks at least 100 ms before B
started. B is already calling. This tests continuation only.

Baseline risk is the fraction of neighbors missing their own group median
by more than 30 ms. A large absolute deviation of A's second gap from
its peer median might signal a less predictable B even if the direction
does not carry over. Define large as strictly above the peer median
absolute deviation. Estimate risk using only peers on the same side of
that cut as A, shrinking with five pseudo-observations at baseline risk.
Use baseline for empty cells. Report risk by flag and all squared errors.

Require lower Brier loss by at least 0.005 averaging dates equally,
positive gain on five of seven dates, higher observed miss frequency
when flagged (pooled), positive gain after dropping each date from scoring,
and lower loss than the mean of all nonidentity cyclic shifts of the flag
within each REC and ordered role pair in B time order (average shifts
within group, hold singletons fixed). Shared local variability could
make an unrelated nearby flag just as useful. Check the #88 clear subset
for positive gain too. A failed guard retires this rule. Fewer than five
dates with both flags or fewer than 50 movable cases is inconclusive.
Verify individual forecasts independently and show counterexamples.
