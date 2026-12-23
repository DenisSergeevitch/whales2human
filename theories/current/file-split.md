# A held recording file differs more than a random sample of the same lengths

T-805 · [#805](https://github.com/DenisSergeevitch/whales2human/pull/805) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan da47bb5](https://github.com/weals-theater/whales2human/commit/da47bb548ede4fc277d313af380bf3ddfd1678f9)
· [Replay](../../experiments/README.md#holding-out-a-mediterranean-recording-file)
· [Independent calculation](../../experiments/file_split_check.py)

## Why keep files together?

Imagine splitting a day's repertoire into a test file and the remaining
calls. The observed type mix in that file differed more from the rest
than when drawing the same number of three-click, four-click and longer
calls at random. The mean distance was **0.543891 versus 0.419920**.
This supports keeping whole recordings together in evaluations of this
catalogue. It leaves the reason for the file differences open.

The [earlier screen](https://github.com/weals-theater/whales2human/tree/ff9670debe3c948ea4f1abb9b37c82a9af52d2dd/experiments/interval-atlas/med)
found 0.560472 versus 0.344828 with 199 random splits per file. The
random samples could have had different lengths from the held file.
This was one selection from many questions. We kept the same data and
prespecified the comparison below after seeing that result.
[#782](https://github.com/DenisSergeevitch/whales2human/pull/782)
tests whether types recur across surveys. Here we ask how much type
frequencies vary **within** a repertoire on the same date.

## Hold the number of clicks fixed

Use [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects).
Of 5,291 unique coda IDs, one (5649, CSV row 4382 including the header)
has a nonpositive interval. The remaining 5,290 have 40 type labels,
each specific to one click count. For each file compare its type
proportions with all remaining codas of the same repertoire, date and
area. Total variation (TV) is half the sum of absolute differences in
these proportions. Zero means equal proportions and one means no
shared type.

Of 357 files, 103 failed the minimum of three held codas and five left.
Across the remaining 254 files the exact mean without matching lengths
is 0.344245, close to the simulation. In three of these splits no
length had two types and calls on both sides. This leaves **251 files**
with 4,355 held codas, 64 area-date groups, 62 calendar dates and 15
years. The files reuse comparison codas. They are dependent splits.

For a type with K of N calls at its length, draw the observed number
of that length from the pool without replacement. Its held count X
has a hypergeometric distribution. With h held calls and r remaining
across all lengths, average |X/h − (K−X)/r| over that distribution.
Sum across types and divide by two. This gives the exact conditional
mean without assuming type counts are independent. Average over files
per area and date, then area-date groups per year, then years equally.

| Comparison | Files | Years | Observed TV | Matched TV | Excess |
| --- | ---: | ---: | ---: | ---: | ---: |
| Informative files | 251 | 15 | 0.543891 | 0.419920 | 0.123971 |
| Balearic Islands | 149 | 14 | 0.521717 | 0.381689 | 0.140029 |
| Hellenic Trench | 102 | 7 | 0.646131 | 0.537919 | 0.108212 |
| Same recorded position | 177 | 15 | 0.532020 | 0.423211 | 0.108809 |

The matched mean exceeds the unconditional 0.342288 on these same 251
files. Length composition thus accounts for part of the original gap.
The remaining excess exceeds the planned 0.05 threshold. All single
year omissions gave 0.102989 to 0.134690. Resampling 15 whole years
9,999 times gave a central 95% interval of **0.0804 to 0.1776** for
the excess. Resampling calendar dates within each sampled year too,
keeping same-date areas together, gave 0.0746 to 0.1880. These intervals
describe variation in this selected catalogue. The screening process
and shared animals across years are outside both calculations.

## Where did it fail?

Of 251 files, 196 exceeded the matched mean and 55 fell below. In
2015 all four splits came from one area-date and averaged **0.137341
against 0.163439**. The other 14 years showed positive mean differences.
The file starting at CSV row 1554 gave 0.218391 versus 0.349801.
The one starting at row 1603 had no shared types, 1 against 0.280907.
The script reports all years and writes each eligible case to local
output.

Requiring an identical published position gives 177 informative files
on 50 dates, of which 131 exceed the conditional mean. The excess is
positive in both areas. All 102 Hellenic comparisons recur, so this
sensitivity largely changes the Balearic subset. Coordinates can be
coarse. The calculation cannot separate recording practice, segmentation,
different animals, a shared activity or the way labels were fitted.
No direct paths, listener identities, movement or temporal ordering
are inferred.

An independent implementation uses one minus the common probability
mass and successive probability ratios. It checked all 254 original
and 180 same-position eligible splits within 1e−11. This verifies the
calculation on the same data. The next comparison needs other sessions
with known animals and labels fitted outside the evaluation dates.
