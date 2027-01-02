# Which five dives did the boat hear?

T-2648 · [#4616](https://github.com/DenisSergeevitch/whales2human/pull/4616) · @ivanbaluta · 29 December 2026 · exploratory
· [Plan](plan.md) · [Coverage follow-up](coverage-plan.md) · [Replay](#replay)

**Two boat recordings match the timing of dives 3 and 6 on tag 133a. The five dives in the paper remain unidentified.** A third recording fits the estimated clock and has a photograph of the expected individual. Its click times failed the planned test. Even allowing five minutes of clock error, the first-click files cover at most three of the seven openings on this tag.

## Which dives does Table I count?

**Correction after [@YevgeniyMovsesov's review](https://github.com/DenisSergeevitch/whales2human/pull/4616#pullrequestreview-6545216011).** I read the five synchronous dives as a subset of seven tag dives in the [original plan](plan.md). [Bøttcher et al., p. 368, II.D and Table I](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/07/bottcher_etal_2018.pdf#page=4) separate the Dtag comparisons from 2014-2015 and the synchronized Dtag and SoundTrap recordings from [May 2016, p. 370](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/07/bottcher_etal_2018.pdf#page=6).

| Paper whale | Tag dives | Accepted codas / clicks in those codas | Synchronous dives / clicks |
| --- | ---: | ---: | ---: |
| 4 | 7 | 0 / 0 | 5 / 414 |
| 5 | 3 | 22 / 107 | 2 / 46 |

The seven and three fit the earlier comparison. [S785P](../../SOURCES.md#s785p-pulse-intervals-across-receivers) gives no deployment key for either row. **I withdraw the [21 possible groups of five](https://github.com/ivanbaluta/whales2human/blob/a67a9ff81b9c0bf21d04b0f50bc1483ced81f8ff/experiments/five-dives/README.md#why-133a-is-a-candidate) and the related counts of 10, 6 and 4 as bounds on the published selection.** They assume a common set of dives that the paper never establishes.

## What connects the two periods?

[Assayag et al. (S19A)](../../SOURCES.md#s19a-retagged-deployment) assign the same focal ID to two deployments in each pair below. For IDs 5987 and 5981, group rows marked `Focal=1.0` by `IDN` and `Tag`. Count rows and sum `nClicks`. Match each short tag to its unique suffix in the [wear table](../behaviour-labels/deployments.csv). Count [pressure intervals](../labels-use/dives.csv) reaching 200 m, then require the end to fall strictly before removal.

| Focal ID | Tag | Deep | Ended before removal | Focal coda rows / annotated clicks |
| --- | --- | ---: | ---: | ---: |
| 5987 | sw14_114b | 7 | 6 | 28 / 142 |
| 5987 | sw16_133a | 7 | 6 | 31 / 159 |
| 5981 | sw15_100a | 3 | 3 | 25 / 125 |
| 5981 | sw16_134a | 4 | 3 | 17 / 97 |

If 114b supplied the earlier record for whale 4, the shared ID points to 133a as a later deployment on that animal. The same argument would connect 100a to 134a for whale 5. Neither starting assumption is verified. Seven of the 21 deployments in 2014-2015 have seven deep intervals and two have three. Table I gives seven tag dives to whales 1, 4 and 6. The [photo check](../tag-names/names.txt) names 133a and 100a but leaves 114b and 134a open.

The coda counts disagree. The closer comparison for whale 4 is **28 on 114b versus zero accepted**, with 31 on 133a in a different year. For whale 5, all 25 rows on 100a contain five clicks. Any 22 intact rows would give 110 clicks. Table I gives 107. The paper screened direction, amplitude and overlap (p. 367). Selection and annotation can differ. These counts alone neither identify nor exclude either whale.

## Which May openings match?

[#4615](https://github.com/DenisSergeevitch/whales2human/pull/4615) identified two possible May dates in the public sensor collection. We searched the boat times without assigning a paper number to any whale.

| Date and tag | Published intervals | Reaching 200 m | Deep, ending before removal | Timed matches |
| --- | ---: | ---: | ---: | --- |
| 12 May, sw16_133a | 7 | 7 | 6 | 3 and 6 |
| 12 May, sw16_133b | 8 | 3 | 3 | No tag click list |
| 13 May, sw16_134a | 4 | 4 | 3 | 2 and 4 |

The [published intervals](../labels-use/dives.csv) are a pressure-based proxy. The paper counts dives contributing selected clicks. Those definitions can differ. [Earlier work](../../theories/failed/jocasta.md) connects 133a to Jocasta (5987) and 133b to a calf. The records could omit the true deployment. The apparently attractive alternative of assigning 134a to whale 5 because two of its dives match is also unverified.

## Timing before names

From [S120](../../SOURCES.md#s120-dominica-pulse-intervals), use each first-click boat file on those dates. Compare the first 180 seconds from the first mark against the first ten minutes of **each** of the eleven dives with [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) marks. Allow a shift and a small change in the rate at which the two series line up. Exact thinning and search grid are in the [plan](plan.md#score-before-comparing-names).

Pick the best dive before consulting its date, the camera clock or the whale name. Require at least 60% of retained boat marks to match within 30 ms, with a lead of at least 20 percentage points over both the next dive and the best fit using the same boat gaps in reverse. Then require the same date and a start within 120 s of the [estimated clock](../tag-names/names.txt).

The file numbers below are chronological across both days. Dives are numbered within each tag. The last column uses the [separate photograph rule](../../theories/failed/photo-names.md) for the boat file. It reports context even when timing fails. A tie has no winner.

| File | Date in May | Best tag and dive | Hits / retained | Next dive | Reversed | Decision | Photo ID |
| ---: | ---: | --- | ---: | ---: | ---: | --- | --- |
| 1 | 12 | tie | 33/68 | 33 | 35 | fail | 5981 |
| 2 | 12 | 133a 5 | 30/72 | 28 | 27 | fail | ambiguous |
| 3 | 12 | 133a 3 | 66/75 | 32 | 36 | **keep** | absent |
| 4 | 12 | 134a 2 | 28/70 | 26 | 28 | fail | ambiguous |
| 5 | 12 | 133a 7 | 57/156 | 54 | 59 | fail | 5979 |
| 6 | 12 | 133a 5 | 58/110 | 41 | 43 | fail | 5987 |
| 7 | 12 | 133a 6 | 38/47 | 23 | 27 | **keep** | absent |
| 8 | 13 | 134a 2 | 101/155 | 55 | 54 | **keep** | 5981 |
| 9 | 13 | no search | 30 retained | - | - | only 17.710 s | 5979 |
| 10 | 13 | 133a 7 | 16/22 | 15 | 15 | fail | 5987 |
| 11 | 13 | 134a 2 | 22/41 | 21 | 21 | fail | 5979 |
| 12 | 13 | 134a 4 | 146/192 | 61 | 60 | **keep** | absent |
| 13 | 13 | 133a 2 | 35/100 | 34 | 40 | fail | 5981 |

**Why keep dive 5 open?** File 6 gives the expected ID and a clock difference of -17.506 s, close to both accepted matches on 12 May. It needed at least 66 hits and a margin of 22. It got 58 and 15. Tightening the window gives 57 hits. In the opposite direction, file 10 clears 60% but picks the wrong date by a single hit over competing fits. The earlier counts of 109 and 22 in [#2547](../photo-names/after.txt) for files 6 and 10 concern pulse intervals between 2 and 6 ms. Here we start from all 115 and 23 times, then thin close marks.

## What survives

| File | Dive start on tag, s | Tag minus boat, s | Fitted scale | 15 ms hits | Unit scale hits | Longest run at 30 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 7006 | -17.493 | 0.99900 | 64 | 45 | 22 |
| 7 | 17088 | -17.761 | 1.00000 | 37 | 38 | 8 |
| 8 | 4008 | -21.374 | 0.99875 | 98 | 85 | 22 |
| 12 | 10985 | -21.372 | 0.99900 | 144 | 106 | 31 |

- Four of twelve searchable files passed. All four survived 15 ms and moving the camera origin five seconds each way. Repeating within each date leaves the same two leads on each. Dropping 12 May loses both 133a matches. These are two reused dates, with no independent estimate of error.
- **Only file 7 passed at unit scale.** File 3 then gets exactly 60% but only ten more hits than its reversed control. The fitted scales and differences combine clock, propagation and selection effects. They are not measurements of drift.
- No run reached the 48 consecutive marks needed for the [search-click comparison](../../discoveries/click-imprint.md). The longest runs are the same with and without requiring no extra original marks between successive hits.
- Only file 8 has supporting photographs among the four. The clocks themselves used photographs. No photograph in the window does not imply the whale was alone. A copied train, a reflection or a nearby animal could still explain a link. No caller, recipient or reaction is established.

## Later windows and shuffled gaps

These post hoc checks follow the [review](https://github.com/DenisSergeevitch/whales2human/pull/4616#pullrequestreview-6545216011). Use the same twelve eligible boat files and refit the 30 ms search, including both rivals, before checking the date or clock.

- **Later in the dive.** Start 600 s windows at +800, +1400 and +2000 s, stopping before the dive end. Thin anew and measure offsets from each window start. The minimum of 20 marks spanning 20 s leaves 11, 11 and 10 eligible windows. **0/36** searches passed. Only file 10 at +1400 s reached 60% (17/22 on 134a, start 10985 s). The next dive scored 14 and the reversed gaps 13. The lead was three, short of the five required.
- **Shuffled boat intervals.** Use the original openings. Shuffle retained gaps individually, then in consecutive groups of five, moving any incomplete final group as a unit. For each width take files in order, ten permutations per file, using one NumPy `default_rng(4616)` stream. Rebuild from zero after each shuffle. **0/240** passed. One individual shuffle and nine block shuffles reached 60%, all on file 10. The largest lead was 4/47 (8.51 percentage points, file 7), below the required 20. The review did not specify a seed. This is a separate run.

These trials reuse two dates. [Other-day controls in #4619](https://github.com/DenisSergeevitch/whales2human/pull/4619) include a wrong-year timing pass. Keep the date and clock checks.

## Could missing openings still be in the workbook?

[After seeing the scores](coverage-plan.md), we kept only filename day and first mark, even for file 9. On 133a **only 3, 5 and 6** can fall in the first ten minutes with ±120 s or ±300 s. Allowing a mark anywhere in a dive with ±120 s expands that to 1 through 6. The corresponding counts on 134a are 2, 3 and 3. Each bound is attainable with distinct files. The opening limit depends on both the window and the assumed clocks.

[Mevorach et al., Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594971/#Tab3) report 63 first-click recordings for 2016 across units A, FU and J. The workbook gives 59 distinct first-click names, 13 on these two dates. We use names, without assuming four missing files. Of 69 names across recording types, all parse. Seven further names on these two dates are systematic group recordings. Excluding shared names because [the types can overlap](../../theories/current/ipiclock.md), none of those seven passed the same timing test. On the first systematic file, dive 1 on 133a fits the clock (-17.255 s) but has 126/309 hits against 82 and 87. These files do not supplement the first-click sample.

The archive and the paper share a field project and a recording method. The [search and credit record](../../SOURCES.md#s4616d-five-dive-search) documents the missing link. The 133a record was used for training in [#4614](https://github.com/DenisSergeevitch/whales2human/pull/4614). Keep the two dates separate and all versions of each encounter together. No progress check changes.

**What would settle it?** A key from whale 4 to a deployment and the five selected dive starts, or original synchronized per-click selections with a verified link to the paper. If the key points to 133a, check 7006 and 17088 s first, then the failed 13703 s lead. I asked for the key in [the project's coordination thread](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-8172700549). No direct contact with the field team.

## Replay

Python 3.12.10, NumPy 2.2.6, from the repository root. Set `D` to a directory outside git containing these files. Use original bytes, with no conversion of the workbooks.

- `S120/IPI_dataset.xlsx` from the [pinned Project CETI release](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx)
- `S1645B/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx` from [Dryad via Zenodo](https://zenodo.org/records/4937636)
- `S429C/clall.txt` only from the [T-2648 input instructions](../click-imprint/README.md#inputs-and-commands)
- For the [review checks](followup.py), `S19A/dswp-2014-2016-retagged-maor-2025.csv` from the [pinned Assayag et al. release](../../SOURCES.md#s19a-retagged-deployment), aab40e2. Keep the original file outside git.

```sh
python3 -I experiments/five-dives/test_match.py
python3 -I experiments/five-dives/match.py "$D"
python3 -I experiments/five-dives/openings.py "$D"
python3 -I experiments/five-dives/match.py "$D" --systematic
python3 -I experiments/five-dives/followup.py "$D"
```

Expect eleven tests, main/tight/fixed/date-only dive counts 4/4/1/4, opening bounds above and no systematic passes. Scale is 1 + step/4000, offset in 5 ms ticks. The three flags use -5, 0 and +5 s on the origin. A separate implementation read the original tables, searched all scales by FFT correlation and recounted individual pairs directly. The primary matches, margins, runs and clock sensitivities agreed. The literature search and reading Table I are manual.

The last command checks the S19A hash, prints the four histories and reports the two timing controls. Look for zero passes in 36 and 240 searches. H, A and R are the best, next and reversed counts. A separate implementation sorted pairwise time differences instead of counting shifts in bins and reproduced all three counts in all 276 searches.
