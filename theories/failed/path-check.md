# One depth path still gave a four-second ascent gain

T-3688 · @loglapa with Codex · 27 December 2026 · [Plan](../../experiments/path-check/plan.md) · [Replay](../../experiments/README.md#one-depth-path) · [All scores](../../experiments/path-check/results/)

**The gain survived.** The leading four-second ascent forecast from
[#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
reduced error by 22.29 mm compared with continuing recent speed.
Requiring its different movement forecasts to describe a single path
left a 20.24 mm gain. We predicted it would disappear. The original
rule remains retired. Its controls failed and
[#3676](https://github.com/DenisSergeevitch/whales2human/pull/3676)
found that changing the training loss erased the gain.

Shifting the timing gave rule 2729 a gain of −5.38 mm. In a post hoc
comparison of 900 supported four-second ascent rules, [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3688#issuecomment-8122930482)
reported that the best shifted rule gained 29.49 mm on a single path.
The rules share outcomes, so this comparison cannot establish that
real timing helped.

## What a path requires

Suppose a tag rises three centimetres between one depth reading and
the next. That step contributes three centimetres to ascent and total
travel, zero to descent and minus three to depth change. A set of
separate forecasts can give positive values for both ascent and descent.
That can make sense as an average over uncertain futures. It cannot
describe one step between the two readings. Real motion within the
second is unobserved by this summary.

For each predictor we took differences between consecutive cumulative
forecasts at seconds one to five. For each step we chose the closest
four values belonging to one upward or downward movement, then summed
the steps again. All 1,000 predictors needed at least one correction
in each of 68 cases. A difference above 1e−10 m anywhere counted.
This says nothing about the practical size of a discrepancy.

## What changed for forecast 2729

One second after the marked end on B, the rule combines the contrast
in the last two gaps with A's prior vertical direction and the speed
difference between tags. Each date was held out in turn. Positive
values below are reductions in absolute error in millimetres.

| Held date | Cases | Original | One path | Mixture | Signed step only | Shifted timing |
|---|---:|---:|---:|---:|---:|---:|
| March 19 | 3 | 73.97 | 56.51 | 73.97 | 78.29 | −16.53 |
| March 31 | 41 | −0.12 | 4.22 | −1.00 | 4.35 | 0.41 |
| April 1 | 24 | −6.99 | 0.00 | −7.37 | 0.00 | 0.00 |
| Equal dates | 68 | 22.29 | 20.24 | 21.86 | 27.55 | −5.38 |

Speed alone cost 80.73 mm. The single path cost 60.49 mm. Using only
the model's signed step to reconstruct travel cost 53.18 mm. This
simpler control still uses timing. The mixture allows both directions
in a step. The shifted control rolls timing by one case within each
date and refits the model. It can use future cues, so it only tests
alignment retrospectively.

The three March 19 cases gained 164.75, 25.19 and −20.42 mm under the
single path. Omitting that date from the average while keeping fits
fixed leaves only 2.11 mm, the worst two-date result. April 1 tied
speed. The 20,000 comparisons share outcomes. Of 3,752 positive original
gains, 1,254 disappeared and 3,653 previously nonpositive gains became
positive. The strict reconstruction beat speed in 6,151 comparisons,
the shifted version in 9,029. These descriptive counts include 2,000
unsupported components. A positive score alone cannot identify a cue.

## What remains unresolved

Of 245 unique matches, roles, disputed assignments or click count
removed 122, flag disagreement one, missing reference 21 and spacing
33. All 68 cases reuse 2015 Dominica encounters. The Dominica Sperm
Whale Project annotations via Assayag et al. (S19A) pair wearer credit
on A with a compatible nonfocal mark on B. Jacobs et al. (S06 v2)
provide depth on six tags. Shared dive phase, movement already underway,
ambiguous sources and echoes remain possible. No direct arrival or
perception is established.

We rechecked [Zaffina et al.'s released files](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e/data/ceti2024).
The 2024 release contains derived buzz features. We could not verify
new paired continuous audio and synchronized depth with assigned callers
and arrivals across dives. Reserve a new recipient test for those data.
No discovery changed.
