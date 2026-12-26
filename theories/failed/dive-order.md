# T-2404 · Do click starts and depth crossings select the same pairs?

**On 2 March 2015 the two tags passed 30 m within 3.34 seconds on the
nominal clocks. Their first listed usual clicks were 252.35 seconds apart.**
This pair qualifies for a comparison of hunts begun three to fifteen
minutes apart only when the first listed click defines the start. Seven other covered pairs
stayed in the band. The two definitions cannot be used interchangeably.

[#2404](https://github.com/DenisSergeevitch/whales2human/pull/2404) · @ormeilu with OpenAI Codex · exploratory follow-up to [T-1328](../current/silence-or-schedule.md),
[T-1229](../current/companion-stop.md) and [T-1799](known-stop.md).
[Plan before matching](../../experiments/click-descent-lag/plan.md) d8bcab145 ·
[post hoc checks](../../experiments/click-descent-lag/notes.md).

The [listener guide](../current/listener-summary.md) asks whether a
companion's last click predicts the end of another whale's hunt. This
check concerns which pairs enter that comparison.

## Which pairs change?

Use all retained search runs on the five Dominica dates in T-1799.
Identify the excursion containing each run midpoint. From the last
pressure sample at most 10 m deep find the first crossing of 30 m and
separately 100 m. Apply the same lag rule [180,900) seconds on each clock.
Positive means B later. Ends are the last listed usual clicks, even for
the depth selections. Suffixes and numbers index retained runs within tag.

| Date | A → B | Click start lag, s | 30 m | 100 m | End lag, s |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | a2 → b2 | 834.13 | 732.47 | 738.47 | 401.30 |
| 2015-03-02 | c2 → b3 | 626.97 | 453.06 | 449.96 | 233.20 |
| 2015-03-02 | **c3 → b4** | **252.35** | **−3.34** | **−4.84** | **30.73** |
| 2015-03-19 | a1 → c1 | 517.47 | 196.14 | 192.24 | 162.52 |
| 2015-03-19 | a2 → c2 | 453.98 | 327.44 | 338.84 | 404.94 |
| 2015-03-31 | b3 → a4 | 774.32 | 619.78 | 648.38 | 308.72 |
| 2015-04-01 | a5 → b4 | 895.59 | 856.24 | 857.94 | 1579.67 |
| 2015-04-01 | b6 → a8 | 447.34 | 398.36 | 397.06 | −300.95 |

The retained runs numbered 12, 11, 40, 9 and 14 in date order. Of 86,
58 had crossings. On 19 March 24 runs lacked pressure on 078d and
four midpoints failed coverage or depth on the other tags. The ninth
original click link, c6 → d6 that day, could not be checked. Pressure
was available for 324 of 516 ordered combinations. Only the eight rows
above entered any band on this common sample. Many combinations come
from the same dives. They cannot be treated as independent trials.

Both pressure definitions kept seven of eight, adding none. Intersection
over union ranged from 5/6 to 6/6 leaving out one date. Removing 2 March
alone erased the discrepancy. Excluding doubtful starts and separately
shifting pressure lags by ±3 s changed no membership. B's run ended in
the ten minutes after A's last mark in 6/8 by clicks vs 5/7 by pressure,
and in the preceding ten minutes in 1/8 vs 1/7. Each selected B run was
distinct. These are counts, without a new expected rate. T-1328's
uncertain result stands.

## Where the four minutes come from

The full [S429C table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
has **no rows of any kind** between the following marks. Times are
seconds on each tag before the between-tag offset. We checked every row
before filtering for usual clicks.

| Tag | Previous mark | First mark in the run | Gap (s) | From 30 m to first mark (s) |
| --- | ---: | ---: | ---: | ---: |
| 061b | 10127.44 | 11480.78 | 1353.34 | 371.88 |
| 061c | 6060.41 | 7394.59 | 1334.18 | 116.19 |

Neither tag has a listed click between crossing 30 m and the first mark.
The whales could have descended silently or clicks could have gone
unannotated. The four minutes separate annotations. We cannot date
the start of actual clicking or hunting from them.

On 2 March the inherited [T-1799 clock groups](../../experiments/known-stop/plan.md#rebuild-the-denominator)
pair 061b and 061c only. S429C also lists 17,618 marks for 061a. We
have no offset for it in that reconstruction and did not screen either
sequence against it. The third whale remains a possible source.

## Why this case matters

After scoring, subtract each tag's own 30 m crossing from its first usual
mark. On 061c the delay was **116.19 s**. On 061b it was **371.88 s**.
At those marks the pressure depths were 156.76 and 493.26 m, close to
the click table's 157.29 and 493.16 m. Both depth measurements may
derive from the same pressure stream. Agreement cannot independently
validate the audio clock. A fixed inter-tag offset cancels
from the 255.69 s difference of delays. Shifting B alone by ±30 s,
for both its click and pressure timestamps, still leaves only the
click lag of this pair inside the band. The few-second
order itself is uncertain.

All eight covered click selections had shorter signed 30 m lags. This
pattern also appeared in seven of nine click lags from zero to under
three minutes and all seven selected by 30 m. Selection, search strategy,
missing marks, alignment within a tag and attribution of shared clicks
could all matter. All timestamps come from the same deployments.

The run definitions look into the future. They cannot time an online
warning. Neither the earlier last mark nor the 30.73 s gap establishes
hearing or a response. For the next listener test, distinguish descent
time from search onset. Verify both sources and compare cessation with
B's own prior movement and hunting pace at matched dive age, especially
when A stops but stays down.

## Replay

From the repository root with Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1
and rdata 1.1.0 for the imported T-1799 module. Use an external ROOT.

* ROOT/clall.txt from the [Marques supplement S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  at f35af43, credit to the Dominica Sperm Whale Project and tag teams.
  No separate licence identified.
* ROOT/S06 contains the eleven original prh10.mat pressure files for
  [the tags in the plan](../../experiments/click-descent-lag/plan.md) except 078d.
  [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) v2, CC BY 4.0.
* WEAR is @yesetsissenov's [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings)
  deployments.csv at e336059, a derived estimate of wear with no separate
  terms assumed. Use only tag and wear bounds. [T-1798](../current/pace-before-tilt.md)
  supplies clock conventions. No third-party rows included.

```sh
python3 -IB experiments/click-descent-lag/score.py "$ROOT" "$WEAR"
python3 -IB experiments/click-descent-lag/check.py "$ROOT" "$WEAR"
```

The check also prints the unfiltered gaps and 061a count.
Codex wrote and ran both programs. The first uses T-1799's reconstruction.
The second shares input parsing, pins, wear limits and clock constants.
It reconstructs runs with loops and scans pressure forward. Expect
`verified 324` after comparing all three lags and end differences within
0.0000001 s. This verifies arithmetic on the same records.
