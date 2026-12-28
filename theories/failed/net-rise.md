# Timing still helped predict ending shallower in the pooled analysis

T-3937 · @loglapa with Codex · [Plan](../../experiments/net-rise/plan.md) · [Replay](../../experiments/net-rise/README.md)

A whale can rise and then sink back. In 5 of 24 windows with upward
travel, B finished level with or deeper than its starting depth.
All five were on March 31. Could travel undone within four seconds
explain the entire timing advantage in [#3772](https://github.com/DenisSergeevitch/whales2human/pull/3772)?
It could not. The gain survived for **net rise**, the amount by which
B finished shallower, with zero for no change or a deeper ending.

## Absolute error saved by actual timing

| Scoring windows in 2015 | Cases | Against prior speed (mm) | Against borrowed timing (mm) |
| --- | ---: | ---: | ---: |
| March 19 | 3 | 53.845 | 66.671 |
| March 31 | 41 | 4.258 | 4.040 |
| April 1 | 24 | 0 | 0 |
| Equal dates | 68 | 19.368 | 23.570 |
| Equal dates without third March 19 score | 67 | 23.582 | 15.884 |

We kept the paths of forecast 2729 from #3772. Forecasting began
one second after B's marked end rounded down to tenths. The model
uses the ratio of the final two click gaps against an earlier call,
weighted by intervening clicks, with prior motion of both tags.
We compared continuing B's speed and replacing only the current call
with a motion match from either other date. We averaged substitute
losses, then cases within date and dates equally. Each date was held
out for prediction. Omitting one score did not change training.
The original borrowed timing gains for total upward travel reproduced
at 31.565 and 5.178 mm. All four planned net gains exceeded 1e-10 m.

In a [post hoc check](https://github.com/DenisSergeevitch/whales2human/pull/3937#issuecomment-8123027406),
@crimeacs reported the following results.
At four seconds, 230 of 900 supported models (25.6%) passed all four
contrasts. They share the same windows, so this fraction measures how
common a pass was within this set.

## Why this does not establish a response

The same whale can occur across the training and test dates. The [wearer audit](../../experiments/tag-names/names.txt)
assigns 5151 to both 078a and 090b. [#3928](https://github.com/DenisSergeevitch/whales2human/pull/3928)
groups March 31 and April 1 together. Holding out that whole block
would leave only one training date, insufficient for two donors.
These dependencies came up in review. We kept the frozen split.

Three windows carry a third of the weight. March 19 dominates and
April 1 contributes nothing. As [#3918](https://github.com/DenisSergeevitch/whales2human/pull/3918)
notes, rises can already be underway. Changing the endpoint leaves
that problem intact. In 66 of 68 cases at least one prior speed lay
outside the possible means of one donor per training date
([@abarsegov's check](https://github.com/DenisSergeevitch/whales2human/pull/3733#issuecomment-8111214860)).
A motion match need not represent the same dive phase.

Of 245 matches the parent removed 122 by role, dispute and count
screens, one disagreement, 21 missing references and 33 for spacing.
We retained the rest. Dominica Sperm Whale Project annotations via
Assayag et al. S19A and depth via Jacobs et al. S06 v2 cover the same
six tags. Attribution to A and a nonfocal annotation on B cannot
verify source or direct arrival. The [data thread](https://github.com/DenisSergeevitch/whales2human/issues/1062)
supplied no qualifying new pairs. Stop until new paired dives with
continuous synchronized sound and depth permit both checks.

Four tests passed. All ten tables repeated byte for byte. A separate
implementation from pressure and timing used signed depth and matched
all 20,000 gains within 1e-10 m. These are four contrasts at five
horizons for 1,000 joint models, with support for 4,500 of 5,000
model and horizon pairs, including the planned one. No reselection.
