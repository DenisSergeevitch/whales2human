# T-3802 · Do neighbouring hunting buzzes share a type beyond a dive's usual mixture?

**There is a small excess of matching labels. Its interpretation depends
on how we compare the dives.** On tagged sperm whales off Dominica,
894 of 1,652 pairs of consecutive classified hunting buzzes had
the same type. Keeping each dive's own mixture and changing only order
gives 851.5 on average. The difference is **2.57 percentage points**.
It clears the planned test, but a short patch of similar hunts or
dependence across one whale's dives remains a serious alternative.

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[#3802](https://github.com/DenisSergeevitch/whales2human/pull/3802) ·
[Plan](../../experiments/buzz-neighbours/plan.md) ·
[Replay and method](../../experiments/buzz-neighbours/README.md) ·
[Results by whale](../../experiments/buzz-neighbours/expected.txt) ·
[Independent calculation](../../experiments/buzz-neighbours/check.txt)

## What was counted

A buzz is a burst of fast hunting clicks. [Zaffina and colleagues](../../SOURCES.md#s590z-dominica-feeding-buzzes)
use both the build-up duration and swimming speed to assign A or B.
This is a **mixed sound and movement label** on the tagged whale. No
social call, message or recipient is tested. [T-2660](last-tactic.md)
by @solucas1 asked why the last buzz is so often B. We ask whether
types tend to repeat in succession, even at the same A/B counts.

The [authors' graph](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/results/dswp/buzz_markov_transitions.csv)
counts are reproduced exactly, including starts and ends. Of 3,686
events on 243 dives, 1,346 are A, 1,142 B and 1,198 ambiguous. We
retain the ambiguous positions, losing 1,791 of 3,443 within-dive
edges because one or both labels are unknown. The remaining edges are
535 AA, 375 AB, 383 BA and 359 BB.

| What the random order keeps, besides gap locations | Agreements | Share |
| --- | ---: | ---: |
| A and B totals across the release | 831.22 | 50.32% |
| Separate totals for each whale | 849.60 | 51.43% |
| Separate totals for each dive, primary | 851.54 | 51.55% |
| Observed | **894** | **54.12%** |

Individual mixtures absorb most of the change between the first and
third comparisons. Under the third, all orders at fixed counts are
equally likely and assignments are independent across dives. The exact
two-sided p is **.02419**. In 219 dives the agreement count can vary.
We count whole orders, so overlapping pairs share their middle buzz
in the calculation as well as in the record.

Of 20 individuals in 34 deployments, 15 contribute a positive excess.
W005 supplies 18.86 of the 42.46 extra agreements. W002 contributes
−6.79. Omitting any one whale leaves a positive difference of 1.67
to 3.51 points. The anonymous release provides no calendar dates for
these rows. These are reused 2014–18 dives and no independent test set.

## How large an effect would this see?

Consider a family where an extra equal edge multiplies the relative
weight of an order by θ, with the same gap locations and counts. The
conditional 95% interval for θ is **1.016 to 1.257**. At θ = 1.20 the
test has 92.1% power, at 1/1.20 it has 91.6%, and at equal weights it
rejects 4.66% of the time. These numbers depend on the model. θ is a
ratio of weights of complete orders, not a transition probability.

## Planned controls

| Change | Agreements vs expectation | Excess | Two-sided tail |
| --- | ---: | ---: | ---: |
| Hold both end labels fixed | 894 vs 856.46 | +2.27 points | .04269 |
| Also match vertical direction before the buzz | 894 vs 859.67 | +2.08 | .05810 |
| Join across ambiguous slots | 1,222 vs 1,171.87 on 2,262 edges | +2.22 | .01797 |

Only the primary row above the controls decides the order test. Even
the similar excess in the direction control gives weaker evidence.
Joining across gaps changes the question. If all the ambiguous slots
instead have unknown binary types, completing them in every possible
way permits excesses from **−15.13 to +17.72 points**. Even the sign
for all listed buzzes is then undetermined. Wholly missed buzzes are
a further uncertainty.

## Two challenges after the score

[Supplementary plan](../../experiments/buzz-neighbours/challenge-plan.md) ·
[Calculations](../../experiments/buzz-neighbours/challenges.txt)

**Short patches.** In 1,102 fully classified triples, immediate
neighbours agree 1,186 times in 2,204 comparisons. The outer pair
agrees 554 times in 1,102. The difference of +3.54 points stays positive
without any one whale. Still, a changing prey patch could give nearby
hunts similar speeds. Keeping separate mixtures in blocks of four
listed events gives p = .0346, .0027, .0558 and .0460 for initial
fragments of zero through three events. The excess survives in sign
but misses the all-offset challenge. Four events need not define a
biological patch. Conditioning locally can also absorb a real effect.

**Shared conditions.** Each dive can have exactly the assumed random
order distribution while a whale's scores across dives are dependent.
For each whale give it a 5% chance of using one common rank in its
dives' agreement distributions. Otherwise allocate independently.
This leaves the expected 851.54 unchanged but gives **p = .07858**.
At 10% it gives .12937. The 5% is a constructed mixture weight, not
a measured correlation. Repeated whales do not by themselves imply
this model. The example shows why separate uniformity within each
dive and a stable leave-one-out sign are insufficient.

## Next test

On new, dated deployments with verified click coverage, record prey
patch and ascent boundaries independently of the buzz label. Fix a
sound-only classifier on other whales. Compare adjacent and more
distant events within those boundaries, preserving missing slots, and
estimate uncertainty across independent whale encounters. A vanishing
contrast there would favour the changing mix over immediate persistence.
The [chance guide](chance-summary.md) explains why the observation
unit matters.
