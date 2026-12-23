# T02 · Two angle bands in one minute

**The two regular runs were 6.72773 s apart.** They cannot supply
simultaneous histories for a listener test. But four scattered pulses
from the other band **during** the earlier run passed the forward
checks. Keep those as leads for localization.

This checks a possible use of @yesetsissenov’s
[#311](https://github.com/DenisSergeevitch/whales2human/pull/311).
Its strict screen found one minute with two angle clusters out of 23.
We reproduce both clusters. The original screen did not require their
five-click histories to overlap.
[Plan and subsequent checks](../../experiments/hawaii-witness-plan.md) ·
[Replay](../../experiments/README.md#hawaii-witness) ·
[Shared rhythm](../current/shared-rhythm.md).

## Was there time for two regular trains together?

One detection, NOAA PIFSC [S08](../../SOURCES.md#s08-hawaiian-array)
HICEAS 1706, July 19 2017, number 60. The encounter has an acoustic
species code, no associated sighting in this row. We knew the
00:41 result. The previous minute overlaps
[#241](https://github.com/DenisSergeevitch/whales2human/pull/241).
Four subsequent minutes test persistence within the encounter. We
neither retrain nor treat a new minute as a new date. No selection
on the four later results.

| File starts, UTC | Rear picks | Strict five-pulse runs |
| --- | ---: | ---: |
| 00:40:46 | 269 | 0 |
| 00:41:46 | 432 | 2 |
| 00:42:46 | 131 | 0 |
| 00:43:46 | 52 | 0 |
| 00:44:46 | 197 | 0 |
| 00:45:46 | 239 | 0 |

Reimplement the strict rear screen, filtering phones 4–6 at 3–20 kHz,
sampling at 100 kHz and picking peaks after a 20 ms quiet interval
relative to a half-second adaptive threshold. Require 4 to 6 waveform
correlation above .6. Assign cone angle from lag with 1500 m/s,
nominal 2 m. Slide 8° windows by 4°. The first three gaps must each
be 0.3–3 s and the following gap within 20% of its predecessor.
Merge adjacent successful centres up to 8° apart. Retain every
qualifying five, deduplicating within each cluster.

| Centre | File seconds of the five rear picks | Forward matches |
| --- | --- | ---: |
| 124° | 37.03121, 37.63471, 38.18474, 38.66279, 39.20018 | 2/5 |
| 112° | 45.92791, 46.23113, 46.57158, 46.89704, 47.23319 | 4/5 |

An independent integer inequality scan of the same picks found the
same two runs. Their nearest endpoints differ by 3,363,865 native
samples. Dropping this minute leaves zero candidates. No count
of independent whales follows from this one post-selected minute.

## Would other receivers see those paths?

Use the rear lag to predict relative delays across the array.
Match 0.6 ms around the largest absolute phone 4 sample in the
2 ms window, searching ±26 ms on phone 1. Then search phones 2
and 3 from 1. Require normalized correlation ≥.60 and .04 margin
over rivals more than 60 µs away. From the 1706 array sheet, phone
1 is 38.54 m ahead of phone 4 and phones 2 and 3 are 0.98 and
1.98 m behind 1. Allow ±3 ms from the projected long delay and
±100 µs on each short delay. These checks are retrospective,
including filtering, threshold and geometry.

- Of ten run pulses, six passed, four failed the long waveform
  test, none were at an edge. Phone 3 minus 1 lags were −730 and
  −710 µs for 124° and −520, −540, −530 and −510 µs for 112°.
  Displacing the fronts by −.25, +.25, −.50, +.50, −1 and +1 s
  gave 0, 0, 0, 0, 0 and 1 hits, no passing run.
- Injecting a half-amplitude copy of each phone 4 template at the
  projected delays in +.25 s displaced front audio recovered 9/10
  marks. Both runs passed four of five individually in that control.
  Using the actual 1.96 m rear spacing instead gave 10/10 planted
  and left all real run decisions unchanged. A clean copy is easier
  to find than a distorted or reflected waveform.
- At native 500 kHz the ten 4–6 delays differed from the interpolated
  results by at most 0.96 µs. Phone 5 was within 11.88 µs of the
  0.96/1.96 prediction throughout. This supports the rear bearings.
  No pair reached the overlap gate, so no comparison of joint
  support or constant-offset copy test could identify a pair.

## Could other arrivals have been present?

After seeing the separation we counted **all** rear candidates in
the opposite nominal band within each run. Of eight during the 124°
run, four passed the same front tests at 37.11432, 37.49958,
38.04922 and 38.57302 s. Phone 3 minus 1 delays were −550, −580,
−550 and −580 µs. The other four missed the waveform test.
No displaced front supported any of the eight. The one reverse
candidate at 45.99972 s failed the long delay and had a 108 µs
native middle-phone residual. These are exploratory checks of
scattered pulses. They do not rescue the two regular runs.

Array movement, missed pulses, changing propagation and surface
reflections remain possible. Arrival at the tow does not show
arrival at a listener. Before predicting the next click on a second
path, independently localize those four pulses and their alternatives
using receiver positions or synchronized tags, then require overlapping
histories on new dates.
