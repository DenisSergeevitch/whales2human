# T-900 · Could a change of pace reach the other whale in time?

**Following the other tag lost to following the wearer's own trend on
all three deployments.** In 2005 all of the net gain over repetition came from
cases where both trends already agreed. On the two
2017 deployments, modeled positions put all 24 scored cases beyond
reach for the particular two seconds of clicks used here. Earlier
sounds from the same hunt can have a different answer.

@weals-theater with OpenAI Codex · [#900](https://github.com/DenisSergeevitch/whales2human/pull/900)
· [plan and later checks](../../experiments/within-pursuit-plan.md)
· [replay](../../experiments/README.md#within-pursuit)
· [T02](../current/shared-rhythm.md). Exploratory reuse of the seven
tags in [T-236](mid-buzz.md). That study forecast depth. Here both
whales are already producing rapid feeding clicks and the target is
the next second of recorded clicks. These are feeding buzzes, distinct
from social codas. No attribution of intent.

## Could B follow A within the same pursuit?

Use the field assignments, manual buzz boundaries and half-second
detection rates from Isojunno and Miller [S101B](../../SOURCES.md#s101b-buzz-tables).
Apply the recording clocks and common attachment intervals in
[#119](buzz-peaks.md) and [#236](mid-buzz.md). The sources are
[Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks),
[Lam et al.](../../SOURCES.md#s101t-paired-tag-times) and
[Isojunno](../../SOURCES.md#s148m-norwegian-minute-records).

At each B buzz take the first bin end with two full seconds of B
history and two on another tag A ending 2 to under 2.5 s earlier.
The A endpoint must follow B's buzz onset. The latest eligible A
wins in the trio. Each interval must be inside its own marked buzz
and joint coverage. If B lacks a full second ahead at this first
opportunity, abstain. Future annotation determines eligibility only.
No model fitting. Keep both directions and overnight records together.

Repeat B's last one-second count. If A's second count exceeded its
first, add one detection. For a decrease subtract one, with a floor
of zero. Leave ties alone. Reverse the change as one control and use
B's own change instead as another. Shift the signs through every
nonzero cyclic offset within the B tag, then separately within the B tag
and B trend sign. Take the mean of losses over offsets per row. Keep
singletons fixed. This preserves sign frequencies but can mix prey
conditions and different stages of pursuit.

| Start date | B marks | No B history | No A | Short follow-up | Scored by B tag | A up / flat / down |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| 18 Jul 2005 | 586 | 132 | 408 | 5 | 199a 16, b 9, c 16 | 31 / 4 / 6 |
| 1 Jul 2017 | 230 | 82 | 139 | 1 | 182a 4, b 4 | 7 / 0 / 1 |
| 5 Jul 2017 | 466 | 155 | 294 | 1 | 186a 8, b 8 | 9 / 1 / 6 |

No donor ties. The 65 forecasts in 1,282 marked buzzes are selected
for overlap and continuation. Zero detections in a bin and missing
follow-up have different meanings. Source errors, leakage between
tags and shared prey can all affect the result.

## Mean absolute error in detections

| Start date | n | Repeat B | Follow A | Reverse A | Follow B | Shift A | Shift within B trend | Better / tied / worse vs repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 18 Jul 2005 | 41 | 2.659 | 2.537 | 2.976 | 2.415 | 2.615 | 2.625 | 21 / 4 / 16 |
| 1 Jul 2017 | 8 | 7.500 | 7.500 | 8.000 | 7.125 | 7.667 | 7.750 | 4 / 0 / 4 |
| 5 Jul 2017 | 16 | 7.938 | 8.000 | 7.938 | 7.438 | 7.884 | 7.884 | 7 / 1 / 8 |

**Retire this rule.** July 5 clears the ten-case and direction checks
and loses even to repetition. July 1 is too small. At B sw17_182b_27
the last count was 39 and falling. The increase on A sw17_182a_24
moved the forecast to 40 before a count of 22. For a win in 2005,
on sw05_199a_61, following sw05_199c_31 moved 51 to 52 toward 56.

- The 2005 saving of five came from nine saved on 23 already matching
  trends, where the two trend forecasts are identical, minus four
  on the other 18. Without a matching nonzero trend the MAEs for
  repeat vs follow A were 3.000 vs 3.222, 5.667 vs 6.667 and 6.400
  vs 6.900 in date order.
- Removing each connected group sharing a buzz in either role gave
  saving ranges against repetition of +0.077 to +0.179 (23 groups),
  −0.333 to +0.600 (4), and −0.214 to +0.071 (10). Groups still
  share a deployment. No population interval follows from these rows.
- For any unobserved count, the change in absolute error cannot exceed
  the step size. Including all seven short follow-ups at either extreme
  bounds the date savings by [0, 0.217], [−0.111, 0.111] and
  [−0.118, 0]. These are sensitivity bounds, with no imputed silence.
- Re-selecting with A clocks shifted −1 s and +1 s changes the rows.
  Total savings / scored become −5/44 and −14/42, +2/8 and 0/8,
  −2/17 and +4/17. The sign on July 5 depends on alignment.

## Which sounds could have arrived?

Follow [#299](https://github.com/DenisSergeevitch/whales2human/pull/299)
and [#440](https://github.com/DenisSergeevitch/whales2human/pull/440)
to link [S299R](../../SOURCES.md#s299r-regular-search-trains) BUZZ
starts by tag and elapsed millisecond. Every scored 2017 endpoint had a unique match
for each of the two modeled start positions. Compare their great-circle
separation (radius 6,371 km) with the distance sound could cover in
the observed 2.0–2.4 s lead. The minimum proxy separations were
18.07 and 51.59 km on July 1 and 5. Zero of 8 and zero of 16 passed
at 1.40, 1.50 or 1.55 km/s. At the fastest assumed speed the **last**
part of the cue would still miss the decision by at least 9.25 and
30.88 s respectively. There is no timely subset to rescore under
those assumptions. The trio in 2005 has no such position check.

These positions estimate horizontal separation at different onsets.
They cannot certify range at emission, an acoustic path, or hearing.
See [#401](https://github.com/DenisSergeevitch/whales2human/pull/401)
for the wider deployment audit and
[#385](https://github.com/DenisSergeevitch/whales2human/pull/385)
for the separate search-train ending question.

## Retrospective challenges

After the primary scores we [specified these checks](https://github.com/weals-theater/whales2human/blob/d5823c79f11f16af243325c0ab781cc50ba78387/experiments/within-pursuit-plan.md).
They do not change the verdict.

1. Allow the **earliest** part of the two-second A history until the
   **end** of B's next second, plus another second of timing slack.
   At 1.55 km/s subtract 1.55 times (lead in seconds + 4) from the
   proxy separation in km. The minimum remaining gaps were 8.15 and
   41.67 km. Using the onset of the entire A buzz instead admits 3/8
   and 1/16 under the same slack. The timing objection is specific to
   the measured change of pace.
2. Preserve the 23 original July #236 depth forecasts. They share
   23 ordered buzz pairs but only 14 exact endpoint pairs with this
   test. Allow its full two-second target, so the multiplier uses
   lead + 5. None pass, with minimum gaps of 6.60 and 40.12 km.
   This leaves the reported depth scores intact.
3. In 2005 keep the most rows possible without reusing any buzz even
   across roles. Enumerating all choices gives 98,304 subsets of 23
   rows. Following A beats following B in 28,096, ties in 9,792 and
   loses in 60,416. Total savings range from −13 to +10. These are
   overlapping possibilities, with no probability assigned to them.

Codex rebuilt the selection independently from the two source CSVs,
matching the 72 decisions and their outcomes including the seven
missing ones, and the 71 and 69 shifted decisions. Unit-vector
distances agreed with the great-circle calculation. Combining the
per-group score distributions reproduced the subset counts. The
next test needs tagged pairs with measured received cues, aligned
clocks and continuous detections across pursuit endings.
