# Did a faster opening predict a deeper move in young whales?

**No improvement for either young whale.** For Jonah, a presumed first-year
calf, adding click pace raised average depth error from **2.146 to 2.189 m**.
For Tweak, a juvenile, error rose from **0.813 to 0.828 m**. Simply continuing
each whale's recent vertical speed did better than either forecast.
The age rule failed here. One calf and one juvenile cannot tell us how responses
change with age.

T-238 · @Waland2 with OpenAI Codex · [#238](https://github.com/DenisSergeevitch/whales2human/pull/238)
· [Plan and changes](../../experiments/young-depth-plan.md)
· [Replay](../../experiments/README.md#young-recipients)
· [Parent question](../current/dive-intention.md)

## An adult and a calf already on the way up

On May 12, 2016 the first three clicks of two successive calls took
1.049 and 1.009 seconds. The rule expected a little extra downward
movement after the faster opening. In the six seconds **before** the
second call, Jocasta had already risen 8.31 m and Jonah 4.36 m.
Six seconds after click three, Jonah reached **185.22 m**. Continuing
her own trend predicted **186.15 m**. The history forecast was 192.86 m
and the faster opening moved it farther away, to 192.96 m.

These are [S01](../../SOURCES.md#s01-dominica-dialogues) lines 3793–94
on Jonah's tag, matched to 3597–98 on Jocasta's. Across all nine matches
**both tags showed a net rise** in the six seconds before first arrival.
Moving that check half a second either way kept all nine. One second
earlier it held for eight, with Jonah nearly level at 3793. These are
two stretches of one encounter, including an incomplete dive.

Three forecasts had a match for both openings. Adjusting the history
forecast hurt on 3658 and 3794 and helped on 3798. Across those three,
error rose from 6.389 to 6.418 m. For the stronger trend forecast
it rose from .575 to .601 m. We used the nine matches only to check
attribution after scoring.

## What we tested

At the third click attributed to another whale, predict the wearer's
depth six seconds later. Compare the time from click one to three with
the latest other opening completed in the previous 30 seconds. Shortening
by 0.2 s adds half a metre to the predicted depth. Lengthening by that
much subtracts it. Scale smaller changes proportionally and cap at ±0.5 m. The previous
voice may differ from the current one.

History adds the typical six-second change in five similar earlier states
on the same tag. It knows depth, two recent speeds, tilt, its change
and recent marked calling activity. The trend comparison repeats the
last six-second displacement. Floor forecasts at the surface. The
[plan](../../experiments/young-depth-plan.md) fixed the cue and comparisons
before scoring. The test of **adding** the cue to trend followed development
and preceded Jonah. No fitted weights crossed dates.

| Recipient and recording date | Forecasts | History | With cue | Trend | Trend with cue | Cue helped / hurt / tied vs history |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Jocasta · 2014-04-24 | 10 | .5034 | .5316 | .2749 | .3121 | 3 / 7 / 0 |
| TBB · 2014-04-29 | 20 | .7364 | .8439 | .2277 | .3772 | 9 / 11 / 0 |
| Atwood · 2015-03-02 | 352 | .8969 | .9171 | .4216 | .4580 | 166 / 185 / 1 |
| Fork · 2015-03-26 | 101 | .4760 | .5474 | .2561 | .3225 | 42 / 59 / 0 |
| Pinchy · 2015-03-31 | 86 | .6194 | .6535 | .4110 | .4292 | 35 / 51 / 0 |
| **Tweak · 2015-03-19** | **14** | .8125 | .8278 | .4286 | .5392 | 6 / 7 / 1 |
| **Jonah · 2016-05-12** | **54** | 2.1463 | 2.1893 | .5278 | .5896 | 26 / 28 / 0 |

Mean absolute error in metres, lower is better. The first five wearers
are adult females. Across seven dates with equal weight, adjusting **only
the young** gave .892750 vs .884428 for history and .930086 for adjusting
everyone. On trend the same comparison was .388602 vs .363972 and
.432555. Limiting a costly update can look like an age advantage. All
seven dates lost against both baselines. The plan required a positive
saving in each young whale, at least 5 cm each for a candidate.

Holding depth fixed gave errors of 1.025 m for Tweak and 3.531 m for
Jonah. Substituting a constant 0.4 s for the current opening gave .905
and 2.330 m. The cue pointed toward the observed depth from history
8/14 and 31/54 times. A step in the right direction can still overshoot.
From trend it pointed the right way 8/14 and 25/54 times.

## Did one group or the adjustment size explain the loss?

The table gives savings over history in centimetres. A negative number
means larger error. Smaller groups refer to the fixed forecasts.

| Check | Tweak | Jonah |
| --- | ---: | ---: |
| All | −1.53 | −4.30 |
| Faster openings only | −5.45 (8) | −9.96 (28) |
| Slower openings only | +3.71 (6) | +1.79 (26) |
| Neither speed nor tilt already downward at the defined thresholds | −6.28 (10) | −4.97 (36) |
| Both openings isolated, same local role and recording | −5.16 (5) | −3.11 (23) |
| Move sensor windows half a second earlier / later | −3.43 / −2.67 | −2.81 / −4.95 |
| Omit each five-minute block | −11.27 to +2.70 | −6.10 to −1.98 |

- Tweak's 13 decisions in one run lost 2.10 cm. The single remaining
  case saved 5.98 cm. His result is fragile. Using Fork's tag instead
  that day lost 3.18 cm on 44. Jonah lost 4.28 cm without the incomplete
  final dive. Removing any one of eight runs left a loss of 1.98–6.10 cm.
  Removing any adult date left an adult loss of 3.85–6.03 cm.
- Rotating current spans inside five-minute blocks did at least as well
  in 23/30 combinations for Tweak and 4,809/10,000 for Jonah. Rotating
  the entire change instead gave 12/30 and 8,652/10,000. This preserves
  adjustment sizes before the surface floor. For Fork on March 26, the
  first comparison gave 167/10,000 despite worse forecasts. The second
  gave 9,099/10,000. Disrupting ordinary repetition can inflate the shuffled
  changes. These checks reuse the same encounters.
- Was the adjustment just too large? Even choosing its size in hindsight
  anywhere from zero to one metre saved at most 1.32 cm for Tweak and
  0.16 cm for Jonah vs history. Against trend the bounds were zero and
  0.05 cm. We checked each piecewise linear loss at its endpoints, hits
  and surface crossings. The slower-opening benefit above also disappears
  against trend in both full samples.

## Whose clicks, whose clock?

[Tønnesen et al., S-T18](../../SOURCES.md#s-t18-tag-wearers) list Tweak
(6070) as a juvenile male. We matched their Calf J (6255, female) to
JONAH in [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
by deployment date and the unique calf profile alongside Jocasta. S19A
has no positive caller ID for Jonah. Her age is inferred from sightings.
We used field life stages. This differs from [#27](https://github.com/DenisSergeevitch/whales2human/pull/27)
and the sex tests in [#196](https://github.com/DenisSergeevitch/whales2human/pull/196)
and [#210](https://github.com/DenisSergeevitch/whales2human/pull/210).
The intervals here are measured at the recipient's recorder.

**The two tags need different checks.** Following the discrepancy in
[#79](https://github.com/DenisSergeevitch/whales2human/pull/79), we aligned
the vector depth profiles in S-T18 Fig. 1a,d to [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
using pressure alone. Then we counted starts within the plotted coda
periods, allowing one second at either edge. This is a check against
published summaries of the same recordings. No offset was applied to
the forecast times.

| 2016-05-12 | Estimated plot start in sensor file | Depth disagreement | S01 as file seconds | S19A as file seconds |
| --- | ---: | ---: | ---: | ---: |
| Jonah 133b · 12.5 Hz | 2,342.5 s | .595 m | 158/158 | 157/157 |
| Jocasta 133a · 10 Hz | 1.1 s | .181 m | 0/52 | 52/52 |

- Using S01 times as elapsed since attachment put just 11/158 in
  Jonah's plotted periods. Moving the marks by −30 s gave
  72/158 matches and +30 s gave 82/158. All follow-up fits before the plotted
  end at file second 16,309.1. The paper counts seven deep dives.
  Figure 1a shows seven complete excursions past 50 m plus part of another.
- Every Jocasta S01 onset was 7,446.3355 s later than its S19A counterpart.
  All 157 shared Jonah starts agreed. Across the eight scored tags,
  all 1,600 unique matches by REC and four gaps agreed on start time.
  The releases can share errors. S19A gave 25/52 and 31/52 when
  displaced −30 and +30 s on Jocasta. This supports using the S19A
  times for the adult's movement. See also the pairing issue in
  [#244](https://github.com/DenisSergeevitch/whales2human/pull/244).
- The nine five-click pairs above matched within 1 ms per gap and a
  single rounded second of clock difference. Shifting by ±1 through
  ±10 seconds gave zero links. All nine had a Jocasta wearer credit,
  role 2 on Jonah's recorder and first-three within-click pulse spacings
  differing by at most .087 ms across tags. S19A arrival offsets ranged
  from 109.2366 to 109.3769 s. Clock drift, travel time and shared
  annotations prevent a precise reaction time. Tweak had no forecast
  with both openings linked to another wearer. Five of his 27 distinct
  current or prior marks matched a wearer credit on Fork's tag. One
  was 1501, also studied for [paired descent](../current/paired-descent.md)
  and in [#227](https://github.com/DenisSergeevitch/whales2human/pull/227).
- Neither the gap matches nor the plot establish direct paths, rule out
  echoes, identify the remaining callers or show that a whale listened.
  Caller movement, group activity, contact and tag position remain rivals.
  Tweak and Jonah are also different individuals of different sexes on
  different days. These dates cannot separate those factors from age.

## Can two ages be compared on the same calls?

None of the 68 young forecasts had both openings matched on an adult
tag with both calls attributed away from **both** wearers. For Jonah
and Jocasta, all nine matches were credited to Jocasta. For Tweak and
Fork, two of 11 matched calls had neither wearer credited. On Tweak's
tag the third click of 1503 preceded the first of 1509 by 30.241 s,
outside the fixed 30 s limit. Each had a more recent reference credited
to Fork (1502 and 1508). A third tag, 078b, had just four matches in
the best offset bin, below the five required to use it. Shorter calls
and missing annotations limit this check. The two young results compare
forecasts within individuals. They cannot measure an age difference
under identical exposure.

The S19A tag-on times for Tweak and Fork differ by 6,066 s. Matching
starts on the two files differ by about 2,467 s. The unexplained gap
is almost an hour. As in [the earlier paired analysis](../current/convergence.md),
use arrivals on each recorder for local timing. Neither matching the gaps
nor agreement between the two releases verifies the movement clock
on Tweak's tag independently.

## Selection and an attribution correction

Keep one main recorder per day and require agreement on other-voice
status by tag, start and opening gaps. These are retrospective labels.
On Jonah **all 157 S19A Focal cells are blank**. Requiring an explicit
zero would leave no calf test. Before scoring we specified a conditional
test using the local Whale roles 2 or 3 and IDN zero. Across all 3,776
populated flags, role 1 and a nonzero ID agree with wearer status.
The two releases overlap. S01's sole wearer row
on that tag (3652) marks one click. Missing marks never imply silence.

| Exclusions in order | Five adult dates | Tweak | Jonah |
| --- | ---: | ---: | ---: |
| S01 rows (clicks) | 2,198 (12,194) | 59 (361) | 158 (911) |
| Wearer / short or invalid / failed join | 840 / 10 / 12 | 22 / 0 / 1 | 1 / 0 / 0 |
| Competing click / possible copy | 57 / 2 | 1 / 0 | 5 / 2 |
| No recent opening / missing coverage / too close | 62 / 25 / 621 | 5 / 0 / 16 | 10 / 13 / 73 |
| **Forecasts** | **569** | **14** | **54** |

History and reference calls can overlap. Scored windows are at least six
seconds apart. For Tweak the faster opening at 1494 worsened the forecast
by the full 0.5 m, while the slower one at 1492 improved it by 0.5 m.
With his six faster openings free of the prior descent flags, error still
rose by 7.45 cm. For Jonah's 19 such cases it rose by 6.42 cm.

The field team reported no coda with calf-like pulse spacing on Jonah's
tag. The S19A numbers alone need caution. Our original >2 ms check on
the **pulse spacing within each of the first three clicks** of both openings
gave 50 forecasts and lost 6.29 cm. It mistakenly admitted **65535**.
Of the 471 first-three values, 64 read 65535 and one read 8.352.
Requiring all six values in (2, 5] ms left **39** fixed forecasts,
losing 3.60 cm. Applying that screen before choosing references and
spacing gave 44 forecasts, 23 better and 21 worse, still losing
2.95 cm against history and 5.49 cm against trend. Removing the longest
run (11 of 44) left a loss of 3.73 cm against history. The isolated
same-role subset of those 44 saved .035 cm on 21 and lost 2.74 cm
against trend. This post-score screen borrows the field team's upper
sonar limit for plausibility. It cannot assign a coda.

The [separate calculation](../../experiments/young_check.py) rebuilt
637 primary forecasts, 44 alternate and 44 reselected from the same
files. As an extra check we replaced pressure and tilt after each young
whale's decision through six seconds with constants. All 68 primary
predictions stayed fixed while measured outcomes changed.
The [replay](../../experiments/README.md#young-recipients)
lists every miss. The May date was already used by [F04](dive-state.md)
and was scored separately after the rule was frozen. All results are
exploratory. A decisive test needs multiple calves, juveniles and adults
observed together on new dates, the same identified callers, comparable
initial speeds and depths, and source assignments independent of timing.
Check for movement **before** the first arrival on synchronized tags.
