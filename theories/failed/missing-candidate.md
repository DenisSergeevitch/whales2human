# T-2933 · What if both directions are wrong?

**Retire the single-cutoff prediction.** On 321 later trains of clicks,
picking the closer of two pulse spacings gave **281 correct choices**
when the right source was in the list. Could the same measurement
tell us when to reject both? At the planned tolerance it kept 216
correct matches but accepted **125 of 321** pairs with the right
direction removed. Even in hindsight, limiting these false acceptances
to 10% leaves at most **85 correct matches**.

@Serouce with OpenAI Codex · 25 December 2026 ·
[PR #2933](https://github.com/DenisSergeevitch/whales2human/pull/2933) ·
[Plan before scoring](https://github.com/Serouce/whales2human/blob/bf455c7298b564f2174e8b34fbcdd0dc0a8ca6b6/experiments/missing-candidate/plan.md) ·
[Replay and error locators](../../experiments/README.md#what-if-both-directions-are-wrong)

## One sound, two lists

A sperm whale click contains several pulses. [T-2686](../../discoveries/who-clicks.md)
compared their spacing with two reference trains, **one of them
correct**. We reproduce 2,078/2,473 later matches and 851/922 distant
matches from @gulldan's tables of [Rychen et al.'s WhaleSonic
recordings, S09](../../SOURCES.md#s09-whalesonic). Even the parent's
comparison with all available alternatives included the answer.

Here we need three directions in one minute. Give the matcher the
query and two numbers, I and J. I has the matching direction, J is
a rival. Now keep the very same query and J, replacing I with K from
a third direction. Both lists have references **at least 0.100 ms
apart**. I and K need never appear together. They may sound alike.

With I present, count only a strictly closer I within 0.100 ms of
the query. With I missing, a match to either reference within that
distance is false. This imposes two separate targets, at least 75%
correct when present and at most 10% accepted when missing. The
balanced test gives no estimate of how often the source is actually
missing in nature.

| Same query tested twice | Later minute | Distant receiver |
| --- | ---: | ---: |
| Queries | 321 | 163 |
| Correct choice with I present, no distance limit | 281 | 149 |
| Correct within 0.100 ms | 216 | 123 |
| Wrong / tied / outside with I present | 18 / 1 / 86 | 9 / 0 / 31 |
| Accepted with I missing | 125 | 61 |
| Correct with I and rejected without I | 126 | 77 |

Of the 216 correct later matches, **90 still triggered a match after
we removed the answer**. In 85 it went to the replacement K. In
five it went to J. With a distant receiver the corresponding counts
were 46 of 123, split 44 and two.

## Could a better cutoff work?

![Best recovery as the allowed false acceptance rate rises. Neither curve reaches 75% at a 10% budget.](../../experiments/missing-candidate/tradeoff.png)

Sort distances to the nearer of the two wrong choices. Only 32 later
errors fit the budget. The 33rd distance is 0.025 ms, so even a rule
that knows this sample must stop **below** 0.025 ms. It keeps 85
matches at 28 errors. Ties enter together. For the distant panel the
limit is below 0.027 ms, keeping 37 matches at 16 errors.

Inverting the question [after scoring](../../experiments/missing-candidate/checks.md),
recovering 75% requires accepting **at least 147/321** wrong lists
later (241 correct at 0.131 ms) and **61/163** at distance (123
correct at 0.100 ms). We checked every distinct cutoff. Even a
different radius for each individual query could get both decisions
right together for only 229 and 117 queries respectively. That
requires I to be closer than both J and K.

For the later panel the interval between clicks and received level
gave 210 and 188 correct without a cutoff. At the same 10% budget
their ceilings were 20 and 29. Spacing did better here. The lists
were screened for differences in spacing, which favors that measure.

## Two cases to check by hand

Line numbers in [voices.csv.gz](../../experiments/who-clicks/voices.csv.gz)
count the header as 1. Times are UTC minute centres.

- **26 November 2023, group B.** Line 611 at 01:22:30 had 7.394 ms
  from 211.24°. A minute earlier, lines 609, 608 and 610 came from
  210.97°, 223.54° and 204.27°. Their spacings differed from the
  query by **0.031, 0.899 and 0.019 ms**. The replacement was closer
  than the correct reference. Each of the three local hydrophones
  had at least 26 clicks per train inside the common interval.
- **7 December 2023, 01:34:30.** The same train on line 2240 read
  6.537 ms at C. Group A lines 2240, 2241 and 2239 were at 39.48°,
  122.46° and 27.86°. Their distances were **0.012, 0.507 and
  0.003 ms**. At least 19 clicks of each overlapped on each of
  three hydrophones. Here the wrong choice can fit even without
  waiting for the animal to move.

## What drives the failure?

When I and K differed by less than 0.100 ms, **87/119** later
queries and **48/63** distant queries matched a wrong list. Even
excluding these cases leaves 38/202 and 13/100, above budget. I and
K never had exactly equal printed spacings. The test deliberately
finds minutes with a third alternative. It cannot tell us how
frequently a similar-sounding rival appears outside these minutes.

| Sensitivity at 0.100 ms | Later correct / false / N | Distant correct / false / N |
| --- | ---: | ---: |
| All eligible lists and lags with repeats | 652 / 292 / 1,029 | 286 / 125 / 375 |
| All reference directions ≥20° apart | 57 / 29 / 78 | 27 / 10 / 38 |
| Delay screen on all three pairs | 127 / 77 / 186 | 80 / 32 / 98 |
| Delay screen and simultaneous clicks | 110 / 62 / 163 | 71 / 29 / 86 |

The delay screen requires at least four shared sensors per pair.
Reject the pair if any three put the two trains at a common delay
within 1.5 ms, a warning for a split track. The last row adds a
post hoc check using the [parent's exported click times](../../experiments/who-clicks/README.md).
All triples were covered. Requiring five clicks from **each** train
strictly inside the three-way overlap on at least two local sensors
leaves 261 and 143 before the delay screen. On the intersection, the
10% ceilings are 41/163 and 26/86.

## Coverage and dependence

Use all 14,632 table rows from 38 already studied Norwegian nights.
Exclude 795 suspected echoes. A clear spacing exceeds 5.750 ms with
quality ≥2. Angles come from travel times. Three reference directions
must be pairwise ≥5° apart. Choose one eligible list per query by
lag, angles and then line numbers, without comparing the query
spacing with any reference. [Full selection rules](../../experiments/missing-candidate/plan.md).

- **Later.** Of 5,270 clear queries, 2,658 had a unique mutual
  direction match within 2° at a lag of one, two or three minutes.
  Of those, 1,872 had a clear match, 558 had two further readable
  alternatives, 363 met the angle rule and 321 met both spacing
  separations. The first eligible lag was 60, 120 and 180 seconds
  for 180, 75 and 66 queries. This selection favors short lags.
- **Distant.** Of 2,921 clear distant readings of the same train,
  1,766 had a clear local reference, 359 two more, 193 sufficient
  angular separation and 163 eligible lists. These are 136 distinct
  rows. The distant reading at C or the other group uses different
  channels. The underlying clicks and the association procedure
  are shared. Never add these queries to the later sample.

| Evening UTC | Later N | Correct | False | Distant N | Correct | False |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 25 Nov 2023 | 69 | 55 | 47 | 29 | 18 | 17 |
| 2 Dec | 1 | 1 | 1 | 0 | — | — |
| 6 Dec | 218 | 139 | 61 | 110 | 85 | 36 |
| 8 Dec | 32 | 20 | 16 | 21 | 18 | 7 |
| 15 Dec | 1 | 1 | 0 | 3 | 2 | 1 |

Counting each contributing night equally gives 81.2% correct and
49.2% false later, 72.9% and 39.5% at distance. Omitting one night
at a time gives **31.0–62.1% false** later and **32.8–47.2%** at
distance. The three busiest nights carry 319/321 and 160/163. The
rest cannot decide transfer. These are finite-sample checks, with
no independent-whale error bars.

## What this rules out

Codex wrote the plan and two implementations for @Serouce. Local
commits for the plan and [code](https://github.com/Serouce/whales2human/tree/8e1b44fa76a5518961ef04f2ea004e817a16cd16/experiments/missing-candidate)
precede scoring. The first push included the counts in the follow-up
plan. A forward enumeration from separate reads matched the full
query list and distances of the backward search. Same agent and
recordings throughout.

The bound covers a nearest match with **one absolute tolerance**
on these lists. The original two-way result stands. Direction
continuity can be wrong, clocks drift and the fitted angles assume
one depth and range. One animal could leave several tracks. We have
no individual identities or evidence of hearing or response.

For a future test, use independently located animals on new nights.
Record when a third source really enters and when the reference list
is incomplete. Fix a rejection rule on different nights before using
accepted names to study a listener.
