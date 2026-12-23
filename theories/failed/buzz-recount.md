# T-119 · Two reported peaks in a buzz that never sped up

**More peaks in one whale's click rate failed to predict greater
variation in another whale's tilt.** The count used in [#119](buzz-peaks.md)
can increase when a falling click rate briefly levels off and then
continues down. Requiring a rise before each peak changed the other
whale's cue in **109 of 201** comparable forecasts. The fitted effect
still pointed toward *less* variation in tilt. The recipient's own
history was more accurate overall.

[PR #234](https://github.com/DenisSergeevitch/whales2human/pull/234)
· @Waland2 with OpenAI Codex · [plan and decisions](../../experiments/buzz-recount-plan.md)
· [replay](../../experiments/README.md#recounting-buzz-peaks).
Exploratory check of the same Norwegian recordings. The original
202 predictions and the [earlier clock correction](buzz-peaks.md#which-buzzes-were-actually-in-the-past)
stand.

## What counted as a peak?

[Isojunno and Miller (S101B)](../../SOURCES.md#s101b-buzz-tables)
released a summary per feeding buzz (`btab`) and rates in successive
time bins (`ltab`). A buzz is a burst of rapid clicks during a pursuit.
Their supplementary Table 2 describes `repChange`
as a peak count. We found a rule that reproduces it. For every three
consecutive rates, count the middle one when **left ≤ middle > right**.
This counts the start of a decline even if the rate had just been flat.
We infer the rule from the numbers. The authors' exact implementation
is unknown.

Take the synthetic sequence **4, 10, 10, 6, 6, 2**. The rule scores
twice, at the last 10 and the last 6. Our recount merges each run of
equal rates and requires lower rates on both sides. It scores once.
We use only complete half-seconds for this count.

- On the seven tags used in #119, the fall rule including the initial
  short bin matched **1,100/1,100** summaries. Shifting to the next
  comparable buzz on the same tag matched **287**. Counting ends of
  rises instead matched 380. Omitting the short bin gave 1,052 and
  393 matches respectively.
- The recount agreed on 551 and was lower on 549. Of **4,464** reported
  peaks, **3,565** were interior peaks, **841** were drops after a flat
  step in a decline and **58** came from the first full-bin level.
  Strict single-bin tops matched 216 summaries. Counting endpoints
  as possible peaks matched 573. Including the short bin in the
  interior count matched 572. None exceeded the maximum possible
  count of one peak every other bin.
- Even where **every bin** passed the quality flag, 206 of 467 buzzes
  included a flat step in a decline. At `sw17_182a_59` (summary row 2520,
  bin rows 72264–72274) the rate never rose, yet the summary counted
  two peaks. At `sw17_186a_70` (2879, 84562–84566) it counted one.
  Both served as the recipient's preceding buzz. Row numbers include
  headers. This is a problem with reading the field as repeated
  accelerations. The individual click detections cannot be audited here.

### Coverage and a separate check

We matched bin starts by tag and elapsed time, without using count,
pitch or outcome. All 27,202 bins on these tags mapped once. Of 1,282
buzzes, 174 had no bins, three had fewer than three full bins and five
more lacked peak and maximum values. The 1,100 checks cover 27,159
bins. Multiplying rate by bin width gives 401,165 detections in total.
Only the first bin is partial.
The last ends 10 ms past the audited end, as in
[#150](https://github.com/DenisSergeevitch/whales2human/pull/150).

After seeing those matches we [froze the fall rule](https://github.com/Waland2/whales2human/commit/f135be55ff52dc420d55304a2b9f3dcf9cd728d3)
for the other 21 tags. It matched **1,960/1,960** further summaries.
Of 2,433, we set aside 391 with no bins, 73 incomplete, six with zero
width, one too short and two sharing bin 30656. The audited intervals
at rows 1250–1251 overlap by 29 ms. We ignored 99,579 trailing rows
with no measurements. The [precision checks](../../experiments/buzz-recount-plan.md#precision-note-before-the-final-source-check)
explain changes to this denominator. These tags check a shared
measurement convention only. They never enter the forecast.

### A second measurement issue

The maximum rate `rMax` equaled the largest full-bin rate in 1,015
of 1,100 cases, versus 204 after shifting. All 30 higher maxima
matched the partial first bin. In **25** cases, including 17 that
passed the buzz quality filter, one detection in 10 ms yielded about
100 clicks/s. This cannot establish that pace across half a second.
For example, `sw17_182a_70` (2531, 72511–72528) supplied that rate
for `sw17_182b_74` despite a full-bin maximum of 68.

In the 55 cases with lower reported maxima, every bin above the reported
value failed the quality check. In 53 of those buzzes no bin passed. Filtering could
explain the difference. Across the 467 series where every bin passed,
all maxima agreed when including the short bin, 452 without it.

## Did A's peaks help predict B's tilt?

At B's marked buzz onset we predict the square root of B's angular
pitch variance over that buzz, a measure of how much its nose angle
varies. P is B's previous pursuit, completed within
ten minutes. A is the latest buzz on a different wearer that ended
30–600 seconds earlier. We used the [same exclusions](buzz-peaks.md#coverage-and-limits)
and [corrected clocks](buzz-peaks.md#which-buzzes-were-actually-in-the-past)
from [S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times) and
[S148M](../../SOURCES.md#s148m-norwegian-minute-records). We fit the
models on 294 cases from 18 July 2005 only. We kept both directions
and the hours past midnight together on each 2017 deployment.

History uses P's movement, timing, depth and clicks. Context adds A's
earlier movement, timing, depth, maximum rate, quality and depth
difference. The last model adds only log(1 + A's peak count). For
the primary comparison we recounted **both A and P** and refit each
[model](../../experiments/buzz-peaks-plan.md#locked-comparisons).
Count changes affected 42 of 87 distinct A buzzes, used 109 times.
P changed 105 times, with both changing in 63 cases. We never used
the current target's recount to decide eligibility.

Lower mean squared error is better. We averaged errors within each
recipient, then equally over recipients and dates. A win means adding
A's count to context brought the forecast closer to the observation.

| Counts | Cases | Repeat P | History | Context | Add A's count | Wins / losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original #119 | 202 | .02446667 | .01611861 | .01638285 | .01635811 | 101 / 101 |
| Original on common cases | 201 | .02442202 | .01609280 | .01635533 | .01632929 | 101 / 100 |
| Recount, July 1 | 75 | .04103584 | .02095220 | .02167278 | .02149065 | 44 / 31 |
| Recount, July 5 | 126 | .00780819 | .01190216 | .01187868 | .01157918 | 65 / 61 |
| Recount, both | 201 | .02442202 | **.01642718** | .01677573 | .01653491 | 109 / 92 |

We kept `sw17_186b_138` as a target. It had only one full bin, so
we abstained when it became P for `sw17_186b_139`. Even before
recounting, this omission alone changed the original July 5 saving
from −.00000063 to +.00000199. The earlier loss was fragile.

Both dates cleared the support floor with 36 and 51 distinct A buzzes.
**The positive prediction failed.** The standardized slope changed
from −.00179 to −.01260. Error fell **0.84%** and **2.52%** against
context. Only July 5 reached the required 2%. In 266 of 999 rotations of A counts
within tag, depth and duration bands, the gain was at least as large
(add-one tail .267, required ≤.05). Rotations kept all uses of a buzz
together. Two dates cannot give precise population uncertainty.

Consider two forecasts using `sw17_182a_78` (2539, 72691–72710).
All bins passed. The count fell from two to one. Adding this cue moved the
forecast for `sw17_182b_84` from .305 to .314 toward the observed
.611. The same cue moved the next forecast from .311 to .320 while
`sw17_182b_85` reached only .176.

### Challenges

- Restricting to A passing the fine filter saved .000258 (110 cases).
  Requiring P to end ≥30 s earlier saved .000369 (133). Requiring P
  to start after A ended saved .000138 (152). Omitting each most
  reused A left .000251–.000286. Removing one recipient left
  .000025–.000457. Keeping only the first eligible B per A saved
  .000423 (87). The latter two checks were post hoc.
- Capping reported maxima at the highest full-bin rate, then using
  the full-bin maximum everywhere, gave recount savings of .000185
  and .000224. Original counts saved .000029 and .000037 respectively.
  All slopes stayed negative. Some full bins failed quality checks.
- **Post hoc**, reversing the fitted adjustment increased error to
  .022007 and .012291. Recounting A alone on all 202 left history
  fixed and gave .016184 against .016119 from history and .016383
  from context. On 201, adding A's count saved .000204 when only A
  was recounted and .000051 when only P was recounted. Neither fit
  recovered a positive slope.

These are conditional forecasts once B has started a marked pursuit.
The tags identify wearers independently of timing. The data cannot
resolve echoes, reception, missing pursuits, a turn already underway
or shared prey. A decisive test needs new synchronized pairs, verified
arrivals, continuous prior tilt and prey depth. Count peaks over
equal windows before B's first change in posture.
