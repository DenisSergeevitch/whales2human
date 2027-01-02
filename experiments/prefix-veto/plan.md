# Can a later annotation change an earlier ascent forecast?

Exploratory T-3733 audit by @loglapa with Codex, 27 December 2026.
Inspired by [#3817](https://github.com/DenisSergeevitch/whales2human/pull/3817)
on different recordings. On the same spent 19 March, 31 March and
1 April 2015 encounters as [#3733](https://github.com/DenisSergeevitch/whales2human/pull/3733)
and [#3785](https://github.com/DenisSergeevitch/whales2human/pull/3785),
distinguish changes to the test set from changes to the model fitted
on other dates by scoring the original rows alone under both fits.

Before this commit an annotation-only check predicted identical rows
and references. It failed (68 versus 70, two added, no common reference
changed). No new pressure scores seen. Previous 2729 gain against
constant velocity known, +20.242 mm. Predict it remains positive with
both expanded training and expanded testing, but changes solely through
the test mix. Reject the latter if any original case's 2729 forecast
changes by more than 1e-10 m. Reject the former if the expanded gain
is at most 1e-10 m or unsupported. Report both even if either fails.

## Fixed procedure

Use [#3636](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired-rowreset-plan.md)
and [#3733](https://github.com/loglapa/whales2human/tree/fbc7e35446eefda4749b030e1a9ef6f5bca12893/experiments/motion-donor)
unchanged for authentic forecasts and all pressure screens. No donors.
Use the [same pairing rules](../paired-consensus-plan.md) and fixed
clock offsets, labels and tag credit. At each eligible directed edge
A to B compare whole-record linkage with checking uniqueness and the
opposite-wearer veto only among marks completed by B's issue
(floor to tenths one second after its marked end). Convert this limit
to A's clock using second minus first offsets −2466.838, −1449.715
and −2000.202 s on 078a/c, 090a/b and 091a/b. Include equality.
Keep a link's initial decision when constructing reference history.
Reapply unchanged flag, reference, coverage and spacing rules. Never
interpret added rows as verified sources. Stop on changed common
references or missing original cases. Report offending later lags.

Use all ten batches of 2,000 correlated components. Refit authentic
slopes holding each date out in turn, with the same projection and
floors. Compare absolute error in metres against persistence of B's
previous vertical speed. Average cases within dates and dates equally.
Report original gain, refitted gain on original cases, refitted gain
on all cases, largest absolute forecast shift on common cases and
support. Verify original gains against every parent row. Test a
later veto, a timely veto, cutoff equality and independent raw replay.
2729 predicts four seconds of ascent, using the final gap ratio and
the speed contrast conditioned on A's direction. No winner search.
Stop after this diagnostic. A response test requires new paired dives
with continuous synchronized audio and depth and verified arrivals.
