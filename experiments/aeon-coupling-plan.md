# Plan · Does the 2 ms push between foraging whales repeat in the Gulf of Maine?

@yesetsissenov with Claude Code (Opus 5.6) · parents: [T-1171](../theories/current/side-by-side.md), [#1545](https://github.com/DenisSergeevitch/whales2human/pull/1545) · 23 December 2026 · **no push between two whales at the same moment was measured in any file of this recorder, development included**

> **Frozen, not scored.** All numbers here are from development. The rules below do not change any more.
>
> **Corrected on 23 December, after review and before any score:** at the distances that the bearings suggest, a push of 2.2 ms is seen in **0.94 / 0.79** or **0.87 / 0.62** of data sets, not in 0.96 / 0.81 or 0.90 / 0.70 as the fourth line below says. The first is no longer over our bar. [What changed](#amendment-of-23-december-2026-after-review-and-before-any-score). The rules and the reading are as they were.
>
> - **The test is strict.** Whales that never met pass in 2.0% and 0.7% of data sets on the two halves, not in 5%.
> - **A push of 2.2 ms is seen in 0.97 of data sets if the whales are within 3 km, and in 1.00 at 1 to 10 km.** Without any one encounter: 0.86 and 0.93. Our bar was 0.80.
> - **Beyond 10 km it is not:** 0.54 and 0.27 at 10 to 20 km. Many whales seem to be that far. With the distances that the bearings suggest, the share is 0.96 / 0.81 or 0.90 / 0.70, by the speed assumed.
> - **So a positive result will count, and a miss will say nothing about whales beyond 10 km.**
> - **The search over 14 s of travel time was chosen on development, after the power of a search over 4 s was known.** Then everything was run once more with new random numbers. [Both tables](#what-the-test-can-detect-development) are below.

## Amendment of 23 December 2026, after review and before any score

*Written before its new numbers were computed. Held-out files stay unscored. No rule of the method, the comparison or the reading changes.*

The bands of the two mixed columns overlap ([@abarsegov's check](https://github.com/abarsegov/whales2human/blob/7d1926201481bc35f35765eb3b0e058c80cf5e33/experiments/aeon-range-review.md)), so they do not hold the shares of whales that the bearings suggest. Planned now, on development files only:

- **Two new runs of pushes, 3 to 10 km and 20 to 60 km,** with the 12 layouts, sizes and seed 24 of the last run.
- **New mixtures from bands that do not overlap.** 1 m/s: 0.3 to 3, 3 to 10 and 10 to 20 km in 10, 57 and 33% of files. 1.5 m/s: 3, 43 and 54%. Reported beside it for 1.5 m/s, because the fit puts 16% beyond 30 km: 3, 43, 38 and 16%, the last at 20 to 60 km.
- **The range is drawn 20 times for every layout,** not once. All mixtures, old and new, are given this way. 1,000 data sets a cell, as before.
- The new mixtures replace the old ones as the likely case, whatever they show.

*Everything from here to the next heading was written after the runs.*

| 2.2 ms, p ≤ 0.05 / also without any one encounter | 1 m/s | 1.5 m/s | 1.5 m/s, 16% at 20 to 60 km |
| --- | ---: | ---: | ---: |
| First published: overlapping bands, range drawn once | 0.96 / 0.81 | 0.90 / 0.70 | |
| The same bands and shares, range drawn 20 times | 0.95 / 0.83 | 0.90 / 0.68 | |
| The same, 10 to 20 km in place of 5 to 20 km, drawn 20 times | 0.97 / 0.83 | 0.90 / 0.67 | |
| **Bands that do not overlap: the likely case from now on** | **0.94 / 0.79** | **0.87 / 0.62** | **0.78 / 0.46** |
| The same for a push of 1.5 ms | 0.18 / 0.05 | 0.15 / 0.03 | 0.10 / 0.02 |

| New bands alone | 1.5 ms | 2.2 ms | 4 ms |
| --- | ---: | ---: | ---: |
| 3 to 10 km | 0.39 / 0.16 | 0.99 / 0.93 | 1.00 / 1.00 |
| 20 to 60 km | 0.00 / 0.00 | 0.00 / 0.00 | 0.03 / 0.00 |

A share from 1,000 data sets is uncertain by about 0.03 either way (95%).

- **The likely case is weaker than we wrote.** 0.79 is at our bar of 0.80 and no longer over it. At 1.5 m/s the test falls short.
- **The shares are weights of files, not of whales.** In the old mixtures 78% and 64% of the simulated whales were within 10 km, not 67% and 46%, and 23% and 13% within 3 km, not 10% and 3%. In the new ones the shares are those of the fit at 3 and at 10 km. All whales of a file still share one band, and real files may mix them.
- **Beyond 20 km the test sees nothing,** not even most pushes of 4 ms. The fit puts 1% (1 m/s) or 16% (1.5 m/s) of tracks there, with wide limits (0 to 32% and 5 to 33%). The first version of this plan did not say so.
- **Why 10 to 20 km once looked better than 5 to 20 km in the mixture (0.86 against 0.81):** chance. The range of every layout had been drawn once for all 1,000 data sets. That draw gave the 5 to 20 km layouts less of the push than their share and the 10 to 20 km layouts more. In 400 other draws the difference is on average the other way, and 6% of them favour 10 to 20 km as much. With 20 draws both give 0.83.
  *(24 December, after review: the 6% came from a side calculation that was not saved here. Now [a command](#commands) gives it from the committed tables. It compares how much of the planted push the score receives, not the share of data sets that pass.)*

  ```
  last band push:5:20: 8.61 by the draw of --copies 1 (seed 6); 400 other draws (seeds 1000 to 1399) 8.68, sd 0.46
  last band push:10:20: 9.04 by the draw of --copies 1 (seed 6); 400 other draws (seeds 1000 to 1399) 8.50, sd 0.47
  push:10:20 minus push:5:20: +0.43 by seed 6; other draws -0.17, sd 0.40; as high as seed 6 in 25 of 400 (6.2%)
  ```
- **The reading does not change.** It rests on the bands within 3 km (0.86) and 1 to 10 km (0.93), which are no mixtures. Both were counted again with the same result, and one of the 12 layouts was computed again from the click tables on another machine and equals the stored one exactly.
- **What is now here:** [output of every step](aeon-coupling-dev/output.txt), [p of each simulated data set](aeon-coupling-dev/each.csv.gz), the sums per file for 2.2 ms (`push-*.csv.gz`), [never-met sets](aeon-coupling-dev/never.csv) and [those with pauses](aeon-coupling-dev/pauses.csv) by encounter, the [sound control](aeon-coupling-dev/sound.csv.gz) by whale, the [844 tracks](aeon-coupling-dev/turns.csv), and a [SHA-256 for each of the 7,229 click tables](aeon-coupling-tables.csv). Six development recordings scanned anew gave the listed sums.
- **Not here:** output of the levelled score, of the first look at 14 s, and of the run without the richest encounter. Nothing in the reading uses them.

## Question

Off Hawaii, the moment of one foraging sperm whale's click seemed to shift another's next click by about 2.2 ms ([T-1171](../theories/current/side-by-side.md), p = 0.010, or 0.083 in a stricter recount). #1545 prepared the same test off the south-eastern United States and ended as a result about methods: its old score could not see a push made at the whale. **Does the push appear at a third place, with a score that can?**

- **Caller and recipient:** A and B, two direction tracks at least 15° apart. Every pair counts in both directions.
- **Prediction:** where A's click cycle stands when B clicks changes the length of B's next interval, against its last one.
- **Strongest rivals:** echoes, two whales of nearly the same pace, pauses that both share, and a comparison that is too narrow.

## Data

[AEON](../SOURCES.md#saeon-aeon-4-channel-bottom-recorders-gulf-of-maine), Northeast Channel, 244 m deep, January 2022 to April 2025: 82,503 four-channel files (5.2 TB) from NOAA's public bucket. No page or open pull request here had used AEON when this was written.

- **Split, from dates alone:** blocks of 28 dates; of every three in a row, one drawn at random is for development. At each change of side 7 dates are dropped and not opened again (37 of their files had been opened before). It was committed before we opened anything new (`f111989dd`, [every date](aeon-coupling-dates.csv)). Encounters join dates up to 2 days apart, so none can lie on both sides. The self-test checks this.
- **Main test: 545 dates of which none of our studies had opened a file, before or after the split.** On 148 further held-out dates other studies of ours had opened a file (second-site look, species check, search for codas, slow clicks), never to compare two whales at the same moment. Rule: such a date leaves the main test, whatever was looked at. They are not in the [list of files](aeon-coupling-files.csv). They share encounters with the main test, so they would not be a separate confirmation.
- **Register of opened dates.** Its check of this split ends: "RESULT: clear by the register; lists it does not hold are named in report.md".
- **What went wrong.** We began to scan held-out files before we had run that check. It then said STOP, because another study had reserved the same dates, and the scan ran on for about ten minutes. By then about 280 of the first 560 dates of its queue were scanned. That study has since ended with no test planned, and its reservation was withdrawn. The scan of the never-opened dates was then finished. It keeps click times, levels and directions only.
- **Held-out files so far:** click tables, counts of single tracks, and the species check. No pair of whales was formed, real, turned or planted. The tables stay sealed.
- **Development so far:** real pairs were counted and their information summed, with B's own changes set to zero. No beat or score of a real pair was computed.

| | Development | Held out, main test |
| --- | ---: | ---: |
| Dates, files | 323, 21,485 | 545, 38,266 |
| Files with two tracks 15° apart (these are used) | 2,278 | 4,951 |
| Minutes with two or more tracks | 7,821 | 17,722 |
| Ordered pairs of tracks, 15° or more apart, by minute | 21,416 | 52,128 |
| **Usable pair-minutes** | **about 7,700** (whales of a file turned against each other) | **about 19,000 expected** by the score below |
| Encounters with pairs | 20 | 54 |
| **Largest encounter** | **45%** of the information (25 July to 14 August 2024) | **38%** of the ordered pairs (9 August to 14 September 2023) |
| As many as so many equal encounters | 3.4 | 5.1 |

Tracks still include echoes here ([by month](aeon-coupling-supply.csv)).

## Are these sperm whales?

**Yes for the trains we use, as far as sound alone can tell.** Nobody saw the animals, and the archive publishes no detections.

- **Published:** usual clicks were densest "at the mouth of the Northeast Channel into the Gulf of Maine" in a survey of 2016 ([Westell et al. 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9546825/)). A sperm whale in 160 m of water in the Gulf clicked every 0.7 s ([Tran et al. 2014](https://doi.org/10.1121/1.4874601)).
- **Sound:** the recorder also saves one minute at 512 kHz beside each file. The clicks peak at 4 to 8 kHz and hold nearly nothing above 16 kHz. That excludes dolphins and beaked whales as the source of these trains.
- **Pace:** median interval 0.49 s (middle half 0.43 to 0.58), drifting smoothly. No train is clockwork, so no sounder or pinger.
- **Not settled: pulses.** Clicks of one date share a pulse spacing (p = 0.0001 against shuffled dates), as in one whale's head. A second, separate check could not tell pulses from echoes. We do not count pulses as support.
- **Remaining rival:** pilot whales, for faint trains at 0.35 to 0.45 s.

**Rule per file** ([aeon_species.py](aeon_species.py)), from the 512 kHz minutes beside it: *clear*, *likely* or *thin*. Held out, of the 4,951 files 3,408 are clear, 1,530 likely and 13 thin. The thin ones are not used. In development 831 are clear, 383 likely and none thin; 1,064 files whose pairs gave nothing usable were not graded and are kept, so that both sides follow one rule.

## Method, step by step

Written so that a stranger's program gives the same numbers. The check table at the end of this section holds answers to compare with. All limits are compared in whole numbers.

**1. Clicks.** The detector of T-1152 ([acoustic.py](adeon-onsets/acoustic.py)), called by `clicks()` in [aeon_coupling.py](aeon_coupling.py), gives a table per file. A row holds: time in s (a whole number of samples at 16,000 a second; from here on, time means this whole number), level in dB over the noise, ratio of the 1 to 4.5 kHz band over the 6.5 to 7.8 kHz band in dB, one unused column, and the direction as three numbers. The detector keeps the loudest peak within ±128 samples (8 ms).

**2. Tracks.** Take the clicks in order of time. A track is alive if its last click is at most 192,000 samples (12 s) old. A click joins the alive track whose running direction is nearest, if nearer than 6.5°; otherwise it starts a new track. A joining click changes the running direction to 0.85 × old + 0.15 × new, scaled to length 1. Tracks are numbered in this order: first those that ended (in the order in which they are found dead, checked at every click), then those alive at the end. Several found at once go by their first click. Keep tracks with 18 clicks or more whose median ratio is 6 dB or more. This is judged before repeats are dropped.

- *Direction by 10 s:* for each stretch of 160,000 samples from the start of the file, the median of each of the three numbers over the track's clicks there, scaled to length 1.
- *Repeats:* then drop each click that comes at most 480 samples (30 ms) after the click before it in the track, whether or not that one is dropped itself.

**3. Regular intervals.** Interval k runs from click k to click k + 1. It is compared with m, the median of intervals k − 5 to k + 5, k included (fewer at the ends of the track; the median of an even count is the mean of the middle two). It is regular if it differs from m by less than a quarter of m, and m is more than 4,800 and less than 32,000 samples (0.3 to 2 s).

**4. Changes.** Click k has a change if intervals k − 1 and k are both regular: c = ln(interval k / interval k − 1). Minutes are stretches of 960,000 samples from the start of the file. In each minute with at least 15 changes of a whale, by the time of click k: subtract the median change; the spread is 1.4826 × the median of the absolute values; if it is over 0.004 the minute is *measurable*, e = that difference divided by the spread, cut at ±4, and the unit is u = 1000 × spread × the median of the intervals k of these clicks in s (so u is in ms).

**5. Echoes.** Two trains a and b repeat each other in a minute if one lag fits at least a fifth of the clicks of the sparser one. Take all pairs of clicks, both in that minute, with |b − a| ≤ 48,000 samples (3 s). For each drift of −6 to +6 ms/s in steps of 0.1, subtract drift × (time of b) from b − a. They are echoes if for some drift a window of 80 samples (5 ms, both ends included) holds a number of such pairs that is at least a fifth of the clicks of the sparser train. Under five clicks in either train there is no echo. Tracks are taken from the most clicks to the fewest (after step 2, ties by number). A track is dropped if it repeats a kept track (that one as a) in at least half of the minutes in which both are measurable; without such a minute it stays. Tracks without a measurable minute are dropped too. The rest are the whales of the file, numbered as in step 2.

**6. Memory.** For each date, over all whales of its files in the list with the same split that are not graded thin: M(g), for g = 0 to 6, is the mean of e(k) × e(k + g) over all clicks k of that date, taken together, where both have a change in the same measurable minute. g counts places in the train.

**7. One ordered pair, A acting on B.** Done for a given place of the two trains against each other.

1. For each click of B find the nearest click of A (the later one if two are equally near). If they are at most 128 samples apart, the one with the lower level is deleted, or A's if the levels are equal. All these decisions are taken before anything is deleted. This is what the detector does to real pairs. If either train has fewer than 18 clicks left, the pair gives nothing.
2. Steps 3 and 4 are repeated on what is left. A minute of B counts if it is measurable, passes the rules 3, 4 and 6, and has at least 15 changes left (rules 5 and 7) at one lag or more. All other minutes are skipped and only add to m in rule 11. "Clicks" below are the clicks that rule 1 has left.
3. *Angle:* over the six stretches of 10 s of the minute, take the angle between B's direction there and A's direction in the stretch (each from its start up to, not including, its end) that holds the middle of B's stretch on A's own clock. The mean over stretches where both exist must be at least 15°. If there is none, the minute is left out.
4. *Pace:* a and b are the medians of the regular intervals of A (as moved) and of B that start in the minute. Left out if either has none, if 20 × |b − a| < a, or if 4 × b ≥ 7 × a. (Pairs of nearly equal pace, or twice the pace, look coupled without any push.)
5. *Together:* a change of B at click k is left out if a click of A lies at most 240 samples (15 ms) from B's click k − 1, k or k + 1.
6. *Echo:* the two trains must not repeat each other in the minute (step 5, A as a).
7. *Place in A's cycle,* for each lag L = 0, 0.2, … 14 s (3,200 samples a step, 71 lags): q = time of B's click k − L. Let j be the last click of A with time ≤ q. If A has a click after j and interval j is regular, the phase is φ = 2π (q − time of j) / interval j. Otherwise this change is not used at this lag.
8. At each lag with at least 15 changes left (n of them; with fewer, D = I = 0): x = cos φ and y = sin φ, each less its mean over these n. With e and u of the minute (not recomputed),
   - S = (Σ e x)² + (Σ e y)²
   - E = Σ over all ordered pairs (i, j), i = j included, whose clicks are at most 6 places apart in B's train as rule 1 left it, of M(|k_i − k_j|) × (x_i x_j + y_i y_j)
   - D = (S − E) / u² and I = ((Σ x²)² + (Σ y²)² + 2 (Σ x y)²) / u⁴
9. Weight w = min(1, (u / 8)⁴). Then D ← w × min(D, 6 √I) and I ← w × I, with the old I under the root.
10. Log likelihood of a push of 2.2 ms against none at each lag: ℓ = 2.2² / (2 V) × D − 2.2⁴ / (8 V) × I, with **V = 6.0**, the variance of D in units of I (measured on half A of development in pairs that never met: 5.97).
11. *Search over the lag.* p is a list of 71 chances, all 1/71 at first. From one counted minute of the pair to the next, m minutes later, p is multiplied min(m, 8) times by the table in which a lag stays with 0.7 and moves to each neighbour with 0.15 (first and last row scaled to sum 1). In every counted minute: s = Σ p × exp(ℓ); add ln s to the score of the pair; p ← p × exp(ℓ) / s.

**8. Score of a file:** the sum of step 7 over all ordered pairs of its whales. The score of a data set is the sum over files.

**9. Comparison: slides.** Each file has 25 scores: for a slide of 0 and of ±5, ±10, … ±60 s. For whales i and j with i numbered before j: when i acts on j, i's clicks are moved s later; when j acts on i, j's clicks are moved s earlier. So both keep one alignment. Nothing is wrapped round; clicks moved out of the file stay in their train and find no partner. All of step 7 is done anew for every slide. A comparison set takes one of the 25 at random for every file, the slide 0 included. **p = (1 + the number of 9,999 sets that score at least as much as slide 0) / 10,000.** "Without an encounter" means that its files are left out on both sides.

**Check table.** [aeon-coupling-check.csv](aeon-coupling-check.csv) holds ten pairs of development files X and Y from different encounters. T is the number of whole 10 s in the shorter of the two files. Only the moved train A loses its clicks at T × 160,000 samples or later, before it is moved; B keeps all of its own. For A in Y and B in X, A's clicks are moved `turn` × 160,000 samples later, and those past T start again at 0. For A in X and B in Y they are moved T − `turn` stretches in the same way. The directions by 10 s move along. The interval of the moved train that runs across the seam (the old start of the file) is not regular, but its length still counts in the medians of its neighbours. A train with fewer than 18 clicks gives nothing. The slide s then moves A by +s in the first case and by −s in the second, the seam with it. Echoes among the whales of one file are dropped before the move, on the whole file. B's M belongs to B's date. Columns: `score` (step 8), `beat_x_information` = 2 Σ D and `information` = Σ I, both at lag 0 after step 7.9, and `pair_minutes` (minutes counted), all summed over both directions.

## Reading, fixed before any score

| Reading | Condition |
| --- | --- |
| **found** | p ≤ 0.05, **and** p ≤ 0.05 without any one encounter |
| **undetermined: one encounter carries it** | p ≤ 0.05, but over 0.05 without some encounter |
| **not shown** | p > 0.05 |

- **A positive result counts as it is.** Whales that never met pass in at most 2% of data sets, so the test is strict and p is, if anything, too large.
- **"Not shown" is not "refuted".** It may be called evidence against a push of 2.2 ms only for whales at distances where such a push is seen in 0.80 or more of data sets, also without any one encounter. By the table below these are **within 3 km (0.86) and 1 to 10 km (0.93)**. For each of the two, also at most 5% of data sets with such a push planted in the held-out files (as 2.1 ms in click tables) may score as low.
- **For whales beyond 10 km a "not shown" decides nothing.** That is said here in advance. The share is 0.27 at 10 to 20 km and 0.32 at 5 to 20 km.
- **How many held-out pairs lie in each class is not known,** and cannot be known before pairs are formed: this recorder gives no range, and we do not open the held-out tables for it. About 19,000 usable pair-minutes are expected in all. *A projection, not a count:* with the shares fitted to single development tracks that would be about 1,900 within 3 km, 10,800 from 3 to 10 km and 6,300 beyond (whales that make 1 m/s), or 600, 8,200 and 10,300 (1.5 m/s). *(23 December: this takes every pair to lie in one class and every track to bring equally many pair-minutes. Neither is known.)*
- So a "not shown" will always be written with these words: *if the whales were within about 10 km, and if every whale heard is answered.* A weaker push, one from close neighbours only, or one between whales farther away could remain, and Hawaii's observation would stand. *(24 December, the same said once more, as the review asks to keep it: a miss speaks only for whales within about 10 km, and only if every whale heard is answered.)*

"Found" would show a trace of one whale's timing in another's next click at another site. It would not show that B hears A, and it says nothing about language. This p, T-1171's and #1545's belong to one family and are not corrected for each other.

## Gate: whales that never met (development)

Files of two different encounters are laid over each other after a random turn. None of these whales can have heard another. The 20 development encounters were split into halves before any number was seen (ranked by ordered pairs, two by two, a coin for each two). 150 data sets a half, each with new partners and turns, all from the same few encounters. Share with p ≤ 0.05; brackets: dates redrawn, 95% (redrawn sets repeat dates, which makes them pass a little more often):

| | half A | half B | both together | "found" |
| --- | ---: | ---: | ---: | ---: |
| **This score, 0 to 14 s, new random numbers** | **0.020** (0.007 to 0.040) | **0.007** (0.000 to 0.033) | 0.013 (0.000 to 0.027) | 0.000 |
| The same with pauses of 1 to 3 s that all whales share, twice a minute | 0.000 (0.000 to 0.050) | 0.000 (0.000 to 0.050) | 0.000 (0.000 to 0.050) | 0.000 |
| Before: 0 to 4 s | 0.013 (0.000 to 0.040) | 0.000 (0.007 to 0.053) | 0.000 (0.000 to 0.033) | 0.000 |
| Before: 0 to 4 s, with the pauses | 0.017 | 0.000 | 0.000 | 0.000 |
| Tried and dropped: 0 to 4 s, levelled | 0.027 (0.013 to 0.067) | 0.073 (0.027 to 0.100) | 0.060 (0.027 to 0.093) | 0.000 |
| The same with the pauses | 0.133 | 0.150 | **0.283** | 0.100 |

- **The test is too strict, not too kind.** We had wanted 5% ± 2 and did not reach it. The cause is known: a slide loses the ends of a train and with them 8% of the information, and without a push each unit of information lowers the score by about 0.6. A strict test makes a positive result safer and a push harder to see.
- **We tried to level this out and dropped it.** Each unit of information was given 0.59 back, measured on half A. Rule set beforehand: 0.03 to 0.07 on half B, read once. Half B gave 0.073, just outside. The levelled score also takes common pauses for a push. So the score of #1545 stays as it was.
- **Half B is not a clean confirmation any more.** It was read for the levelled score, for the search over 4 s and for a first look at 14 s (0.020 and 0.010 there) before this last run.
- **Common pauses made no false alarms** (60 data sets a cell), so there is no guard against them. Two pauses a minute is an assumed rate. We did not count real common pauses at this recorder, because that would compare two whales at one moment.
- *Not tested:* two whales whose pace drifts together.

## What the test can detect (development)

Pushes are made at the whale: B answers the click that B hears, also those the recorder missed, from every whale heard. Distances to the recorder are drawn between two limits for each whale, on its measured bearing, and it swims straight at 1.5 m/s. A is turned by 90 s or more first, so no slide comes nearer than 30 s to the real moment. 12 layouts a file. For every held-out date, files of a random development date are drawn until the ordered pairs counted there are reached: about 19,000 pair-minutes in 54 encounters. 1,000 data sets a cell, **p ≤ 0.05 / also without any one encounter**:

**This plan: lags of 0 to 14 s** (last run, new random numbers, nothing changed after it)

*The two mixed columns are replaced, see the [amendment](#amendment-of-23-december-2026-after-review-and-before-any-score). They stay as first published.*

| Push | within 3 km (0.3 to 3) | 1 to 10 km | 5 to 20 km | 10 to 20 km | mixed, 1 m/s | mixed, 1.5 m/s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| none | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| 1.5 ms | 0.23 / 0.07 | 0.40 / 0.16 | 0.08 / 0.02 | 0.06 / 0.01 | 0.26 / 0.08 | 0.20 / 0.05 |
| **2.2 ms** | **0.97 / 0.86** | **1.00 / 0.93** | **0.62 / 0.32** | **0.54 / 0.27** | **0.96 / 0.81** | **0.90 / 0.70** |
| 4 ms | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |

**Before: lags of 0 to 4 s** (about 13,700 pair-minutes)

| Push | within 3 km (0.3 to 3) | 1 to 10 km | 5 to 20 km | mixed, 1 m/s | mixed, 1.5 m/s |
| ---: | ---: | ---: | ---: | ---: | ---: |
| none | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 |
| 1.5 ms | 0.94 / 0.78 | 0.46 / 0.20 | 0.02 / 0.00 | 0.29 / 0.10 | 0.13 / 0.03 |
| 2.2 ms | 1.00 / 1.00 | 0.98 / 0.91 | 0.16 / 0.03 | 0.93 / 0.74 | 0.68 / 0.38 |
| 4 ms | 1.00 / 1.00 | 1.00 / 1.00 | 0.94 / 0.79 | 1.00 / 1.00 | 1.00 / 1.00 |

- *Mixed:* whole files drawn from the ranges in the shares that fit the bearings ([next section](#how-far-are-the-whales)): within 3 km, 1 to 10 km and 5 to 20 km in 10, 57 and 33% of files for a net speed of 1 m/s, or 3, 43 and 54% for 1.5 m/s. With 10 to 20 km in place of 5 to 20 km it is 0.97 / 0.86 and 0.92 / 0.70. *(23 December: these are shares of files. The bands overlap, so they are not the shares of whales. Replaced in the [amendment](#amendment-of-23-december-2026-after-review-and-before-any-score).)*
- **How the 14 s were chosen.** The 4 s came from #1545. After the second table was known, 14 s were tried with fewer layouts: 0.96 / 0.85 at 1 to 10 km, 0.74 / 0.44 at 5 to 20 km, 0.93 / 0.77 and 0.88 / 0.65 mixed. They were then adopted, and the first table is the one new run after that. No other reach was tried.
- **The longer search has a price.** Near whales are seen less often, and a push of 1.5 ms is mostly missed at every distance.
- **Our bar was 0.80 at 2.2 ms, also without any one encounter.** It is passed within 3 km, at 1 to 10 km and in the first mixture. It is not passed beyond that, nor in the second mixture. *(23 December: with bands that do not overlap the first mixture gives 0.79 and does not pass either.)*
- **Shrunk for the sound.** Whales cut out click by click and laid into other files of their encounter, pushed by 5 ms by the whales there and detected again, keep **0.91** of the beat (0.80 to 1.02; 1,125 pairs of files, all there are, 13,980 whales). So the pushes were planted as 1.43, 2.10 and 3.82 ms.
- **Why more than at #1545's site?** The whales here are steadier: their intervals change by 15 ms, not about 40. An earlier click of A then tells more about the next.
- Without the richest development encounter the search over 4 s gave the same: 1.00 / 1.00 within 3 km and 1.00 / 0.98 at 1 to 10 km for 2.2 ms (300 data sets).
- *Weak point:* every whale is assumed to answer every other. If only close neighbours or a third of the whales answer, the power is lower.

## How far are the whales?

Three things can bound it: how fast the bearing turns, the level, and the paths by the surface and the floor. **We tested the first on development,** on single tracks (844 tracks of three minutes or more).

- A bearing turns by a median of 1.2° between the first and the last third of a track (170 s; middle half 0.6 to 2.1°).
- Whales within 3 km that make 1 m/s would turn by 4.1°, at 1 to 10 km by 1.4°, at 5 to 20 km by 0.8°.
- **Fitted shares within 3 km: 10% at a net speed of 1 m/s (7 to 12%), 3% at 1.5 m/s, 41% at 0.5 m/s. Within 10 km: 67%, 46% and 95%.** The speed is assumed, so this is a rough bound. *(23 December: [program and output](#commands) added. The limits come from redrawing tracks. Tracks of one encounter are alike, so the true limits are wider.)*
- *(23 December, after a review by @lwroo, post hoc:)* **These shares describe the tracks we sampled, not the next encounter.** Three of the 16 encounters give 736 of the 844 tracks (347, 220 and 169), and two give one track each. If every encounter weighs the same, the fitted share within 10 km goes from 67% to 100% at 1 m/s and from 46% to 41% at 1.5 m/s, and the fit is worse (distance from the measured curve 0.19 against 0.08, and 0.21 against 0.05). So the mixtures of the [power table](#amendment-of-23-december-2026-after-review-and-before-any-score) say what the method would find on tracks like these. They are no forecast of how far the whales of a new encounter are. The reading still rests on the two single bands. The counts are @lwroo's and we got the same with `--fit`.
- The arrivals are nearly level (middle half −1.5° to +0.6°). In 244 m of water this also speaks against many whales within 2 km, unless they are near the floor.
- Level does not help: its rank correlation with this distance is 0.04.

**So few whales are within 3 km, and between a third and a half may be beyond 10 km.** What would make the test stronger is more encounters: one of them holds 38% of the held-out pairs. New years of this recorder, or a second recorder, would add them. A range for each whale would show whether the fitted shares are right.

## Is the recorder good enough? (development)

- **The detector makes no push.** Without a push, whales laid into the sound beat by 0.4 ± 0.6 ms² less than in click tables.
- **Click times:** in an earlier run 89% of the clicks found were within 0.3 ms. *(23 December: in the last run the detector found 69% of the clicks laid into the sound. A miss lowers the information, not the factor of 0.91. The table of power uses trains as the detector found them, misses included.)*
- **Echoes make a large beat.** Planted echoes with 35 to 90% of a whale's clicks gave 8 to 30 ms². The rule flagged all 5,566 such pair-minutes.
- **The kernel** equals the slow programs of T-1171 and #1545 on 2,022 ordered pairs. **Two more programs** were written from the steps above by agents who saw no code. The first found two sentences wrong or missing (142 of 250 rows of the check table agreed, then all). After the change to 14 s a second one, new to all of this, agreed in **all 250 rows and four columns at the first try**. It also named a sentence in step 5 and some gaps, which are now filled in. No rule or number changed by that.
- **No partial data.** A click table counts only if it carries the MD5 of its recording, and every step stops if one of the listed files lacks its table. The tables of the first scan had been checked against the MD5 without keeping it. They were read whole and given it afterwards, and six recordings scanned again gave the same clicks to 3 × 10⁻¹⁶.

## Reported, never in the reading

The 148 spent dates; each encounter and year alone; only files with a "clear" species grade; without files with dolphins; the beat at lag 0, which is T-1171's.

## Known limits

- **Few encounters.** One encounter holds 38% of the held-out pairs, and all of them weigh as much as about five equal ones.
- **Species from sound alone.** Pilot whales remain possible for faint trains.
- **Direction is identity.** Two whales on one bearing look like one, and one that turns quickly may look like two.
- **Tried on development:** two scores (this one and the levelled one), two reaches of the lag (4 and 14 s), two limits on pace and two sets of turns with the old score. No real pair was scored with any of them.
- **Slides cannot see** an influence that lasts longer than the slide, such as a common change of pace, or an answer after more than 14 s. A slide of 5 or 10 s can also bring back a part of a push that lies within the 14 s searched. That costs power, and the table of power has it in.
- **Near and double pace are left out.** A push that acts only between whales of like pace would be missed.
- **Same method, same makers.** The place, the years and probably the whales are new. The detector and the statistic are not.

## Commands

`CLICKS` is a folder of click tables. Needs numpy, scipy, numba and soundfile.

```sh
cd experiments; L=aeon-coupling-files.csv
python3 -s -E aeon_coupling.py --test && python3 -I aeon_coupling_score.py --test && python3 -s -E aeon_species.py --test
python3 -s -E aeon_coupling.py --scan CLICKS $L --split dev   # and --split held
python3 -s -E aeon_coupling_lag.py --test CLICKS              # against the slow programs of T-1171 and #1545
python3 -s -E aeon_coupling_lag.py CLICKS $L check --out aeon-coupling-check.csv
python3 -s -E aeon_coupling_lag.py CLICKS $L never --half A --worlds 150 --seed 21 --out never-A.npz   # and B
python3 -I aeon_coupling_score.py --gate never-A.npz never-B.npz
python3 -s -E aeon_coupling_lag.py CLICKS $L never --pauses 2 --worlds 60 --seed 21 --out pauses.npz
python3 -s -E aeon_coupling_lag.py CLICKS $L push:0.3:3 --worlds 12 --sizes 0 1.43 2.1 3.82 --seed 24 --out push.npz   # push:1:10, push:5:20, push:10:20
python3 -I aeon_coupling_score.py --power push.npz --files $L --sets 1000   # push.npz: one band; the mixtures are below
python3 -s -E aeon_coupling_control.py CLICKS $L --files-used 1125 --out control.npz && python3 -I aeon_coupling_control.py --report control.npz
# once, after this plan is public (without --public the program refuses):
python3 -s -E aeon_coupling_lag.py CLICKS $L push:0.3:3 --split held --public --worlds 12 --sizes 2.1 --seed 24 --out planted-near.npz
python3 -s -E aeon_coupling_lag.py CLICKS $L push:1:10 --split held --public --worlds 12 --sizes 2.1 --seed 24 --out planted-mid.npz
python3 -s -E aeon_coupling_lag.py CLICKS $L real --split held --public --out real.npz
python3 -I aeon_coupling_score.py --score real.npz planted-near.npz planted-mid.npz
```

**Added on 23 December, after review: the mixtures, the bearings and the tables** ([aeon_coupling_dev.py](aeon_coupling_dev.py), development only):

```sh
D=aeon-coupling-dev
python3 -s -E aeon_coupling_dev.py --test
for r in 0.3:3 1:10 3:10 5:20 10:20 20:60; do      # about 25 CPU-hours in all
  python3 -s -E aeon_coupling_lag.py CLICKS $L push:$r --worlds 12 --sizes 0 1.43 2.1 3.82 --seed 24 --out push-${r/:/-}.npz
done                                               # in parts: --first 0 --worlds 6, --first 6 --worlds 6, then aeon_coupling_dev.py --join
# the two mixed columns as first published: the range drawn once (--copies 1). 1.5 m/s: --shares .03 .43 .54
python3 -s -E aeon_coupling_dev.py --mix once.npz push-0.3-3.npz push-1-10.npz push-5-20.npz --shares .10 .57 .33 --copies 1
python3 -I aeon_coupling_score.py --power once.npz --files $L --sets 1000 --each once.csv
# 24 December: was 10 to 20 km in place of 5 to 20 km luck? Seed 6, that of --mix, against 400 other draws; seconds, from the committed tables
python3 -s -E aeon_coupling_dev.py --luck $D/push-0.3-3.csv.gz $D/push-1-10.csv.gz $D/push-5-20.csv.gz $D/push-10-20.csv.gz --shares .10 .57 .33
# the mixtures that replace them, from bands that do not overlap
python3 -s -E aeon_coupling_dev.py --mix apart.npz push-0.3-3.npz push-3-10.npz push-10-20.npz --shares .10 .57 .33 --copies 20
python3 -I aeon_coupling_score.py --power apart.npz --files $L --sets 1000 --each apart.csv
python3 -s -E aeon_coupling_dev.py --mix apart-to-60.npz push-0.3-3.npz push-3-10.npz push-10-20.npz push-20-60.npz --shares .03 .43 .38 .16 --copies 20
# the shares, from how fast the bearings turn
python3 -s -E aeon_coupling_dev.py --turns CLICKS $L $D/turns.csv && python3 -s -E aeon_coupling_dev.py --fit $D/turns.csv
# without any click table, from the committed tables alone
python3 -s -E aeon_coupling_dev.py --unpack $D/push-0.3-3.csv.gz near.npz --files $L && python3 -I aeon_coupling_score.py --power near.npz --files $L --sets 1000
python3 -s -E aeon_coupling_dev.py --recount $D/never.csv
python3 -s -E aeon_coupling_dev.py --rows-back $D/sound.csv.gz control.npz && python3 -I aeon_coupling_control.py --report control.npz
# are your click tables ours?
python3 -s -E aeon_coupling_dev.py --sums CLICKS $L aeon-coupling-tables.csv --check
```
