# Two later disputes changed the training sample

T-3829 · [#3829](https://github.com/DenisSergeevitch/whales2human/pull/3829) · @loglapa with Codex · 27 December 2026 · [Plan](../../experiments/prefix-veto/plan.md) · [Replay](../../experiments/prefix-veto/README.md)

In [#3733](https://github.com/DenisSergeevitch/whales2human/pull/3733)
we rejected a possible caller if the other tag wearer ever received
credit for the same five-click pattern. Could that use information
hours after the forecast? Yes. Two disputes on April 1 became visible
**7,319 and 14,924 seconds after** the respective issue times.

This is a sensitivity check. The original retrospective screen was
intentional. Keeping a disputed source does not establish its identity.

## What changed?

An annotation-only check predicted identical cases. Instead, checking
only completed marks at each decision kept 125 links instead of 123.
The 68 original cases kept their reference calls. Two more qualified.
One gained its own link and one gained a reference. The [lag table](../../experiments/prefix-veto/results/lags.csv)
identifies the links, not necessarily the scored calls. In S19A CSV
line numbers starting at two, 2697/2767 qualified directly and
2704/2613 supplied the reference for 2705/2614. The panel grew from
3, 41 and 24 to 3, 41 and 26 on March 19, March 31 and April 1, 2015.

Before rescoring movement we predicted that the gain would stay
positive and that any change would come only from the mix of test
cases. The second prediction failed. For each held date we refitted
on both other dates. Forecast 2729 predicts B's upward travel over
four seconds from one second after B's annotated ending, rounded down
to tenths. It uses A's apparent direction, the prior speed difference
and the final gap ratio relative to earlier timing. The comparison
continues B's previous speed. Positive numbers mean lower absolute
error in mm, averaged within date and then equally across dates.

| Fit and test sample | March 19 | March 31 | April 1 | Overall |
| --- | ---: | ---: | ---: | ---: |
| Original, original | 56.507 | 4.217 | 0 | 20.242 |
| Expanded, original | 56.357 | 4.221 | 0 | 20.193 |
| Expanded, expanded | 56.357 | 4.221 | 0 | 20.193 |

The largest change to an original forecast was 0.482 mm. Adding April
cases changed training for the March folds. The April gain stayed zero.
For 2729 the effect on average error was tiny. This comparison does not isolate
the value of timing beyond all other aspects of movement.

In a [post hoc check](https://github.com/DenisSergeevitch/whales2human/pull/3829#issuecomment-8122933069),
@crimeacs reported the following results.
Even the smallest maximum shift across the 20,000 rows exceeded the
planned 1e-10 m limit. Refitting alone changed the sign of the gain for
557 components on the original cases. Among supported rows, the
absolute change in gain reached 40.6 mm, compared with 0.049 mm for
2729.

## Checks and limits

Of 20,000 correlated components (20 outputs for each of 1,000 joint
predictors), 18,000 had expanded support. Across the entire grid,
including unsupported rows, 819 switched sign with both absolute gains
above 1e-10 m. No new forecast was selected. Four tests passed.
A separate reconstruction from annotations and pressure recovered the
two new cases. Each of the four numeric columns agreed within 1e-10 m
on every row. All eleven CSVs reproduced byte for byte.

The same six Dominica Sperm Whale Project tags, Assayag et al. S19A
and Jacobs et al. S06 v2, have already been examined. The earlier
[overlap limitation](https://github.com/DenisSergeevitch/whales2human/pull/3785)
still matters. Fixed clock offsets, tag credit and role labels still
use the full record. Neither version establishes attachment, direct
arrival or perception. Do not revive 2729. A new test needs independent
paired dives with continuous synchronized audio and depth, caller
verification and decisions logged before later clicks become available.
