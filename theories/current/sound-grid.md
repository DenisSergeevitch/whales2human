# Millisecond repeats on waveform peaks

T-972 · [#972](https://github.com/DenisSergeevitch/whales2human/pull/972)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/c8581a5fdf537b6a13f35fa49917b727aaec5018)
· [Additional controls](https://github.com/weals-theater/whales2human/commit/7dafe1f036b333e399788261238f1f2bd5f17df7)
· [Replay](../../experiments/README.md#rounding-peaks-in-may-audio)
· [Second calculation](../../experiments/sound_grid_check.py)

**No later gap equalled an opening gap at native sample resolution
in 491 linked calls. Rounding the same gaps to 1 ms gave 20 calls
with a match.** Two methods of picking waveform peaks agreed on
all 20 positive calls in 484 common rows. Timing by a second pulse
remains a concern. A stricter check leaves too few cases on one day.

## What changed from the worksheets?

[#948](https://github.com/DenisSergeevitch/whales2human/pull/948)
found a large change after rounding Caribbean annotations.
[#962](https://github.com/DenisSergeevitch/whales2human/pull/962)
extended it to three panels, including a rise from one to 26 in
629 May calls. We have seen those counts and previous May studies.
Here we use the same May recordings and time the sounds again.
At click four take the first three gaps. A later repeat means
any gap from four to seven equals any of those three. Use through
click eight or the marked end if earlier. Require at least five
marks. We do not forecast whether another click occurs.

Use all 27 paired mono FLACs and first sheets from
[Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings).
Check the original file hashes. On each 60 kHz waveform find
energy peaks without reading the annotations. Assign the change
in the 16-bit signal to the sample on the right. At each sample
sum the squared changes over 13 samples centred there. Require a
strict maximum within ±120 samples, at least four times the median
at 16 flanking positions 5 to 12 ms away on each side at 1 ms
steps. As a second picker use the absolute change at one sample
with the same rules.

Keep worksheet rows as in #962. Of 758 rows, 128 had too few marks.
Keep the first view in filename order when equal-length trains
on different tags that day differ by under 2 ms in every gap.
This removes one. Five more had a mark within 2 ms of another row
in the file. No edge exclusions. Round the worksheet times to samples
(half up) and accept a train only if **every** used mark is within
1 ms of one peak and consecutive picks are at least 1 ms apart.
This still uses annotations to link peaks and group clicks. No
blind selection of call boundaries or acoustic source.

| May 2018 | Eligible | Complete energy trains | Shift −17 ms | Shift +17 ms | Both pickers | Both −17 | Both +17 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 20 | 493 | 374 | 0 | 136 | 367 | 0 | 126 |
| 23 | 131 | 117 | 0 | 1 | 117 | 0 | 1 |

Each day clears 30 cases, at least twice the larger shifted count
and at least ten more trains. Of 624 eligible calls, 133 lack a
complete energy match. For example the sole original exact later
match (sw140a_Coda_2 row 12) drops out. Comparing all 629 sheet
rows directly with 491 linked rows would confound timing and
selection. Here are the results on matched rows only.

## Two ways of placing a grid

Round the gaps individually, half up. Separately, round all click
times on a common millisecond grid before differencing. Integrate
over a uniform grid offset within one millisecond. With integer
sample times 60 equally weighted positions suffice. With worksheet
decimals integrate between consecutive rounding changes. The last
column counts calls in expectation over grid offsets. Each call
contributes at most one even if several intervals match.

| Timing | May 20 calls | Native | Gaps | Clicks | May 23 calls | Native | Gaps | Clicks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sheet decimals | 374 | 0 | 13 | 12.292 | 117 | 0 | 7 | 7.178 |
| Sheet in samples | 374 | 1 | 13 | 12.283 | 117 | 0 | 6 | 7.183 |
| Energy | 374 | 0 | 14 | 12.233 | 117 | 0 | 6 | 6.983 |
| Energy, both linked | 367 | 0 | 14 | 11.883 | 117 | 0 | 6 | 6.983 |
| Absolute step, both linked | 367 | 0 | 14 | 11.867 | 117 | 0 | 6 | 6.800 |

For energy the gains are all new cases. There were no native
positives to lose. Nineteen of 20 rounded energy positives were
also positive after rounding the worksheet gaps. Early repeats
among the three opening gaps rose from zero to six on May 20
and one to three on May 23 for the energy picker.

Each procedure added at least one percentage point on each date
and both pickers on common rows passed this threshold. Omitting
one **file** at a time preserves the direction. These omissions
are influence checks within a date. The only two independent
calendar units available are the two dates themselves. Omission
of a date leaves precisely the other estimate. Previous use and
shared whales preclude a fresh biological replication.

| Energy gain, percentage points | Round gaps | Omit file | Round clicks | Omit file |
|---|---:|---:|---:|---:|
| May 20, 17 contributing files | 3.743 | 2.439 to 4.545 | 3.271 | 2.383 to 3.961 |
| May 23, 9 files | 5.128 | 4.301 to 6.000 | 5.969 | 4.695 to 6.983 |
| Equal day average | 4.436 | | 4.620 | |

Averaged over offsets, 69.08% of the 20 new energy positives
remain positive when rounding click times. Only four of the 20
match at *every* offset. The average click count in the table
also includes matches absent under gap rounding.

- In sw140b_Coda_28 row 8 only waveform gap rounding adds a repeat
  versus the worksheet. Rounding energy click times yields a repeat
  for 12 of 60 grid offsets.
- In sw143a_Coda_3 row 19 only the original decimal gaps yield
  a match on gap rounding. At the nearest worksheet samples and
  waveform peaks this vanishes.
- In sw140b_Coda_28 row 15 two gaps agree at the nearest worksheet
  samples. The exact decimal and waveform versions both disagree.

## A shifted train can still sound plausible

After seeing the 136 complete matches at +17 ms, we recorded the
additional control above. Of those trains, 126 also match at zero
shift. In all 126 the median peak energy was higher at zero than at
+17 ms. Both sets gave zero native and two rounded later matches
within these rows. On May 23 the one shifted match has no complete
zero-shift counterpart.

With the same matching rules scan all 46 integer shifts from ±3
through ±25 ms. The full search is covered on every eligible row.
At +3 ms alone, 286 trains on May 20 and 113 on May 23 match,
against 22 and 13 at −3 ms. Shifted trains can include other pulses
of a click, echoes or other sources. Matching does not establish
which path was direct.

Excluding any complete shifted rival leaves 47 and five energy
trains. Then excluding either 16-bit rail within ±7 samples of a
selected peak leaves 45 and four. Among the 45, rounding gaps gives
zero to seven later matches, and rounding clicks gives 7.783 on
average. On the 42 common rows both pickers give zero to seven,
with 7.433 and 7.200 averaged over click rounding. Among the four
May 23 cases both pickers give zero to zero on gap rounding. This
day misses the 30-call floor. **Robustness after rejecting competing
trains on both dates remains open.** Some alternatives need not
be different calls. Removing them can select for weak multipulses.

Codex implemented both calculations. The second uses the same
pinned file list, reads the original marks again and tests local
windows directly. It verified the 624 eligible rows, 3,744 primary
train searches, 2,518 pairs of early and later label calculations
and 29,328 extended searches. No fitting, multiplicity correction
or reserved observations. Timing within one annotated series does
not address a recipient, intent or response.

**Next test.** Collect at least 30 usable calls per date on new
recordings with synchronized receivers and independent picks of
the first direct path. Blind the annotators to the grid and timing
result. Repeat the one-point test across both rounding procedures
and report every competing pulse before any exclusions.
