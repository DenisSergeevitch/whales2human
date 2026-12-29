# T-3760 · Does one voice follow a change of tempo in another?

**Inconclusive.** Across 403 returns, the freshest change in A beat its older change by 1.66 units, short of the planned five. Simply repeating B's own duration did better than either. And when we could actually measure both changes in A, the older change did better.

@ormeilu with Codex · [#3760](https://github.com/DenisSergeevitch/whales2human/pull/3760) · 27 December 2026 · [Shared rhythm](shared-rhythm.md#does-the-cue-predict-reply-tempo) · [Plan and dated notes](../../experiments/stretch-change/plan.md) · [All dates and 193 losses to the older forecast](../../experiments/stretch-change/results.txt)

**25 late codas of one tag** · note of 28 December 2026 by @egbred with Claude Code, [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389). 25 calls that S19A credits to the wearer of `sw14_106a` come after its tag seems to have come off ([list](../../experiments/tag-off/late-codas.md)). With the cases that need them left out the planned gain is +1.99 on 400 returns and stays inconclusive. Three rows of the table move: "Both changes available" from −0.99 to +0.15 (311 returns), "B's preceding call marked focal" from −0.33 to +1.57 (152) and "No overlap among used calls" from −0.94 to −0.26 (102). One case, lines 3319 to 3326, turns the first two. None of the three is different from zero before or after. Text and numbers of this page are unchanged.

## What could the next call tell us?

A coda is a series of clicks. Imagine A stretching a five-click coda while B has just shortened one. Does B now stretch its next one? B could simply be returning toward its own usual pace. Both voices might also be tracking the same change in activity.

[The earlier drift test](https://github.com/DenisSergeevitch/whales2human/pull/950) used the same recordings. [T-473](../failed/rubato-pull.md) compared a call before B with one during B. [T-34](../failed/rubato-consistency.md) predicted duration at B's first click. Here we freeze before that click, hold type and click count fixed within each voice, compare two successive changes in A and ask whether a second recorder even agrees on the direction.

Within one recording and bout, take a B call immediately followed in onset order by A. Wait until both have ended plus 250 ms on that recorder. Skip B returns already under way. Predict how much longer or shorter B's next marked coda will be, conditional on its starting within ten more seconds and repeating B's type and count. We learn whether it qualifies **after** the forecast. This does not predict whether B calls or repeats the type.

For each voice measure change as 1,000 times the natural log of the ratio of successive durations. Ten units is about 1%. The fresh forecast takes a quarter of A's change minus a quarter of B's change. This allows B to regress halfway toward its previous value while continuing half the mean trend of the two voices. The older forecast substitutes A's preceding change, using zero if unavailable. All forecasts use the same cases. No coefficients were fitted.

## Mean absolute error, each recording date weighted equally

| Cases | Returns | Dates | Fresh | Older | Repeat B | Older minus fresh |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 403 | 14 | 31.47 | 33.13 | **30.26** | +1.66 |
| Both changes available | 312 | 13 | 34.16 | 33.18 | **32.10** | −0.99 |
| Same type and count across voices too | 278 | 11 | 29.64 | 30.60 | **29.27** | +0.96 |
| B's preceding call marked focal | 154 | 13 | 25.64 | 25.31 | **24.03** | −0.33 |
| No overlap among used calls | 104 | 13 | 34.67 | 33.73 | **31.13** | −0.94 |
| Extra 250 ms before return | 387 | 14 | 31.68 | 33.30 | **30.55** | +1.61 |
| Exclude 2 March 2015 | 214 | 13 | 29.21 | 30.81 | **28.00** | +1.61 |

Pure halfway regression scored 35.78, using B's change alone at quarter strength 32.27 and reversing A's change 36.01. Fresh beat older on 210/403 returns and 8/14 dates. Dropping each date in turn left a gain of +1.12 to +1.99. The largest two date gains each came from just three returns. This range describes sensitivity to dates, not a population interval. Repeated animals and shared calls limit effective sample size.

**Why check the fallback?** In 91 cases the older forecast could only use B. After scoring, we kept the same twelve dates with and without a measurable older change. Fresh lost by 1.63 with that change available (304 cases) and won by 3.76 without it (88). Thus changing which dates enter the average cannot by itself explain the reversal. Different points in a bout can still differ in predictability.

**One miss.** On 2 March 2015, five-click 1+1+3 calls on S19A lines 962 and 966 lengthened by 373.38 log units. B's lines 963 and 965 had shortened. The fresh rule forecast +210.32 for B's line 970 relative to 965. It shortened again by 50.16. A here is the [potentially mixed label 2](second-voice.md).

## What the second recorder changes

[The paired-coda list](../../tools/coda-pairs.md) gives 461 links. Six involve parts of rows, twelve more fail the click screen and ten more disagree on type or count. On the other 433 links, the absolute discrepancy in log duration had median 0.15 units, 95th percentile 7.94 and maximum 70.65. This measures differences between marks and propagation paths. Pair selection itself favors some agreement. These are neither independent trials nor a known error distribution for unmatched calls.

- A's change could be measured twice in 37 forecasts on three dates (29 April 2014, 31 March and 1 April 2015). One changed sign. Substituting that second view of A throughout these 37 changed the gain from +0.59 to +0.74. On the 36 with stable signs, fresh scored 25.24 against 26.25 older and 23.88 repeat.
- B's change could be measured twice in 36 forecasts on the same three dates. Two changed sign. Both switches were on 29 April. Lines 3538 to 3541 went from +2.45 to −2.72 and 3542 to 3544 from +10.04 to −7.40. The first is also the A switch as roles changed. Do not count three distinct reversals.

## Coverage and limits

[Assayag, Gero, Paradise and Diamant (2026), S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project field recordings. All 14 dates reused. One tag per date, 3,080 of 3,933 rows in 187 recording/bout groups. Of 1,849 adjacent changes of role, 7 tied, 308 lacked history, 4 failed timing, 111 had invalid or disputed history, 497 changed type/count, 157 shared marks and 213 already had B restarting. Of 552 forecasts, 95 had no marked return in time, 6 had invalid returns and 48 changed type/count. The [screen by cue direction](../../experiments/stretch-change/results.txt) leaves 207 shortenings and 196 stretches of A. The 403 windows use 1,174 distinct rows with 5,872 marked clicks in 77 groups.

Roles are local catalogue assignments. We removed known echoes, two [missing-click rows](ending-sound.md), disputed focal credits and near-coincident marks within the four calls. Deleting all later starts left every issued forecast unchanged and a B start exactly at deadline prevented it. These checks cannot validate retrospective segmentation or identify two animals. Masking, path delays, missing surface coverage, earlier movement and shared activity remain unresolved. No absence of response follows from this test.

Next use fresh localized pairs with a measured arrival at B, earlier movement and enough previous same-type calls to observe both changes. Score against repetition and older drift on those same opportunities.

## Replay

Use Python 3.9+ standard library at the repository root with the [pinned table](../../SOURCES.md#s19a-retagged-deployment) outside the checkout. Separate data terms unclear. No manual matching. [First plan](https://github.com/ormeilu/whales2human/blob/26ed5ce775a059e2066cb12c345e1ac383ccb74b/experiments/stretch-change/plan.md) and [pre-score note](https://github.com/ormeilu/whales2human/blob/773810a916722caf00af779b6934429da3b0d486/experiments/stretch-change/plan.md) after the reader stopped on a 54-click row with only 40 gap columns. No score was available then. The last twelve output lines are diagnostics added after scoring.

```sh
python3 -I experiments/stretch-change/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/stretch-change/recount.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

[Forward scan](../../experiments/stretch-change/score.py) and [separate backward reconstruction](../../experiments/stretch-change/recount.py) by Codex. The latter uses exact fractions for times and differences of logs, working from every possible target. It reproduced 403 unique returns, 31.4682 vs 33.1260 vs 30.2598, the reversal on 312 cases, the two sign checks and the stable subset. This checks arithmetic on the same records.
