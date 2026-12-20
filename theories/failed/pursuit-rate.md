# T-101 · Fast pursuits did not reliably predict another whale's effort

**With recent activity included, adding the other whale's peak click
rate raised forecast error on both corrected dates.** On July 1 the
mean squared log error went from .295847 to .297121 on **75** pursuits.
On July 5 it went from .239622 to .251728 on **127**. Without recent
errors the cue helped only on July 5, saving 2.9%.

Use the recording clocks. The original attachment-based pairings
are **superseded**. On July 1, 27 of the original 81 proposed cues
had not finished at the time of prediction.

A feeding buzz is a rapid series of echolocation clicks. In the
[Isojunno and Miller data](../../SOURCES.md#s101b-buzz-tables),
each audited buzz carries both a peak click rate and a measure of how
vigorously the whale moved. Can a fast series on A predict vigorous
movement during the next observed pursuit on B?

We can now ask on two 2017 dates with overlapping records from different
animals. [Lam et al.](../../SOURCES.md#s101t-paired-tag-times) document two
successful dual deployments. July 1 and 5 extend into the next UTC day.
The 2016 pair 134a/b looks tempting, but a came off at 19:01 UTC before b
went on at 22:22. Exclude that pairing. The three
[July 2005 tags](../../SOURCES.md#s95t-norway-deployment-clocks)
overlap the data in [#95](https://github.com/DenisSergeevitch/whales2human/pull/95)
and [#100](https://github.com/DenisSergeevitch/whales2human/pull/100).
Here we predict movement during a marked series, conditional on its start.

## A forecast at the first mark

At B's onset require B's preceding series to have ended in the last
ten minutes. Choose the most recently completed eligible series on
another instrument, ending 30–600 seconds earlier. The lead reduces
ambiguity from propagation and tag clocks. It does not show that B heard
the clicks. Each B series gets at most one prediction.

- Predict natural log RMS overall dynamic body acceleration, a movement
  proxy over the marked buzz. **Last** carries forward B's previous value.
  **C** uses that value and B's preceding rate, duration, depth, squared
  depth, vertical speed and time since the series ended.
- Depth and activity affect rate on A. Estimate the expected peak rate from
  A's movement, duration, depth, squared depth and vertical speed during its
  completed buzz. **F** adds 0.1 log units per residual SD of excess rate
  to C, limited to ±0.2. The opposite sign is a preplanned rival.
- Both ridge regressions use 21 other deployments, 2,041 valid buzzes
  for rate (residual SD 10.69 Hz) and 1,627 histories for activity.
  No fitted coefficients from any of the three paired groups. Average
  squared log errors within B, equally across recipients, then equally
  across deployment dates. Smaller is better.

## Correction after the clock audit in #148

**Do not use the attachment times below to infer which whale went
first.** The [Table 2 supplement](../../SOURCES.md#s101b-buzz-tables)
describes elapsed times relative to tag-on. I interpreted that as
attachment in the cruise report. In [a separate audit](../../SOURCES.md#s101c-clock-comparison),
@Waland2 reported a much closer match between 182a starts and recorded
minute counts using a clock starting **282 seconds earlier**. This
exceeds the 30 s safety margin. I first used the offsets as a timing
challenge, then obtained the [minute archive](../../SOURCES.md#s101c-clock-comparison)
via #148 and checked them independently.

Subtract elapsed seconds from every minute timestamp to recover the
recording start. The difference from the attachment clock is constant
on each tag. At millisecond precision, bin the audited buzz starts
within each minute, left edge included. Count at most the recorded
number of starts in that minute. All **1,220** starts in minutes with
available counts can be matched on the recording clock, out of 1,282
audited starts in these groups. On 182a the comparison is **141/141
versus 21/141** on the attachment clock. On 186b it is **278/278
versus 264/278**. This checks internal agreement across releases,
not absolute time in the field. The recordings overlap.

Recalculate with −282 s for 182a and +5 s for 186b, holding the pairing
rules, fits and run times fixed. The reported common two-hour shift on
the 2005 tags leaves their relative timing intact. The original 2005
hour labels should be read as attachment-clock hours.

- On July 1 only 37/81 original donors still ended 30–600 seconds
  before B. Fifteen ended too early and two too recently. **27 ended
  after B started**, including 26 that had yet to begin. For 182a_41 the
  example donor 182b_34 now ends 52.3 s **after** onset. The revised
  donor is 182b_33, ending 30.3 s before onset. Keep 28 original links,
  replace 34, drop 19 and add 13. The no-recent-donor count rises to 36.
- July 5 keeps 122/128, replaces five and drops one, raising the no-donor
  count to 169. Two former cues end too recently and one too early.
  All other exclusion counts on both dates stay fixed.

| Reissued | B series | Distinct A | Wins | C | F | Recent C | Recent F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1 | 75 | 36 | 38 | .270443 | .271235 | .295847 | .297121 |
| July 5 | 127 | 51 | 62 | .288276 | .279913 | .239622 | .251728 |

The combined error falls from .279360 to .275574, rotation tail .394.
July 1 still loses. July 5 savings fall to 2.9% and now disagree across
directions (+.02127 and −.00454). Both days lose after accounting for
B's five recent residuals. This is a retrospective correction on the
same two days. The claim still fails.

An independent decimal check exposed one rounding edge. For 182a_64,
182b_65's printed duration puts its end 1.5 trillionths of a second
inside the guard. Rounding inputs to microseconds recovers all 202
pairs and predictions. Dropping leads within a microsecond of either
limit leaves 74 on July 1 (.271640 → .273303) and all 127 on July 5.
The original attachment analysis follows for comparison.

## Original results on the attachment clock

**Superseded for the two 2017 deployments.** Retained to show what
changed when we corrected the clocks.

| Deployment | B series | Distinct A series | F wins vs C | Last | C | F | Opposite |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 July 18 development | 294 | 121 | 95 | .26908 | .20464 | .22974 | .19399 |
| 2017 July 1 reserved | 81 | 38 | 41 | .41001 | .26705 | .27556 | .27491 |
| 2017 July 5 reserved | 128 | 52 | 65 | .32426 | .28818 | .27339 | .31954 |
| **Two reserved dates** | **209** | **90** | **106** | **.36713** | **.27761** | **.27447** | **.29723** |

The [plan](../../experiments/pursuit-rate-plan.md) required a 5% saving on
each day and survival under controls. July 1 loses in both directions
(C − F of −.00252 and −.01451). July 5 gains in both (+.02373 and
+.00584). Deleting July 5 reverses the combined sign. Omitting one
UTC hour at a time gives −.01249 to +.00046 on July 1 and +.00851
to +.02161 on July 5. There are just **two** reserved encounters.
Different dates do not guarantee different individuals.

Two examples from [btab](../../SOURCES.md#s101b-buzz-tables) show how
the same correction can hurt or help.

- For sw17_182a_41, B's previous series was 40. sw17_182b_34 reached
  64 Hz and ended 229.7 s earlier. F moved 1.222 to 1.331 when B
  actually registered 0.207.
- For sw17_186b_109 after 108, sw17_186a_71 reached 82 Hz and ended
  63.9 s earlier. The forecast rose from 0.269 to 0.469. Observed 1.120.

## Try to break the apparent improvement

The gain from adding the cue is C − F. Parentheses give retained B series.
Fine means all three buzzes passed the authors' stricter acoustic filter.
The history control requires B's previous buzz to have ended after A's.

| Challenge | 2005 | July 1 | July 5 |
| --- | ---: | ---: | ---: |
| Add A's standardized movement to both forecasts | −.02559 | −.00982 | +.01395 |
| Move A's clock −15 s | −.02448 (292) | −.00517 (81) | +.01039 (129) |
| Move A's clock +15 s | −.02595 (290) | −.00049 (80) | +.01100 (128) |
| Fine | −.03035 (78) | +.00935 (24) | +.01406 (6) |
| History after A | −.03011 (223) | +.00135 (60) | +.01523 (102) |
| Drop most reused series, post hoc | −.02498 (278) | −.01249 (75) | +.01684 (115) |

Excluding 2017 windows touching experimental runs removed none. Six
fine July 5 cases use just four donor series. A single donor series
served up to 16, 6 and 13 forecasts respectively.

Circular shifts within donor and depth band keep its typical rate and
repeated use. The reserved gain of .00314 has an add-one tail of .224
(999 draws). The opposite sign's apparent 2005 gain of .01065 was nearly
the same as its rotation mean .01060 (tail .573). Its reserved tail
was .864. The positive rule's 2005 tail was .589. Individual reserved
tails checked after scoring were .790 and .087. These are alignment
checks, with no assumption that buzzes are independent trials.

**Post hoc challenge.** On July 5, simply using the full-day average
update for A's tag and depth band gave .27976. Keeping only deviations
from this average gave .28139. Both controls use future information.
A more demanding prospective baseline adds the mean of B's last five
available completed prediction residuals to C. Adding the original cue
then worsens all three forecasts.

| Day | Adjusted C | With cue | With centered cue |
| --- | ---: | ---: | ---: |
| 2005 | .17530 | .18628 | .18353 |
| July 1 | .29539 | .31159 | .30408 |
| July 5 | .23862 | .24650 | .24539 |

## Coverage and limits

The release contains 99,579 empty tag rows and 3,715 audited series.
The 3,150 with a state label reproduce the published coarse count, and
1,891 have the fine flag. Seven coarse series lack usable inputs. No state
class enters the models. The coarse marker and an audited beginning
are retrospective conditions. We cannot infer unmarked silence or
promise live detection. The table counts exclusions in order.

| Sample | Audited | Excluded or invalid | After pair | No B history | No A in window | Invalid latest A | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 | 586 | 53 | 0 | 56 | 180 | 3 | 294 |
| July 1 | 230 | 21 | 61 | 37 | 30 | 0 | 81 |
| July 5 | 466 | 106 | 20 | 40 | 168 | 4 | 128 |

The instruments identify different wearers independently of any
timing agreement. The authors warn that other whales can contaminate
automatic click detections. No direct-path check or independent
verification of each click is possible from btab. Recent movement is
only observed at prior pursuits. Shared prey, changing tag placement,
unobserved dive phase or a response already underway could explain the
differences. This measures neither capture success nor social intent.

Use new dual tags with continuous acceleration, range and local sound
arrival times to test the recent-history comparison from the outset.
[Replay and checks](../../experiments/README.md#pursuit-rate) ·
[PR #101](https://github.com/DenisSergeevitch/whales2human/pull/101)
