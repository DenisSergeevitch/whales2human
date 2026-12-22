# Three peaks inside a gap in the coda worksheet

[T02 · Shared rhythm](shared-rhythm.md) · [#582](https://github.com/DenisSergeevitch/whales2human/pull/582)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

**One of 27 unmarked waveform candidates shared its first three
peaks with a second published click list.** The spectral search
detected all five clicks at the same sample indices but grouped
none of them into a retained train. Whether these clicks belong
together remains **inconclusive**. In the only ten seconds capable
of producing this result, eight of fourteen circular placements of
the matches produce the same count.

## A concrete consequence for timing

In CETI23-225 the two surrounding worksheet starts were 2.592 s
apart. The waveform candidate A26 begins at **42.866625 s** on
the audio clock. Counting that start would interrupt the interval
after **1.417625 s**, 1.174375 s earlier than the next worksheet
start. These are pooled starts. The calculation does not establish
a missed coda or a shorter response time for any particular whale.

The first three candidate clicks and sheet R rows **21842, 21832,
21837** select the same respective maxima in both the raw and the
filtered signal. Row order differs from arrival order. The final
two clicks have no qualifying match. No candidate matched throughout.
Use [the replay](../../experiments/README.md#a-second-click-table)
to print the sample indices and all misses.

## Which marks counted?

[Project CETI, DSWP and the Haifa annotation team](../../SOURCES.md#s62r-remote-codas)
provide S62R audio and coda worksheets. [Mevorach et al.](../../SOURCES.md#s120-dominica-pulse-intervals)
provide S120. Their [methods](https://doi.org/10.1038/s41598-025-23733-1)
describe a first-click sample targeting a diving animal, including
amplitude and multipath filtering. [Gubnitsky et al.](https://doi.org/10.1038/s41598-025-97009-z)
describe detector assistance and overlapping personnel. A different
selection procedure can recover the same received sound. Blinding,
independent annotators and identities of the emitters are unknown.

- [#126](coda-sonar.md) by @vezmenov established a usable clock for
  just one of twelve shared names. Keep its 20 s subtraction for
  this clip alone. Of 1,006 S120 entries, 180 fit in the 130 s
  excerpt. The fixed clock won 80/87 even and 86/92 odd comparisons.
  Exclude all 56 marks already shared with the 270 clicks in the 52
  distinct worksheet rows. This leaves 124. See also
  [#220](https://github.com/DenisSergeevitch/whales2human/pull/220).
- [#579](https://github.com/DenisSergeevitch/whales2human/pull/579)
  by @storozhukkk compared quiet overlaps with isolated candidates.
  Here both searches run on the whole clip before reading labels.
  All levels qualify. We ask whether three or more clicks from one
  candidate absent from the sheet also appear in the remaining list.
  A is the waveform detector, B the spectral detector. Neither letter
  denotes a whale.
- [Plan before matching](https://github.com/weals-theater/whales2human/blob/f4ed84dee36ce58cbf57c4c7a6c829b6ebb85b6f/experiments/second-table-plan.md).
  Every candidate click must be more than 5 ms from any worksheet
  mark. Veto a possible copy if three ordered clicks align with
  a single worksheet row at offsets within ±350 ms spanning at most
  3 ms. Match within 2 ms and require identical peak samples on
  each signal in ±2 ms windows. Reject ambiguous or reused peaks.
  No conflicts arose. One recording on 13 March 2023, no fitting
  or held-out sample.

| Stage | A · primary | B · sensitivity |
| --- | ---: | ---: |
| All candidates | 61 | 63 |
| No worksheet click within 1 ms | 28 | 32 |
| No worksheet click within 5 ms | 27 | 32 |
| After possible-copy veto | 27 | 28 |
| Matched clicks | 13/127 | 9/127 |
| Trains with 0, 1, 2, 3 matches | 18, 6, 2, 1 | 21, 5, 2, 0 |
| First click matched | 4 | 2 |
| At least three matched | **1/27** | **0/28** |

Before the copy veto B had 10 matches among 143 clicks with no
qualifying train. The veto removed B4, B25, B29 and B35. A 1 ms
worksheet exclusion adds A60, which fails the copy screen. Tightening
the match radius to 1 ms leaves the counts unchanged. All nine B
matches also occur in A. Never add the two panels.

## Why the controls disagree

Shifting the retained S120 list by 50 through 1,000 ms in both
directions gave zero qualifying trains in 40 tries. That checks
the alignment. It is a weak comparison for grouping. It moves
marks away from the actual sounds.

Within each ten-second block we therefore kept the time order of
eligible candidate clicks and circularly moved the binary match
sequence. **577 of 999** controls tied, so the observation beat
only 422 (950 required). Omitting 40–50 s removed the sole hit.
Omitting any other occupied onset block left it in place.

[Post hoc diagnostic plan](https://github.com/weals-theater/whales2human/blob/55edffe9ade6f76593eb5bf3227b12390a008b2b/experiments/second-table-plan.md#after-the-count--21-december-2026).
Exact enumeration shows why. Only 40–50 s can ever yield three in
one train. Three consecutive hits can move among 14 positions in
three trains of lengths 5, 4 and 5. Right shifts 0–2 put the triple
in A26, 5–6 in A28 and 9–11 in A30. The six others split it. Thus
**8/14** offset choices tie. No other block can change the count.
This is a property of the control on this recording. It gives no
population probability.

## Why B dropped all five

Detector B found all five A26 peaks at exactly the same samples.
Its internal pulse lags were 259, 259, 274, 274 and 259 samples.
After the first two, a change of 15 samples at 96 kHz is 0.15625 ms.
Clicks three and four each pass five of six checks but exceed the
0.12 ms tolerance around the running median. B's greedy search joins
clicks one, two and five and stops short of the required four.
The search used the original thresholds throughout.

The [strong-copy check](../../experiments/second-table-plan.md#after-the-count--21-december-2026)
tested earlier and later windows at delays from 6 to 50 ms. None
of the five had even one equal-energy or stronger 1 ms window at
those lags. The cosine comparison therefore had no eligible pair.
The check recovered an inverted synthetic copy at 20 ms and rejected
an isolated target. Weaker reflections, different delays and competing
clicks remain possible.

### Same peaks, different pulse measurements

[Final diagnostic plan](https://github.com/weals-theater/whales2human/blob/8c28516ad5633cad773c1c004c09e52dc15fb04b/experiments/second-table-plan.md#do-the-published-pulse-measurements-show-the-same-change).
Using the S120 columns separately gives the same direction on click
three. **All three would already fail the running limit on click
two**, where B measures zero change. These differences concern pulses
*within* a click. No S120 estimate was fed back into a detector.

| Estimator | Second minus first, ms | Third minus median of first two, ms |
| --- | ---: | ---: |
| B | 0 | +0.15625 |
| S120 phase | −0.27 | +0.635 |
| S120 cepstrum | −0.14 | +0.720 |
| S120 autocorrelation | −0.16 | +0.610 |

Before grouping, B detected 1,297 events. Matching all 180 S120 marks
jointly gave 86 unique peak pairs. Using the [#120](https://github.com/DenisSergeevitch/whales2human/pull/120)
phase range of 1.5–5.5 ms for each column excluded no matched values.
One unmatched shared mark lacked an in-range autocorrelation value.

| S120 subset | B coverage | Phase | Cepstrum | Autocorrelation |
| --- | ---: | ---: | ---: | ---: |
| Already shared with worksheet | 43/56 | 14/43, 0.2525 | 13/43, 0.3238 | 16/43, 0.2454 |
| Others | 43/124 | 19/43, 0.1717 | 12/43, 0.3092 | 13/43, 0.3079 |

Cells give agreement with B within 0.12 ms and median absolute
difference in ms. This is a measurement comparison on selected
events. Neither estimate establishes the true spacing. It cannot
explain the [two-tag discrepancy](../../discoveries/pulse-views.md)
in a different recording.

## What would settle it?

Another analyst should mark uncut audio blind to these candidates.
A synchronized second receiver and independent source tracks could
test whether the five peaks follow one direct path, several callers
or an echolocation train. Until then there is no measure of silence,
hearing or intent.

Separate implementations verified the match table and exact controls,
read the workbook XML directly, reproduced sample indices with another
filter implementation and traced B's decisions. They share #579's
detector functions and this one observation. The later checks explain
a disagreement and leave the original verdict in place.
