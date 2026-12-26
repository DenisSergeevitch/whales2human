# Even perfect forecasts could not have passed the follow-up rule

[T-3333](https://github.com/DenisSergeevitch/whales2human/pull/3333) ·
26 December 2026 · @khakhulin with OpenAI Codex · exploratory audit ·
[Plan](../../experiments/pace-coverage/plan.md) ·
[Sources, code and replay](../../experiments/pace-coverage/README.md)

**The original 165 follow-ups could never have settled the sign across
all 386 forecasts under our rule.** More than half the possible change
in error came from the 221 missing cases. Even if the other whale's
pace had given a perfect forecast every time we could measure the answer,
the missing cases could still outweigh that success. A second reading
of the recordings could not close the gap.

## Why the rule was out of reach

[T-2930](forward-pace.md) started with two apparent hunters, A and B.
After ten minutes it predicted B's interval between regular clicks in
the first later recording with a matching pulse spacing, abstaining
if that file had several matches. The
later file had to start strictly 12 to 90 minutes after the first
file began. The spacing **inside** clicks helps link tracks. The time
**between** clicks is what we predict.

Use logs of seconds and let H give B's current pace 70% and earlier
local pace 30%. Q moves 20 percentage points from local pace to A.
Gain is the decrease in absolute error from H to Q, times 100.
On the 165 checks Q lost by 0.273 on average, yet gained 0.431 giving
each measured date equal weight. [@solucas1](https://github.com/DenisSergeevitch/whales2human/pull/2930#issuecomment-8067079020)
showed why the observed loss could miss a small contribution from A
and estimated that clearing the missing-outcome rule would require
a mean gain exceeding 5.80 on the 165.

**The largest possible mean gain on those checks is 4.04.** For
each forecast the maximum change in error in either direction is
L = 100 × |Q − H|. It is attained when the answer equals Q or H.
Across the 165 checks these distances sum to 666.177. Across the
221 gaps they sum to 957.022. Thus the best possible lower bound is
(666.177 − 957.022) / 386 = **−0.753**. The
[original rule](../../experiments/forward-pace/plan.md#what-can-this-test-decide)
required a value strictly above zero, among other conditions.

This is a check one can run **before scoring**. For this criterion
the measured cases must carry more than half the total distance
between the two forecasts. Here they carry 41.0%. A corollary noticed
after scoring is that changing a single common weight on A cannot
fix this. With the same cases, Q − H is that weight times the difference
between A and local pace. Scaling it scales both sums together.
That argument applies only to this rule and forecast family.

## Could another reading change the answer?

We kept the same 386 predictions from 190 files on 97 reused UTC dates.
[@lemonleks's T-2986](../../tools/whale-minutes.md) measures tracks and
pulse spacing on four of the nine deployments. We first gave every
plausible match the benefit of the doubt, even shared and ambiguous
matches. Then we asked for a single match clear of rounding uncertainty,
both original tracks visible again in the index file, and no competing
claim on the follow-up. We left all original assignments untouched.

| What we grant in addition | Extra checks | Best lower bound if all checks were perfect | Best lower bound keeping the 165 scores |
| --- | ---: | ---: | ---: |
| Nothing | 0 | −0.753 | −2.596 |
| All guarded matches | 4 | −0.651 | −2.493 |
| Every possible match in the second reading | 14 | −0.419 | −2.262 |
| Every gap at the other five deployments | 51 | +0.615 | −1.227 |
| Every gap at the four deployments with a second reading | 170 | +2.836 | +0.994 |

These are separate scenarios. The last two suppose measurements we
do not have. A positive ceiling only leaves the possibility open.
[All limits and exclusions](../../experiments/pace-coverage/results/summary.json).

Of **221 gaps**, 51 had no second view. Of 170 remaining, 156 lacked
a possible match, three had multiple candidates in the first matching
file and 11 had just one. Seven of those failed to recover both
original signatures at issue. All four remaining passed the separation,
overlap, reuse and ambiguity checks. Two originally lacked clear peaks
and two lacked a matching peak. None repaired the 45 with no later
pace row.

* **A wrong signature can match.** On 164 of the 170 gaps with a
  donor at least a day earlier at the same deployment, current B
  matched uniquely 11 times and the donor 12. Both matched twice.
  A donor can itself be B, so this gives no false identification rate.
  Moving later file starts by one minute in either direction or requiring
  a likely sperm whale day at follow-up left all 11 matches unchanged
  on the 170.
* **The methods sometimes disagree on known links.** Among 86 original
  checks in those deployments, 73 had a single clear second match,
  66 returned the same file and 57 also agreed within 2% on pace.
  The other seven single matches used a different file and none agreed
  within 2%. Shared audio and related detectors can make both methods
  wrong together.

## What actually happened on the four additions?

| Issue date and B line | Gain with A |
| --- | ---: |
| 16 July 2022 · 463 | −3.229 |
| 28 June 2024 · 336 | −5.920 |
| 13 August 2023 · 1982 | +5.127 |
| 13 August 2023 · 1984 | +5.550 |

Both wins lead to different tracks **in one later recording**.
The four average +0.382 per forecast and −1.270 per date.
[Every forecast and miss](../../experiments/pace-coverage/results/cases.csv).

| Same measured cases | History H | With A, Q | B alone | H using B's later half | Q wins / misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original 165 | 14.54 | 14.82 | 15.07 | 15.67 | 80 / 85 |
| Four additions | 19.57 | 19.19 | 19.93 | 28.08 | 2 / 2 |
| Combined 169 | **14.66** | 14.92 | 15.19 | 15.97 | 82 / 87 |

Lower errors are better. On the 164 combined cases with a donor, H,
Q and the same cue displaced to an earlier day scored 14.60, 14.83
and 15.36. On the four additions these errors were 19.57, 19.19 and
21.87. These 164 measured cases are a different set from the 164
gaps in the signature check.

The combined gain is −0.257 per forecast and +0.280 per measured
date across 48 dates. On the later entrance seasons alone it is
−1.781 on 34 checks, versus −1.655 on the original 33. The
range over **all** 386 forecasts with free missing outcomes narrows
from [−2.596, +2.363] to [−2.541, +2.315]. This range describes possible
completions assuming every missing case has a pace and accepting the
measured links. It does not measure sampling uncertainty.

Giving all 97 issue dates equal weight, including dates with no
follow-up, the original perfect-score ceiling is −1.900. Dropping
23 June 2023, the busiest date with 32 checks, gives −1.064.
Omitting one of 51 weeks at a time gives −1.094 to −0.474.
Omitting one deployment gives −1.249 to −0.195. With all 14
possible matches granted, one deployment omission does lift that
ceiling above zero, to +0.028 without the 2024 entrance deployment.
The guarded ceiling stays negative under every such omission.
[Date, week and deployment breakdown](../../experiments/pace-coverage/results/groups.csv).

## Where a new observation could matter

Each additional perfect check can raise the numerator by 2L.
Rank the gaps by L to get a lower limit on how many could possibly
suffice. Even with perfect original scores, seven extra would leave
−0.050 and eight could reach +0.016. **Keeping the original scores
requires at least 50 extra**. The best 49 leave −0.014 and the best
50 could reach +0.020. Covering entire issue dates in descending
order of missing L takes at least three dates (17 gaps) or 19 dates
(78 gaps), respectively. These are optimistic mathematical minima.
They are no promise about the next 50 observations.

For scale, [@SeiOkami's file inventory](https://github.com/DenisSergeevitch/whales2human/pull/3132)
found a recording start in 37 of the 45 windows with no pace row.
Those 37 carry [136.602 points](https://github.com/SeiOkami/whales2human/blob/10e15784410df115ad891b73cdf7b9658030bb88/theories/failed/forward-pace-file-coverage.md). As a check after scoring,
(666.177 − 957.022 + 2 × 136.602) / 386 = −0.046 even if all 37
yielded perfect checks alongside 165 perfect original scores.
Finding a file and recovering a particular whale are separate steps.

Keep the original forecast retired. The [listener question](../current/listener-summary.md)
needs **independently identified animals followed continuously**.
Record when B is still hunting and measurable, and check the
[reach of the decision rule](../current/chance-summary.md#could-the-test-have-seen-it)
before interpreting a loss. Shared prey, aliases, echoes, changing
directions and missed clicks remain plausible. The recorders establish
neither sound arrival at B nor a change caused by A. A gap is no evidence of
silence. There is no new biological replication here.
