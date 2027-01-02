# Does one observed non-target peak induce an isolated group?

[#2186](https://github.com/DenisSergeevitch/whales2human/pull/2186)
maximized confidence over competing seven-mark sets in 2005.
A subsequent local audit found that 15/16 and 14/16 newly issued
single-row splits isolated one newly inserted peak. [#1480](id-clutter.md)
studied interruptions and [#1561](id-stitch.md) linked local assignments.
Here intervene on one of seven positions without using model scores to
choose a replacement. No audio synthesis, caller labels or new rule.

## Support and selection

Reuse the unclipped [#2166](https://github.com/DenisSergeevitch/whales2human/pull/2166)
cases and opposite-corpus full [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
gate only. Remote has 97 singles in 24 files and 281 doubles. S04 has
60 singles in 13 files and 83 doubles, but one day supplies 57 singles.
First reproduce all 537 unmodified probabilities and issued flags.
Do not score S07. Do not select only previously withheld cases.

For each single take all absolute local maxima between first and last
target after the same fourth-order forward/backward Butterworth
3–20 kHz filter on the native channel-one file. Require >10 ms from
every worksheet mark including the one to be replaced, valid 10 ms
cuts from −2 ms and no clipping at .999, constant cut or exact reuse
of a target cut. Greedily take up to ten in descending filtered
height with >10 ms separation and earlier ties. Preserve this number
and the unsuppressed eligible count.

Primary paired comparison replaces the fourth mark with the single
strongest available peak versus the original seven marks. Keep the
column in position four. No position feature. As controls average all
seven possible deleted positions equally per case with that same
peak, and use the exact expectation over uniform choice among the
first ten at position four on cases with ten options. Repeat strongest
on that subset. For received-level control at position four select
the closest demeaned raw RMS in dB among those ten (or fewer if
necessary), earlier ties. Require absolute difference <=3 dB and show
paired original and strongest on that same support. No signal rescaling.
Report unsupported trials, duplicate peak use across windows and
first retained single per file. No model-based selection.

## Fixed outcomes

Primary outcome is a gate issue whose unique spectral partition
isolates the replaced position in a 1+6 split. Compare to issuing and
isolating the original fourth mark. Count all issues, new issues,
losses and exact substituted-position isolation before thresholding.
Show file, date or undated #2166 block and block omissions. Use one
vote per window. For both panels require >=30 supported examples,
a >=10 percentage point increase in issued isolation and positive
gains after every block omission. For the <=3 dB control require
>=20 matched cases per panel and a positive gain on each to claim
the effect persists at comparable level. Otherwise distinguish a
stress test from evidence beyond level.

Separately count lost correct and wrong proposals if every 1+6 split
were withheld on unmodified two-row cases, including recovery among
actual 1+6 doubles. No threshold change or classifier refit. This
is a descriptive cost diagnostic only. Non-target peaks may include
unlisted calls, multipath and other sounds. The substituted seven
positions have no guaranteed source labels.
