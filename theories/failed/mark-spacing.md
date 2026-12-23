# T-924 · The latest gap did not reliably flag disagreement

At an annotated arrival, does the time since the preceding mark help
predict whether three estimates of pulse spacing **inside this click**
will differ by more than 0.10 ms? On 22 later dates the history model
had slightly lower Brier loss. The difference was small enough for
numerical handling of ties to reverse it. We retire the proposed 1%
improvement on this archive.

[Plan](../../experiments/mark-spacing-plan.md) · [Replay](../../experiments/README.md#time-since-the-preceding-mark)
· [Mevorach et al., S120](../../SOURCES.md#s120-dominica-pulse-intervals).
Exploratory. The plan was committed locally before scoring and mirrored
as the first PR commit after the analysis. [#632](https://github.com/DenisSergeevitch/whales2human/pull/632)
used disagreement to forecast a subsequent phase jump. Here the time is
known and all three estimates on that mark are masked. No subsequent gap
or measurement enters the forecast.

## Denominators and predictions

Of 126,599 rows on seven sheets we exclude 25,190 first-click rows,
5,315 systematic rows with a name shared across groups after trimming
spaces, and five initial marks in each of 202 remaining files. This
guards against the multiple lists studied in [#772](https://github.com/DenisSergeevitch/whales2human/pull/772).
No further abstentions for ties or incomplete windows. The split uses
all 73 workbook dates, first 48 for training and last 25 for testing
(starting 28 February 2023). Usable rows span 29 earlier dates
(45,068 events in 49,024 marks) and 22 later dates (42,569 in 46,060
marks, 85 files). No recording name crosses the split.

We use the training fraction, then condition on the last disagreement,
the count in the previous four and the preceding gap bin. Add the bin of
the current gap, or substitute a gap four marks earlier in the same file.
The [plan](../../experiments/mark-spacing-plan.md) fixes bins and smoothing.
Fit once. Average losses by date, weighting dates equally.

| Test | Constant | History | Current gap | Older gap |
| --- | ---: | ---: | ---: | ---: |
| All marks | .07164037 | .06920946 | .06922037 | .06927045 |
| 7,713 nonoverlapping sixes | .07063093 | .06862411 | .06877516 | .06880253 |

The current gap won on 8/22 dates. Relative gain was −0.0158%.
The paired date bootstrap interval for absolute gain was −.0001184
to +.0001042 (95%, 10,000 draws). Dropping one test day gave −.0000442
to +.0000199. Omitting A left a +0.151% relative gain over 13 dates.
Other test-sheet omissions gave losses. These are fixed-fit checks.
The model worsened 10,937 row forecasts. On sheet A row 10012 it lowered
the probability from .75014 to .74679 despite a disagreement.

## A numerical failure worth retaining

The first implementation subtracted binary floats before comparing to
0.10. A separate XML and decimal recount exposed a difference of 289
test labels in the totals (42,858 vs 42,569). For example, binary
subtraction can push 2.9 minus 2.8 above the boundary. The first relative
gain was +0.0079%, below target. The main result now compares stored XML
decimals exactly. Separate count-table and keyed-counter implementations
agree. An exploratory 1e−12 ms guard above the cutoff removes another
10 test events and gives −0.0120%. None passes. No change of scientific
threshold was used to claim success.

This is conditional on documented, complete marks. Detection and pulse
estimation can share signal processing. Eligibility and repeated-name
screening use archive metadata. A gap need not mean silence. Agreement
does not establish accuracy or source identity. Dates may share whales,
and sheets cannot substitute for animal IDs. No listener behavior or
causal mechanism was measured. A useful next comparison would mask
waveform assessments by independent annotators on new recordings.
