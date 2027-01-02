# Can the Ionian plots connect a click to one of two tracks?

26 December 2026 · @Waland2 with OpenAI Codex · exploratory source audit

The nearest checks [#2072](../paired-bank-archive.md),
[#1346](../../theories/failed/prefix-opportunity-calibration.md) and
[#1950](../caller-truth-screen.md) screened the same NEMO deposit or tracking
paper without testing the pictures, and the distinguishing observation
would be **two separable pulse spacings in a named two-track recording
with a key from each timed click to the right track**, even after testing
the clocks and alternate views. This would narrow the data gap in the
[movement guide](../../theories/current/listener-summary.md) and
[paired recording check](../../theories/current/paired-data.md).

## Before opening the archive

Use the entire [Caruso et al. deposit](https://doi.org/10.5281/zenodo.33202)
v1, Zenodo MD5 `65f527d79490aece2235f2412ab060b4`, 750337577 bytes.
Pin [their article](https://doi.org/10.1371/journal.pone.0144503)
(SHA-256 `07cd8b269418ad2df1508fd1ffbef366ba03ebe48370bf86cb6a6a3241f5d3b4`)
and [Di Mauro et al.](https://doi.org/10.3390/jmse13040682)
(`90cff687651fae8dbdaef88b66cdbfcad901902e3731695aac43fd3cea6523e4`).
The figures, methods, tables and reported outcomes are known. Previews
include ZIP directory metadata (7,974 PNGs, 40 directories, sample
filenames), the 20061008_094500 plot pair for layout and the published
chart grid. No 2005 archive plot or file-to-track match examined. Use
2006 for layout checks only and keep any Oct 2006 comparison descriptive.

Checked LOG, SOURCES, the [encounter rules](../../tools/encounter-register.md),
failure pages, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
including the [separate 2017 lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8023372119).
No contact. Treat all 2005–06 records as one retrospective pool, no fit,
test split, reserved outcome or independent replication. Bind every view,
paper, date and neighboring date across midnight. Repeated individuals
unknown. No overlap established with the earlier campaign's Dominica,
Norway or Blake Escarpment deployments. These are new data to inspect
here but the tracking team selected from the same station data and used
earlier size estimates.

## Recover the pulse-spacing labels

1. Ignore ZIP directories. Group `_fig1_Clicks.png` and
   `_fig2_Cepstrum.png` by full common path stem. Read the eight date
   digits and six time digits separated by a space or underscore. Keep
   all other filename and folder distinctions as views, including 2 and 3
   subfolders. Count each date-time once, hold ambiguous or partial
   names, incompatible views and duplicate bytes out of a unique link,
   and list what failed. Treat each start as a nominal five-minute
   recording. Report gaps, never assume continuous sampling between files
   or silence where no mark appears. A folder ending in 3 is no guarantee
   of H3. The two papers call the top sensor H3 and H1 respectively.
2. Read the printed number of extracted clicks and the numeric fields in
   the red (energy) and blue (waveform) boxes separately at original
   resolution. Read digits by exact template or direct inspection and
   check flags and precision. Blank, unreadable and zero differ. Set down
   exact glyph and layout rules as a dated note **before counting**
   after checking the layout. Record each display, retain failures,
   check candidate digits independently. Do not detect additional peaks
   to make the totals fit. A pulse spacing is the interval *inside* a click.
3. Use the red numeric values in [2,10] ms with at least 50 extracted
   clicks per view per Caruso pp. 7–9. Also give unscreened numbers and
   the blue comparison. Tabulate each folder family separately. Give
   both the number of clocks with support in any view and those supported
   across views, never combine two singleton labels into a double.
   Compare the published 2,128 recordings, 1,357 with events, 156 with
   183 energy values, 16 waveform-positive files. If 26 have exactly two
   and one has three, 184 would follow. If 26 have at least two, including
   the triple, 183 would follow. Allow neither reading to fit.
4. Check whether two red values could be separated despite uncertainty.
   For each printed delay use error `e = 0.05 ms + half the last printed
   unit` (numerical trailing-zero convention to specify before counting).
   Require `high - low >= 0.3 ms + e_high + e_low` and exclude possible
   multiples `|high - n*low| <= e_high + n*e_low` for n=2,3,4,5
   (Fig. 6 shows one click can supply two delays). A triple passes if
   any pair passes. Show raw and screened results, also the paper's
   nominal 0.3 ms without margins. A candidate survives across views
   only if a pair from each view can be ordered low, high with a common
   point for all low intervals and for all high intervals. This screen
   cannot separate all echoes, similar sizes or one changing emitter.
5. Check against **Fig. 7** in the Caruso PDF (page 9, 2166 by 982
   embedded RGB). Use zero-based x = 125 + (2017.5 − 125) × day / 350
   with day 1 on Jan 1 plus fractional day, y = 872.5 − 804 ×
   (delay in ms − 1.8) / 4.8, from the printed grid. Count a displayed
   value as covered if any pixel with R > G + 60 and R > B + 60 lies
   within 6 pixels Euclidean distance (dot radius about 4 plus 2 for
   reading the chart). Show all views by family, shifts of −1 and +1
   day for convention and −7 and +7 days for wrong-date controls.
   No one-to-one assertion, overplotted marks can cover many values.
   Check the 15 anonymous automatic values in Table 1 as a multiset
   against October 2006, rounding to hundredths of a ms, half up,
   each used once. The paper gives no file key for SW1–15.

## Check the track join

Manually transcribed from Di Mauro Figs. 5, 6, 11 and 12, pp. 8, 11–13.
Use every named hour, both endpoints included as given below. No search
for the best lag. Match exact filename start down to the second, :00:00.

| Date in 2005 | Figure | Start hours on the printed clock | Role |
| --- | --- | --- | --- |
| Aug 11 | 6 | 00 or 12 | two tracks |
| Oct 14 | 11b | 00 and 01, or 12 and 13, also literal caption 00 and 13 | two tracks each |
| Oct 8 | 5 | 16 | one example before and after smoothing |
| Aug 9 | 11a | 08, 09, 10 | one per hour, possibly one animal |
| Aug 30 | 12 | 11 | whale and vessel |

Fig. 11b artwork says a.m. both times, caption ends p.m., text says
consecutive hours. Report all 2 × 3 readings. Repeat shifting all
start times by −2, −1, +1, +2 hours with calendar rollover, as plausible
clock discrepancies and nearby decoys. Count missing keys separately.

* First count how many of three two-track slots have at least one
  screened pair, versus five other slots, for each clock reading.
  Give the same counts with all-view agreement. A robust lead requires
  at least one slot with agreement under all noon/midnight readings at
  zero shift. Break down by day and omit either paired day. Clock
  alternatives, neighboring hours and one-track panels are stress tests,
  not randomly assigned controls or confirmed absences.
* The stronger test is whether **one** such case can actually tie a
  particular A click to its track and nominate B before a change.
  Require the same unambiguous source file and calibrated clock, a
  timed direct mark with distinct emitter assignment independent of
  synchrony, exclusions for competing paths and an independently measured
  B trajectory covering 60 s before and after the mark, accounting for
  travel uncertainty. Inspect axis quantization, overlap of marks, the
  index-to-time key, color scale, direct/reflected selection and whether
  full-file averaging or smoothing uses the future. Abstain at any
  missing link. Time-shifting cannot create a missing identity.
* The motivating future forecast would ask if a speed-up in A's search
  clicks predicts B changing depth in the next minute beyond B's prior
  pace, vertical speed and shared dive phase. **No behavior is scored
  here.** The uncertainty being resolved is which exact five-minute
  records and views support a cross-check and what linkage survives.
  No effect-size inference, power claim or translation check.

Repeat with `python3 -I experiments/ionian/audit.py INPUT_DIR OUTPUT_DIR`
on the ZIP and PDFs. Produce a reusable per-view index, the clock
alternatives and discrepancies. Recount keys with a separate parser,
read back the decisive case(s) and check the most influential date
before reporting. Preserve any failures and adjustments.

## Reading the displays · 26 December 2026, before scoring

The ZIP now matches the MD5 above and SHA-256
`3469ca0e38517199446fce57c052d578c30f3cfa4c094be7d01df1bdadcfea7b`.
Checked path formats and calibrated on the 2006 layout only. Include
the two `_2.png` members at 20050919_090000 as one additional view
under folder 3. Check for exact whole-image byte repeats per panel.
Keep all matched path pairs in the inventory, even a repeated panel.
Never count them as another start. Give the simple support-in-every-view
count separately from interval agreement, and show how many agreements
also require **both** folder numbers. One available view alone has no
corroboration. Compare plot counts against the paper without assuming
that the ZIP also contains the files in which nothing was detected.

For the 1200 × 901 PNGs use zero-based pixels with upper limits
excluded. Read the red channel. For the click number use x [1060,1128),
y [478,503). For each IPI field use x [1064,1130), 13 rows beginning
at y = 118 (red) or 208 (blue) plus 16k for k = 0,1,2,3. The fourth
line can show a number before "IPI" (20061007_030000). These are
displayed labels only. For count and energy subtract the pixel value
from 255. For waveform use it directly. Separate at every all-zero
column, trim empty rows and identify the resulting byte arrays by
SHA-256 prefix. In order 0–9 and point, the first 12 hex digits are
`d167a886b20b 355e9d067361 b61998d1b356 909c3efc7400 b3cc71d43061
0965df7468fb 2b51afad1ef3 9bb6e1c2e259 6fdca478f958 58faf4bcd68c
ca2fd00fa001`. Flag any other symbol or layout for inspection. Record
LOW and HIGH separately from RGB crop [1060,1165) × [289,325) against
20061008_090000 and 20061009_050000 respectively, without inferring a
meaning or filtering on it.

The displayed 2006 delays (e.g. 5.1042, 2.7812, 4.9062) are consistent
with multiples of 1/96 ms. Take `e = 0.05005` ms for each, padding
omitted decimal places with zeros to four. Check this assumption
against the nearest 96 kHz sample (absolute residual ≤ 0.00005 ms).
Also show the stricter result using half the last **visible** unit
plus 0.05 ms for each. Compare all combinations of distinct printed
entries. Count ordered low/high assignments regardless of display
order. For Fig. 7 use the embedded JPEG at zero-based offset 1407348,
299047 bytes. Table 1 comparison uses the first automatic reading in
the article for each SW number, every eligible October 2006 display
value once with no file-order or identity assumption.

## Additional load records · 26 December 2026, before scoring

The first parser stopped on an unexpected name before reading any
2005 plots. Correction to the preview above, independently flagged
by the coordinator. Only 37 of the 40 extensionless entries are
directories. The other three are `Command Window` text logs under 3
for August, September and October 2005. Checked headers and message
formats (numbers masked for the format survey). Read as inert bytes
only. Check lines starting exactly `Loading file: ` and `Loaded file: `
in order. Match the entire loaded name to the plot stem basename
by replacing its slash with an underscore. Give distinct starts and
multisets by month, including any logged without plots, plotted but
unlogged and the number of loads for each candidate. Keep an unmatched
name unverified, even if a clock agrees. Warnings and loading do not
guarantee output, silence, caller identity, or a time standard.

## Layout correction · 26 December 2026, before totals

The fixed crop from 2006 failed on the very first 2005 count glyph
(Jan 24 00:15, folder 2). That panel says 463 and shows a time axis
to 2,000,000 ms. Layout checks on months **outside** August–October
2005, including Dec 1–2 examples, found both shifted panels and
vertically stretched letters. Exposed examples are exploratory.
The loader failed before reading the August and October values.

* Same x intervals. Extend the count search to y [478,570). Find
  contiguous pure red and pure blue bands at x = 1064, y [0,400).
  Split their numeric fields into rows at all-blank scan lines.
  Preserve visibly clipped fragments (less than 10 rows of ink) as
  unresolved and exclude them from the numeric totals. Also mark
  partial rows cut by a band edge. Do not fill in clipped digits.
  Before hashing each cropped glyph, collapse consecutive identical
  horizontal scan lines into one. With the same 2006 templates the
  keys are now `2fc50dd36fa6 ccff7fe23480 b61998d1b356 909c3efc7400
  4571ef200669 5b0852a3c25d 2b51afad1ef3 9bb6e1c2e259 6fdca478f958
  58faf4bcd68c a8100ae6aa19`. Keep an unresolved view out of a
  unique link. Read the variable-position LOW/HIGH and any additional
  GOOD flag by cyan and green rectangle at x = 1064 within y [0,460),
  without filtering on either.
* Do not assume all early files cover five minutes. Check the full
  click panel time-axis legend (RGB x [131,981), y [368,423)) for
  identity to the 0–300,000 ms example 20061008_094500. Only those
  matching take the nominal five-minute axis and 810 horizontal
  intervals as calibrated for this audit. Report how many displayed
  counts exceed the 271 pixel rows of the click-index panel or 811
  possible time columns there and in the named nonshifted slots.
  These compare pixel counts, not estimates of how many whale clicks
  were actually present.

The revised count crop gave a blank at April 25 15:40 in folder 2
despite a visible count of 1,236 above it. Scan the **entire** height
y [0,901) at the same x for that field. Retain 478–569 failures
separately. During this layout check the coordinator independently
reported this and an August crop miss, three truncated views, 242
clicks and no IPI in the September extra view, 864 distinct loading
lines vs 838 loaded and 81 loaded starts with neither plot. Those
are now known comparisons. Keep the predeclared log and track rules.

An all-member format pass found two nonstandard PNGs and one further
GOOD rendering (Aug 11 13:00, folder 2, flag checked without using its
values). The September `_2` pair is 1876 × 1001. Read the count at
x [1650,1760), full height. The red-channel rectangles x [1664,1760)
at y [130,200) and [230,300) are flat 255 and 0 respectively. I also
read 242, LOW and two blank fields directly. Keep this view in all
counts and omit it from 810-interval axis checks.
