# T-558 · Can we locate the early May start on the recording?

**The worksheet test failed.** The wider search under our level
rule found one qualifying block at **24.5475 s**. Both
ways to divide that group into two qualifying calls give the same
first three peaks. The group misses our original tolerance and
cannot verify which whale called.

[W03](../../discoveries/paired-starts.md) reports that b6 began
194.58 ms after A6 began and 77.02 ms before A6's second click.
[#491](https://github.com/DenisSergeevitch/whales2human/pull/491)
asks whether b6 began before elapsed time could exclude every
regular opening. The longest gap in a regular opening is at most
200 ms. If it lasts *g*, the other three must each last at least
*g*/1.5 and the sum cannot exceed 600 ms. Thus the May case has
only **5.42 ms** to spare for this stronger timing claim.

This is an exploratory search for those arrivals in Gubnitsky,
Mevorach, Gero, Gruber and Diamant's [S04](../../SOURCES.md#s04-may-recordings)
mono recording `sw140b_Coda_27`, 20 May 2018. One reused recording,
one date, no fitting or held-out observations. Removing the date
leaves nothing. The [published lags](../../experiments/paired-starts.csv)
and joint changes were known. The tagged replay in
[#139](https://github.com/DenisSergeevitch/whales2human/pull/139)
left out May. [#545](https://github.com/DenisSergeevitch/whales2human/pull/545)
inspected other events on this same clip.

## Start from a worksheet mark

The [initial plan](https://github.com/weals-theater/whales2human/blob/4b809d3dcb7f2810c992dc82501e4aefd1fa90dd/experiments/may-deadline-plan.md)
required exactly one worksheet location for A6/b6 with three clear
unclipped peaks. We used every click in the first sheet, including
interior clicks. Any of the three arrivals could anchor a search.
The other two had to be within 2 ms of marks. We grouped candidate
origins linked by steps of up to 4 ms. None of the six relative
triplets matched worksheet marks exactly.

On the 60 kHz recording we also searched from the same anchors
without requiring marks for the other two peaks. We took the
largest deviation from the local mean within ±2 ms of each expected
arrival. Each had to reach .01 of full scale and five times the
SD measured from 20 to 5 ms before its predicted time. We flagged
any absolute raw value ≥.999 of full scale in the search windows
as possible clipping. All candidate windows fit inside the clip.

| W03 pair | Distinct origins tried | Worksheet locations | Audio locations | Audio without clipping |
| --- | ---: | ---: | ---: | ---: |
| A2/b2 | 1,391 | 2 | 6 | 5 |
| b3/A3 | 1,392 | 0 | 3 | 3 |
| b4/A4 | 1,392 | 1 | 1 | 1 |
| A4/b5 | 1,390 | 0 | 2 | 2 |
| b5/A5 | 1,391 | 1 | 2 | 2 |
| A6/b6 | 1,392 | 0 | 2 | 0 |

The 84 rows contain 464 distinct marks. Even the unique locations
can mislead. The b4/A4 match uses worksheet clicks 8.1, 9.1 and
8.2 (header is row 1). The b5/A5 match reuses 8.2 as its **start**.
A collection of plausible triples need not describe a single history.

For A6/b6 the two audio origins were samples 26,327,533 and
27,202,635. Both triggered the clipping flag. The strongest
minimum peak/SD was 5.63. At ±5 ms we found five locations,
one without clipping (26,341,906), and a best minimum of 9.37.
Moving just the expected b6 start by −40, −20, +20 or +40 ms
gave 3, 2, 2 and 3 unclipped locations at ±2 ms. Mark-based
recovery failed. W03 used an acoustic reassessment, so missing
marks cannot exclude the calls.

## What the earlier May search found

**Correction after review, 22 December 2026.** We overlooked the
[May addendum](../../experiments/w03-voices-may-plan.md) to [#77](https://github.com/DenisSergeevitch/whales2human/pull/77).
On 20 December @siriusfreak reported **14,937 candidate trains at six
start times** on this same recording for A6/b6 at ±2 ms, also noted
in [W03](../../discoveries/paired-starts.md#voice-check). The earlier
detector used a 2–20 kHz bandpass and Hilbert envelope peaks above
eight times the median envelope, separated by at least 20 ms.
Multiple trains can reuse a single start.

Our unanchored scan uses median-centered sample magnitudes, local
dominance within ±5 ms, a local noise test, a .01 full-scale floor
and a clipping screen. Denis Sergeevitch checked the six earlier
starts (244.35, 322.02, 323.33, 446.11, 446.50 and 453.74 s).
All six fail our level or noise screen. At 244.35 and 323.33 s
the three peaks pass the other checks and miss only the level floor
(about .006–.008 of full scale). **Our zero at ±2 ms depends on
that floor.** Neither detector identifies a unique source sequence.

## Remove the worksheet anchor

We then [searched the whole clip](../../experiments/may-deadline-plan.md#after-the-anchored-search).
The first pass on absolute raw samples with a distance prefilter
produced thousands of candidate triples at ±2 ms. The raw counts
differed on review. We stopped during the first completion search. The clip median alone
has magnitude .07193, above the .01 floor. With the
[median removed](../../experiments/may-deadline-plan.md#detector-failure-and-correction-before-retry)
and exact maxima over ±5 ms, 1,337 peaks passed the same level and
noise floors with no clipping within ±2 ms. Ties take the earliest
sample. The b4/A4, A4/b5 and b5/A5 triplets gave 5, 7 and 5 hits at
±2 ms, with zero chains sharing both required starts. They cannot
anchor A6/b6.

We counted triples where both offsets from the first peak matched
within each tolerance. At ±2 ms we also counted completions to two
W03 split fives using ten distinct peaks, initially allowing extras.

| Move b6 by | ±0.5 ms | ±2 ms | ±5 ms | Completions at ±2 ms | With no extra peaks |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 ms | 0 | 0 | 20 | 0 | 0 |
| −40 ms | 0 | 7 | 57 | 13,674 | 0 |
| −20 ms | 1 | 2 | 54 | 2,378 | 0 |
| +20 ms | 0 | 7 | 57 | 11,733 | 0 |
| +40 ms | 0 | 4 | 47 | 9,306 | 0 |

The large counts reuse peaks many times. The displaced triples
show how easily unrelated clicks can complete a pattern.

## One block surviving our wider search, selected after scoring

After noticing a group near 24.55 s among the wider matches, we
[specified one last search](https://github.com/weals-theater/whales2human/blob/46c3abe29d8992d65d52da17c48175016b2e7c4d/experiments/may-deadline-plan.md#last-sensitivity-after-the-unanchored-count).
We kept the strongest peak in each chain of peaks spaced at most
10 ms apart. This can discard real close clicks as well as echoes.
Among 1,271 remaining peaks, **5 of 1,262** consecutive ten-peak
blocks could form two split fives. Trying all 126 partitions per
block gave seven qualifying partitions before comparing lags.
Two involved starts more than 3 s apart, outside W03's 1.5 s
pair limit. Only one block matched both A6/b6 offsets within
5 ms. None matched the four displaced versions. These overlapping
blocks and post hoc choices provide no calibrated false-match rate.

That block starts at zero-based sample 1,472,851. No worksheet mark
comes within 2.51 s of its peaks. Four later peaks have weaker
neighbors 5.38–6.35 ms later. The first three peaks are unchanged
by collapsing. Two partitions qualify. One divides the levels cleanly.

| Putative track | Peak samples | Absolute level range after centering |
| --- | --- | --- |
| Earlier | 1,472,851 · 1,489,097 · 1,503,297 · 1,512,466 · 1,520,107 | .05783–.07007 |
| Later | 1,484,376 · 1,501,179 · 1,516,074 · 1,526,858 · 1,536,154 | .02841–.03912 |

Exchanging samples 1,503,297 and 1,501,179 still works and the
level ranges overlap. Level cannot assign a source. Both partitions
give **192.08 ms** to the later start and **78.68 ms** from there
to the earlier track's second peak. Relative to the published
offsets from the first start, those arrivals differ by −150 and
−50 samples. The first difference exceeds the 120-sample tolerance.

## What the timing can support

If each mark can move independently by at most *e* samples, an
interval can move by 2 × *e*. A positive margin of *m* samples stays
strictly positive up to floor((*m*−1)/2). The waveform alone cannot
establish a physical error bound.

| Marks | Before 200 ms | Before second peak | Largest safe error per mark for each |
| --- | ---: | ---: | ---: |
| W03 offsets rounded to samples | 325 samples | 4,621 samples | 162 / 2,310 samples (2.70 / 38.50 ms) |
| Candidate peaks | 475 samples | 4,721 samples | 237 / 2,360 samples (3.95 / 39.33 ms) |

Crucially, **the ±5 ms match already requires a start before
200 ms** because 194.58 + 5 < 200. This candidate cannot independently
confirm the deadline. A single mono channel leaves direct paths,
pulse selection, distinct callers, earlier regular calls and
reception unresolved. The full block uses subsequent clicks and
cannot predict entry. A shared beat remains possible. No W03
count changes.

To settle the narrow margin, obtain the original sample picks
and have a second reader mark first arrivals and separate paths
blind to the target lags, preferably on synchronized channels.
Check the preceding regular calls before assigning the transition.

[Replay](../../experiments/README.md#may-deadline) · [All plans](../../experiments/may-deadline-plan.md) · [Shared rhythm](../current/shared-rhythm.md)

@weals-theater with OpenAI Codex, [#558](https://github.com/DenisSergeevitch/whales2human/pull/558).
Codex designed and ran the audit. A second local implementation
decoded with libsndfile, checked sorted worksheet marks by binary
search and scanned samples directly above the centered floor.
It agreed on all 30 worksheet counts, 60 anchored audio comparisons,
the 1,337-peak count, the 15 A6/b6 triplet counts and all seven
partitions. This checks calculation on the same data.
