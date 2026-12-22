# T-237 · Did a fast opening predict more whales touching a newborn?

**Eight better forecasts and eight worse.** Adding a quarter of a
contact after five fast clicks left mean absolute error unchanged
at 0.773 contacts over 105 forecasts. The best common shift on the
one-second grid fell short of the planned 0.02 improvement over
history. [T-322](contact-clock.md) finds two narrow intervals
between grid points that clear 0.02 against history alone.
No common shift reaches that margin against all three alternatives.

[Plan](../../experiments/newborn-contact-plan.md) ·
[Replay](../../experiments/README.md#newborn-contact) ·
[Code](../../experiments/newborn_contact.py)

## What was measured?

Both papers describe the **same birth** off Dominica on 8 July 2023.
We compared the acoustic annotations from [Aluma and colleagues,
S05](../../SOURCES.md#s05-birth-encounter) with the filmed group
behavior in [Maalouf, DelPreto and colleagues, S237M](../../SOURCES.md#s237m-newborn-contacts).
Their Figure S8D shows the number of whales touching the newborn,
smoothed over two seconds. Contact means the projected masks are
within a 20-pixel threshold. The count can change with visibility,
the motion of the newborn or movement by a single adult. Fractional
values come from smoothing.

This gives a group outcome without access to the underlying drone
tracks. [#64](https://github.com/DenisSergeevitch/whales2human/pull/64)
asks about individual turns. We cannot score that forecast.
[#118](https://github.com/DenisSergeevitch/whales2human/pull/118)
studies call specificity. [#226](https://github.com/DenisSergeevitch/whales2human/pull/226)
shows why a repeated annotation label need not mean a repeated
caller. We do not use those labels. One hydrophone cannot separate
all callers from each other and from echoes. We do not know which
individuals heard the sound, or whether the caller is among the
whales counted. Even a gain would not establish a response.

## Forecast under an assumed synchronization

Every five seconds on the video clock, predict the count 15 seconds
later. Read the nearest marker within a second at −14, −4 and +15
seconds. Exclude unavailable points, do not cross panels and do not
fill a gap by following the connecting line. Both past values have
a margin for smoothing. Require the whole acoustic window (−25, −5]
within the first and last marked starts of one file. Use the last
fifth click there, with positive intervals through that click.

| Forecast | Rule | Mean absolute error |
| --- | --- | ---: |
| Last | Keep the count at −4 s | 0.82222 |
| History | Weight the count at −4 s by ¾ and at −14 s by ¼ | 0.77262 |
| Fast | Add ¼ to History if five clicks took less than 0.5 s | 0.77262 |
| All | Add ¼ after every qualifying opening | 0.77421 |

Only the opening split comes from [W02](../../discoveries/dive.md).
There is no depth filter. No parameters were fitted. This is
exploratory. The two charts and call counts were already visible.

From 1,141 colored and 466 unavailable video points, 132/312 grid
times supplied three visible measurements. Of those, 23 lacked
acoustic coverage by our rule and four lacked a qualifying cue.
The remaining 105 forecasts used 94 different rows. Sixteen changed
after 14 distinct fast openings. Of those, 13 forecasts came from
CETI23-283. The same row can inform adjacent forecasts.

| Recording | Forecasts | Fast | History error | Fast error | Better / worse |
| --- | ---: | ---: | ---: | ---: | ---: |
| CETI23-279 | 21 | 1 | 0.93849 | 0.92659 | 1 / 0 |
| CETI23-280 | 6 | 1 | 0.46528 | 0.50694 | 0 / 1 |
| CETI23-282 | 25 | 1 | 0.78333 | 0.77333 | 1 / 0 |
| CETI23-283 | 50 | 13 | 0.77750 | 0.78250 | 6 / 7 |
| CETI23-292 | 3 | 0 | 0.05556 | 0.05556 | 0 / 0 |

At 1,660 seconds after delivery, CSV row 1896 (count header) gave
a fast opening under the nominal clock. The contact count had
already increased from 3 to 3⅔. It then fell to 3⅓. History
predicted 3½ and the fast cue moved it farther away to 3¾.
Across 47 rising histories, Fast increased error from 0.836 to
0.852. On 58 other histories, Fast improved 0.721 to 0.708 but
All reached 0.694. Increases of more than one from the last count
occurred after 1/16 fast and 7/89 other openings.

Both earlier video panels broke even against History, with 27 and
75 cases. The final three cases saw no fast cue. Rotating the fast
flags within file in hundredths of each sequence tied or improved
on the result in 59/99 shifts. This preserves the flag order on
eligible times, including runs. Some short sequences barely move.

## What if the clocks are wrong?

The papers reference birth completion at 11:45:45 local time, but
S05 gives time only within each file. We used the approximate
[review readings in #118](https://github.com/DenisSergeevitch/whales2human/pull/118)
and Aluma Figure 6, as fixed in the plan. There is **no verified
second-level join**. The forecast order is conditional on the
chosen offsets. Clock error could move the sound past the outcome.

- A common shift of −60 to +60 seconds in one-second steps improved
  on History in 60/121 scenarios. Savings ranged from −0.01917 to
  +0.01804 contacts. A second reading from bar centers minus half
  a minute gave 101 cases and 0.78713 → 0.78218. All did better
  at 0.77888.
- For an adverse test, vary origins independently. Minimize total
  absolute error saved by Fast, removing doubly covered grid times
  from both files. The script combines adjacent files, the only
  possible overlaps. Shifts of −45, −44, +36, +8 and +18 s for the
  five files in the table (−60 s elsewhere) give 113 forecasts,
  25 fast, and error 0.78540 → 0.82891. These are stress settings.
  No clock estimate was fitted to the behavior.
- Using a minute older cue (−85, −65] on the nominal clock leaves
  at least five seconds even at +60 s timing error. Error fell
  0.79386 → 0.78436 on 114 cases. This is the +60 s scenario again,
  with a different interpretation of lead time. It misses the
  minimum improvement.

The fast rule fails on nominal performance, individual files,
rotations and clock sensitivity. Conditional counts in one encounter
cannot give uncertainty across dates. Keep the two measurement
streams available for a synchronized follow-up. For an individual
test, separate each emitter with multiple receivers, then forecast
a new contact by a different, continuously visible whale from
its own motion, position relative to the newborn and prior contact.
