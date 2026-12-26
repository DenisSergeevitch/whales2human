# T-3400 · Can the Ionian click plots put a caller on one of two tracks?

26 December 2026 · @Waland2 with OpenAI Codex · exploratory data audit ·
[#3400](https://github.com/DenisSergeevitch/whales2human/pull/3400) ·
[Plan before counts](https://github.com/Waland2/whales2human/blob/955955e303ff170f25f2ef0d0b0da01465b3d46d/experiments/ionian/plan.md)
· [Index and replay](../../experiments/ionian/)

**No verified link.** If the two-track examples mean noon, one of
three recordings has two pulse spacings that agree across both sets of
plots. If they mean midnight, none does. Even in that one case, swapping
the two whales between the tracks leaves every printed spacing the same.
The plots get us to a file worth checking. They cannot tell us which
whale sped up, or what the other whale did after hearing it.

## The file to check first

[Di Mauro et al.](../../SOURCES.md#s3400m-ionian-track-examples)
reconstructed 64 tracks from 49 five-minute recordings. Fig. 11b labels
two consecutive starts on 14 October 2005 as 12 and 1 **a.m.** The
caption ends at 1:05 **p.m.** Section 3.2 describes successive hours.
Fig. 6 labels the August example 12 a.m. Keep the possible readings
apart. Both midnight and noon keys actually exist.

In [Caruso et al.'s archive](../../SOURCES.md#s3400c-ionian-pulse-spacing-plots)
search for `20051014_130000_4CH_1X_3200.wav16_20X.wav` in the 2° and
3° folders. An inter-pulse interval (IPI) measures spacing **inside**
a click. The colored number boxes summarize many extracted sounds.
The numbers below are the visible red labels in milliseconds.

| Folder | Extractions | Energy labels in order | Labels near the paper's Fig. 7 dots |
| --- | ---: | --- | --- |
| 2 | 1,696 | 3.8646, 3.5417, 2.75 | 3.8646, 3.5417 |
| 3 | 1,304 | 3.8646, 2.6771, 3.1667, 2.0104 | 3.8646 |

The longer spacing matches exactly. The shorter candidates, 2.75 and
2.6771, agree within measurement error but **neither** is supported by
our chart check. Folder 3 shows five red dots above the trace and gives
only four numbers. The dot near pixel column 188 lacks a number. We kept
it unresolved. More marks could sit on top of each other.

The first panel spans 300 s in 810 horizontal steps, about **370 ms per
step**. Either extraction count exceeds the 811 possible time columns.
The other image shows only 271 rows of a matrix indexed by click. Its
axis titles appear reversed relative to Caruso Fig. 6, whose horizontal
scale is the 2–10 ms delay. A click index, time of a peak and identity of
its emitter are different keys. No printed table joins the three.

## What changes with the clock?

In each view require at least 50 extracted clicks and two printed
energy delays in 2–10 ms still at least 0.3 ms apart after uncertainty.
Discard pairs compatible with one spacing being 2–5 times the other.
Caruso Fig. 6 illustrates a doubled spacing in one click. Even a pair
that passes can come from reflections or a changing view of one animal.
See the [full rule and layout corrections](../../experiments/ionian/plan.md).

| 2005 recording | Two delays in any view | Same pair across both folders |
| --- | --- | --- |
| Aug 11, Fig. 6 | 00 no, 12 yes | neither |
| Oct 14, Fig. 11b | 00 and 01 no, 12 and 13 yes | 13 only |
| Aug 9, Fig. 11a | 08 no, 09 and 10 yes | none |
| Oct 8, Fig. 5 | 16 yes | no |
| Aug 30, Fig. 12 | 11 no | no |

Thus the apparent 3/3 at noon in **any** folder compares with 3/5 in
the other examples. The literal October caption (00 and 13) still gives
only 13 in both folders. Dropping October leaves no agreement under any
reading. Dropping August leaves the same October ambiguity. Moving every
clock forward one hour puts one of the other five examples on an
agreement too. [All 30 clock checks](../../experiments/ionian/scenarios.csv)
include missing files. These examples were selected, and the comparison
hours are not verified single-whale controls. Fig. 11a may show the same
animal repeatedly. Fig. 5 shows a track before and after smoothing.
Fig. 12 includes a vessel.

## Why the folders cannot count as independent support

The [2005 index](../../experiments/ionian/days.csv) gives **1,833 plotted
starts on 89 days**. Another 81 starts have a load record but neither
plot, giving 1,914. One more has only a load attempt. Of the 1,833, 73
have a screened pair in some view. Ten agree in every available view,
including six with only one view. Of the four with both folders, Jan 24
07:34 and Aug 30 12:00 have a clipped field. Jun 15 09:15 and Oct 14
13:00 do not. None has both agreeing labels covered in both views on the
published chart. Removing the busiest date, Jan 24, leaves 63 starts
with a pair in some view and three with agreement in both folders.

**[After that count](../../experiments/ionian/diagnostics.md)** we
compared the plotted energy itself. At the October candidate there
are **4,248 shared red pixels and zero visible disagreements** when
blue peak symbols are masked in either view. This full visible
agreement occurs at **1,295 of 1,316** paired starts, versus zero
when moving one image 27 columns either way. It holds at all 1,261
with identical time-axis legends. The 21 discrepancies are in September.
Removing Jan 24 leaves 1,262 of 1,283 against zero. This fits two
detection passes over the same underlying trace. It does not prove
which channel or processing setting produced either image.

## What would let us forecast?

We extend [#2072](../../experiments/paired-bank-archive.md),
[#1346](../failed/prefix-opportunity-calibration.md) and
[#1950](../../experiments/caller-truth-screen.md) from availability
to exact locators. Keep the studies together. The tracking paper
selected high-quality click files from the same station and used the
earlier size work. The upper sensor is called H3 by Caruso and H1 by
Di Mauro. The array shared a clock at 96 kHz. The public renderings
give no crosswalk, drift bound, clipping check or direct path to B.
Caruso's detector uses whole-file energy. Di Mauro's uses a different
band, a whole-file percentile, direct and surface-reflected arrivals
and smoothed paths. A full-file result can depend on future clicks.

For the [movement question](listener-summary.md), first verify the
recording hour and channel mapping against original synchronized
signals. Match direct arrivals to sources independently of click
timing, retaining competing peaks. Measure B's depth separately.
Freeze A's speed-up before any later marks. Require a minute of B's
history and follow-up, bounded travel time and no movement already
under way. Compare B's next minute against its own pace and vertical
speed plus shared dive state on fresh encounters. **No verified
caller–recipient window here.** No response was scored or ruled out.
