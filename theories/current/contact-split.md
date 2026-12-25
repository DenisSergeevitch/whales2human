# Two video frames reverse the gain from a sex-specific contact forecast

[T-550 · #550](https://github.com/DenisSergeevitch/whales2human/pull/550) ·
@Waland2 with OpenAI Codex · [Plan and decision log](../../experiments/contact-split-plan.md)
· [Replay](../../experiments/README.md#t-550-contact-by-sex)

**Inconclusive.** At one sperm whale birth, did a particular rhythm
predict who would touch the newborn five seconds later? Raising the
chance for females and lowering it for the only identified male reduced
average error from **.10930 to .10724**. The gain was less than half
the planned .005. It came entirely from the male. Using the latest
eligible video frame instead of the nearest one reversed the gain.

## The strongest example lasts one frame

At **28 min 50 s** after delivery, Allan was touching the newborn
at both prior observations. Two long gaps followed by two short ones
([S05](../../SOURCES.md#s05-birth-encounter), CSV line 1902 including
header) lowered his predicted probability of contact from .722 to .622.
The nearest frame to the target shows Allan out of contact and Soursop
in contact. That looks like a handover. But both were touching at
1733.04 s and again at 1735.72 s. Allan's gap appears in just one
plotted frame. The next forecast lowered his probability again and lost.

| Issue in seconds | Cue line | Target | Nearest frame | Next frame within 1 s of target | Error saved across whales, nearest → latest |
| ---: | ---: | ---: | --- | --- | ---: |
| 1520 | 1796 | 1525 | 1524.47, Rounder touching | 1525.80, Rounder apart | +.010 → −.010 |
| 1730 | 1902 | 1735 | 1734.38, Allan apart | 1735.72, Allan touching | +.070 → −.030 |
| 1735 | 1904 | 1740 | 1739.72, Allan touching | Same choice | −.0475 → −.0475 |

These are observations from [Maalouf, DelPreto et al., S237M](../../SOURCES.md#s237m-newborn-contacts)
Figure S8B. The separate distance plot (4E) puts Allan about .204
newborn lengths away in the first frame at 1734.38 and at zero in
the next. These are projected gaps between outlines. The authors
use a 20-pixel contact threshold. The newborn itself can move.

The first two rows are **all** the changes in gain when choosing the
latest eligible follow-up throughout. That check, added after seeing
the 1730 example, gave .10064 → .10104 over the same 49 times
(294 instead of 296 individual outcomes). Choosing the earliest
frame kept the original gain. No frame was selected to improve a score.

## One male gets half the weight

On 8 July 2023, Allan and Aurora were both present at their half-sister
Rounder's delivery ([Aluma et al., S05](../../SOURCES.md#s05-birth-encounter),
Fig. 2 and family history). They were born eight years apart. Compare
Allan with up to eight females at each instant. Omit Ariel and the
young of year, whose sexes Fig. 2 leaves open, even though S237M
describes Ariel as female. No sex inferred from sound. The same
observations cannot separate being male from being Allan.

At five-second grid times let E and L indicate contact eight and
three seconds earlier. G is the fraction touching at the later mark
among whales of known sex with both earlier observations. Predict
contact at +5 s with H = (1 + E + 2L + G) / 6. Use each nearest common
frame within one second. Require Allan and at least two females with
history and follow-up. G stays fixed if a whale disappears.

Use the last fifth click in (−70, −65] s relative to issue. A **split**
means both first gaps are at least 1.5 times each of the next two.
This borrows the shape of a [local rhythm, S24G](../../SOURCES.md#s24g-identity-cues).
It does not require the series to end there. After a split add .10 to
H for females and subtract .10 for Allan. Otherwise keep H.

Mean squared probability error, lower is better. Average the female
errors at each time, give that mean and Allan equal weight, then
average times. The two audio files cover parts of one encounter.

| Recording | Times | Splits | History | By sex | Raise for all on splits | By sex on every call | Repeat last status |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CETI23-282 | 10 | 3 | .12315 | .11923 | .13146 | .10762 | .11333 |
| CETI23-283 | 39 | 12 | .10575 | .10417 | .11467 | .11479 | .11107 |
| Both | 49 | 15 | .10930 | .10724 | .11809 | .11333 | .11153 |

- Ten times improved, four worsened and 35 tied. Allan improved
  .08792 → .08013, females worsened .13068 → .13436. Twelve of
  Allan's 13 wins were three consecutive observations out of contact.
  Among 73 adjusted female forecasts, 25 improved and 48 worsened.
  **None of 88 adjustments changed a yes/no decision at .5.**
- Giving each whale equal weight within time reversed the gain
  (.12386 → .12579), as did pooling all 296 (.12112 → .12254).
  For Allan and Aurora alone at their 22 shared times, error rose
  .14577 → .14744. Swapping Allan's designation and weight with each
  female in turn did worse in all eight matched subsets.
- Among 210 individual forecasts starting out of contact, error rose
  .10181 → .10668. Where E and L agreed, .10272 → .10615 on 260.
  These marks generally follow the sound. Only 128 had two earlier
  marks before even the earliest assumed call. On 26 already changing
  and 102 stable the pooled gains were each under .0001.
- Dropping one occupied minute saved .00131 to .00316 against H.
  Rotating the split flags in order within each file, 33/390 placements
  did as well, including the observation. Also conditioning on Allan's
  E and L gave 1,010/5,500. The rotations can mix phases of the event.
  There is no second date for an uncertainty estimate across encounters.

## Could recent contact explain it?

After scoring, we moved H by .10 toward each whale's latest status
at every time, without using sex or clicks. Error fell to **.09256**.
Doing this only after splits gave .10447. Even adding the sex rule
to the stronger baseline (clipping to [0, 1]) saved just .00162, to
.09095. This extra gain reversed with latest frames (.07988 → .08072)
and shorter leads (.10071 → .10093). These are post hoc comparisons.

Even choosing one adjustment from 0 to .15 after seeing the outcomes
of all 15 splits could save at most .00214 over H. Letting **each of
the 49 times** choose its own adjustment, regardless of rhythm, still
gave .09646. For adjustment d the saving is 2rd − d², where r is
the mean of outcome minus H with Allan's sign reversed and the original
weights. Clip r to the allowed range. This bound concerns only this
direction and size of adjustment on H.

## What can be attributed to another whale?

The single hydrophone cannot identify the caller, establish direct
arrival or show who heard the clicks. [#159](https://github.com/DenisSergeevitch/whales2human/pull/159)
explains why we ignore the voice numbers. If each prefix has one
emitter, omit none or any one scored whale at each time, keeping the
forecasts and reweighting remaining groups. Savings can range from
**−.00604 to +.00498**. Four gains and two losses survived every
such deletion, including the 1730 gain and 1735 loss. Removing four
cues sharing a mark within 2 ms
of another row left .11216 → .11036. Echoes and missed marks remain
possible. A change in contact does not establish a response.

The field team synchronized its equipment (S05 Methods). Public
annotation times start within each recording. We adopted the
[T-237](../../experiments/newborn-contact-plan.md) approximate origins
1185 and 1618 s after delivery. The primary cues precede issue by ≥5 s
even if the origins are 60 s late. Using (−10, −5] instead under the
nominal clocks gave .11525 → .11331 on 52 times.

- Sweep both origins together by ±60 s, checking every boundary
  and interval. Gain ranged from −.00382 to +.00540. Just .349 s
  of the 120 s range reached .005 and no shift also improved both
  sexes. Durations are sensitivities, not probabilities.
- Shifting the files independently gave 514 × 836 distinct combinations
  of coverage, eligible times and rhythm flags. Count overlapping
  coverage as ambiguous. Across 13,570 different sets of 39–55 times,
  the fixed sex rule always cost **.00835 to .02769 more** than firmer
  persistence. The per-time hindsight bound above is sample-specific.
  Its difference from firmer persistence varied from −.00218 to +.01858.

## Coverage and next test

The [replay](../../experiments/README.md#t-550-contact-by-sex) reads
3,451 contact marks on 424 frames in the only stretch with Allan.
Of 130 issue times, 67 lacked sufficient history and four more lacked
follow-up. Among 1,170 possible whale-times, 521 lacked history and 96
more lacked follow-up. One remaining grid time lacked a full audio
window between first and last marked starts and nine lacked a fifth
click there. Missing marks never count as silence. Two of the 17
files cover this stretch. Their 480 series have 2,741 reconstructed
clicks, 390 usable prefixes and 49 distinct selected cues.

Codex planned and ran the test and independently rebuilt the scores
from workbook rows and PDF drawing instructions. The prior plots,
contact shares and related studies were known. [T-237](../failed/newborn-contact.md)
studied group counts and [#320](https://github.com/DenisSergeevitch/whales2human/pull/320)
compared distance by age without Allan. This reuses the same birth.
The rule beat both planned retirement comparisons but missed the
candidate criteria. No claim of a sex effect or replication.

**Next test.** Use new encounters with synchronized video and localized
callers. Compare several age-matched noncallers of both sexes in the
same scene. Require continuous visibility, distinguish new contact from
continued contact and fix the outcome frames before comparing rhythms.
