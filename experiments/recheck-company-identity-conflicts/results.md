# A closest match can still put one hunter in two directions

**The average survives. The identity check fails.** In two recordings, following the closest pulse-spacing matches led from one hunting track back to another simultaneous track in the same recording. If those tracks really are different animals, at least one link along each path is wrong.

We can keep 386 matches and avoid both contradictions by changing which tracks are matched. The average interval between clicks then differs by **+0.24%** in company and the level reaching the recorder by **-0.013 dB**. Both 95% intervals include zero and stay inside the original limits under **all 378,307,260** allowed consistent choices, including abstentions. This is a statement about recorded appearances. **The requirement of at least 100 distinct whales remains unverified.**

[Plan](plan.md) frozen in `1e5807c7c1e3cb210e70eb9c54fa87f2bfe508b3` before scoring alternatives. The two paths and preliminary four-link search were already known and are exploratory. This reuses [@abarsegov's #2389](../../discoveries/alone-or-in-company.md) and [@SeiOkami's #3130](../../discoveries/company-identity.md), including the post hoc comparison proposed for @sergey-nechaev. OpenAI Codex wrote both implementations. No new encounters, independent analyst or biological replication. See also the [hunting question guide](../../theories/current/listener-summary.md).

## Two paths through the same night

A track follows clicks from one direction at the seabed recorder. Similar spacing between pulses within a click links a track recorded in company to one recorded alone. The original test used all eligible links. The earlier audit found 21 cases where one lone track matched two simultaneous tracks in a company recording. Choosing whichever spacing is closer settles each local choice. It does not check where a sequence of choices leads.

At Georges on 14 July 2022, recorder AMAR507, these are shortest paths in the nearest graph. Times identify recordings in UTC. A suffix in parentheses is the track number within that recording. The intermediate 21:41:10 and 22:41:10 recordings are from 13 July.

| Start and end in the same recording | Intermediate tracks in order | Separation | Overlap | Link IDs in order |
|---|---|---:|---:|---|
| 00:41:10 (0) to (1) | 00:21:10 (0), 21:41:10 (0), 22:41:10 (0) | 23.6 degrees | 240 s | 154, 149, 148, 157 |
| 01:01:10 (0) to (1) | 22:41:10 (0), 21:41:10 (0), 00:21:10 (0) | 18.9 degrees | 90 s | 161, 148, 149, 166 |

Both paths pass through a third company track and two lone tracks. Other paths remain if just one common link is cut. The two affected recordings are `AMAR507.20220714T004110Z` and `AMAR507.20220714T010110Z`. Link IDs number the 407 original links from 1 in lexical order of company then lone endpoint, each ordered by group, recording, whale text.

## What was counted

In all 11 spent test groups there are 5,644 pace rows. Of 1,557 in company and 2,727 alone, 857 and 1,256 respectively have a clear peak. The other 1,360 rows meet neither condition. Eight rows lack a peak-table entry and still count for company screening. The time and spacing rules leave 274 company appearances and 226 lone controls. All matched outcomes are finite. The [plan](plan.md) gives the exact input map and exclusions.

We screened **1,926** within-recording pairs before requiring any identity path. Each count below is a distinct pair of endpoints, independent of how many paths join it. The original company and dispute rules include exactly 60 seconds and 15 degrees. The conflict screen requires strictly more than 60 seconds and strictly more than the stated angle. Of the 21 original cases, three share the same endpoint pair with exactly 60 seconds of overlap. The other 18 represent eight distinct pairs. All 42 original disputed links keep their status in every search.

| Test screen | Pairs over both cutoffs | Connected in 407 original | Connected in 386 nearest | Connected in 365 undisputed |
|---|---:|---:|---:|---:|
| Above 10 degrees | 1,056 | 8 | 2 | 0 |
| Above 15 degrees | 910 | 8 | 2 | 0 |
| Above 20 degrees | 802 | 6 | 1 | 0 |

The separate Northeast Channel 2022 development inventory has 196 original links, 29 cases and 53 disputed links. An initial check assuming two unique links per case failed here. Some links belong to multiple pairs. Grouping all candidates by lone control and company recording as in #3130 gives 165 nearest links and 143 after abstention. Of 764 pace pairs, 365 exceed both primary cutoffs, with 14, 4 and 0 connected respectively. The corresponding counts at 10 degrees are 423, 14, 4 and 0, and at 20 degrees 329, 12, 4 and 0. Development contributes no scores or repair choices. The two-alternative assumption holds for 21/21 test cases.

## Average changes on the same recordings

Each appearance gets one vote, divided equally among its surviving controls. The measurements are company minus alone, in 100 times the log click interval difference (approximately percent, positive means slower) and received decibels. Parentheses give the central 95% from 4,000 whole recorder-week resamples with replacement, seed zero. The limits are strictly inside -8 to +8 and -2 to +2 respectively, with zero included.

| Rule | Links | Appearances | Controls | Company recordings | Group-dates | Weeks | Linked groups | Interval change (%) | Received level (dB) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| #2389 original | 407 | 274 | 226 | 226 | 106 | 57 | 150 | +0.22 (-3.37 to +3.50) | -0.079 (-1.079 to +1.092) |
| #3130 nearest | 386 | 267 | 226 | 226 | 106 | 57 | 150 | +0.45 (-3.06 to +3.83) | -0.020 (-1.002 to +1.101) |
| #3130 drop both | 365 | 260 | 220 | 221 | 105 | 56 | 150 | +0.45 (-3.37 to +3.97) | +0.007 (-0.948 to +1.056) |
| Best consistent choice | 386 | 265 | 226 | 226 | 106 | 57 | 150 | +0.24 (-3.30 to +3.68) | -0.013 (-1.003 to +1.130) |
| Original without Georges week 288 | 370 | 264 | 218 | 219 | 104 | 56 | 149 | +0.11 (-3.65 to +3.61) | -0.113 (-1.132 to +1.030) |
| Best without that week | 360 | 258 | 218 | 219 | 104 | 56 | 149 | +0.27 (-3.57 to +3.77) | -0.039 (-1.036 to +1.063) |

The most affected week contributed 22/42 disputed links. The last two rows omit it without choosing matches again. All three published comparisons reproduce at the reported precision. The best choice keeps the most links, then minimizes the sum of reported spacing gaps among the chosen disputed links, breaking ties by sorted link IDs. It exchanges 154, 156, 166, 168 for 158, 160, 162, 164. Total gap rises from 0.434 to 0.560 ms. Neither acoustic outcome selected those exchanges.

## If we can only remove links

Only one nearest group conflicts, with 26 links. Removing fewer than four never works. These are **all seven** smallest repairs. Each leaves 382 links, 226 controls, 226 company recordings, 106 group-dates and 57 weeks.

| Deleted link IDs | Only disputed? | Appearances | Linked groups | Interval change (%) | Received level (dB) |
|---|---|---:|---:|---|---|
| 149, 150, 159, 163 | No | 267 | 151 | +0.43 (-3.08 to +3.83) | -0.045 (-1.025 to +1.073) |
| 149, 151, 170, 176 | No | 267 | 151 | +0.49 (-3.04 to +3.88) | -0.027 (-1.006 to +1.094) |
| 154, 156, 161, 163 | Yes | 265 | 150 | +0.41 (-3.14 to +3.83) | -0.020 (-1.006 to +1.119) |
| 154, 156, 166, 168 | Yes | 265 | 150 | +0.33 (-3.23 to +3.75) | -0.034 (-1.020 to +1.094) |
| 154, 166, 171, 177 | No | 267 | 151 | +0.58 (-2.95 to +3.98) | -0.017 (-1.000 to +1.106) |
| 157, 159, 161, 163 | Yes | 265 | 150 | +0.40 (-3.15 to +3.82) | +0.008 (-0.996 to +1.152) |
| 157, 159, 166, 168 | Yes | 265 | 150 | +0.32 (-3.25 to +3.75) | -0.006 (-1.000 to +1.138) |

A larger repair can also be irreducible, meaning restoring any one deleted link recreates a conflict. [Every repair and its score](repairs.csv) covers 344/344 irreducible repairs at 15 degrees, including the seven above. They remove 4 to 12 links. The most extreme interval endpoints across them are -3.72% and +4.37%, -1.056 and +1.172 dB. All include zero. At 10 degrees the connected forbidden pairs are identical, so every repair and score is identical. At 20 degrees there are 218/218 passes, with two smallest repairs deleting either 154 and 156 or 157 and 159. The two families of repairs and reassignment overlap and must not be added together.

## If each disputed choice can be reconsidered

Keep all 365 undisputed links. Each of the 21 disputes allows the first link, the second or neither. Reject a choice if any path joins a forbidden pair. No group of linked tracks spans company weeks here. Counting by connected group or independently by whole week gives the same factors.

| Recorder-week | Disputed / original links | Consistent choices / possible |
|---|---:|---:|
| 2023 345 | 4 / 21 | 4 / 9 |
| 2024 405 | 4 / 4 | 9 / 9 |
| georges2022 288 | 22 / 37 | 14,415 / 177,147 |
| georges2023 342 | 2 / 3 | 3 / 3 |
| georges2023 345 | 6 / 11 | 27 / 27 |
| jordan2022 277 | 4 / 50 | 9 / 9 |

Multiplying gives **378,307,260 / 10,460,353,203** assignments. Of the 2,097,152 ways to pick exactly one in every dispute, **2,048** work. All allowed assignments have 365 to 386 links, 220 to 226 controls, 260 to 269 appearances and 56 or 57 weeks. Counts describe distinct link sets, without probabilities. At 10 degrees the same sets qualify. At 20 degrees 1,779,264,468 qualify, including 65,536 with one per case. Both measures pass for every one.

### How we checked every verdict

Each sampled week contributes a total change and a number of appearances. To check whether a resampled mean exceeds a threshold, subtract the threshold times the count from the total. The denominator is always positive. Take the smallest such difference possible in each week and sum with that draw's repeat counts. A positive sum proves the mean exceeds the threshold for every assignment. Reverse the signs for upper bounds. We require a margin above 0.00000001 on those sums, leaving near-ties uncertified.

Week 405 of group 2024 can disappear. We used separate draws for the two week lists. The four numbers in each cell below count draws guaranteed above the negative limit, below zero, above zero and below the positive limit, respectively. They need not refer to the same draws.

| Weeks | Assignments | Click interval, out of 4,000 | Level, out of 4,000 |
|---:|---:|---|---|
| 56 | 42,034,140 | 4,000 / 1,116 / 1,513 / 4,000 | 4,000 / 1,549 / 1,545 / 3,999 |
| 57 | 336,273,120 | 3,999 / 908 / 1,430 / 3,998 | 3,999 / 1,524 / 1,529 / 3,999 |

The percentiles interpolate between sorted positions 100 and 101, and 3,900 and 3,901, counting from one. At least 3,901 draws inside each one-sided limit and 101 on each side of zero suffice. All four tests pass in every block, also at 20 degrees. Thus **zero assignments flip either verdict**. No unresolved block needed subdivision. This certifies each decision for the specified draws. It does not give a common confidence interval or correct mistaken tracks.

## What a linked group can mean

| Active groups | Primary consistent assignments |
|---:|---:|
| 149 | 2,767,680 |
| 150 | 30,098,520 |
| 151 | 105,690,780 |
| 152 | 148,762,800 |
| 153 | 77,841,000 |
| 154 | 13,146,480 |

A group counts only if it has a surviving match. Disconnected groups can be the same whale on different occasions. A connected group may still mix whales. The earlier [96-group sensitivity](../../discoveries/alone-or-in-company.md#the-test) used a different way of linking appearances. Neither count identifies animals. The original distinct-whale gate still has **no verified verdict**, even where the appearance-level intervals pass. These results cover the two specified families, excluding arbitrary further removals or new links.

The recorder gives arrival direction and level, with no independent check for an echo, a split track, distance or what another whale heard. “Alone” can miss a faint or silent companion. A small mean can hide individual responses. The next check is to identify both tracks and their lone controls with synchronized independent tags before comparing behavior. This audit adds no evidence about a listener's next action.

## Replay and credits

From the repository root, use Git with both pinned revisions in its local objects and Python 3.10 or later (tested with 3.15.3). No network, NumPy installation, manual annotations or downloaded audio are needed. The standard-library implementations reproduce the seed-zero PCG64 integer draws and the published comparisons. Keep assertions enabled.

```sh
D=experiments/recheck-company-identity-conflicts
C=/tmp/w2h_wave_1_cache
mkdir -p "$C"
python3 -I "$D/analyze.py" --save "$C" > "$C/analysis.txt"
python3 -I "$D/recount.py" > "$C/recount.txt"
cmp "$C/analysis.txt" "$C/recount.txt"
wc -l "$C/recount.txt"
cmp "$C/repairs.csv" "$D/repairs.csv"
cmp "$C/summary.json" "$D/summary.json"
```

Expect 627 matching lines and no differences. The 627 include 562 per-repair rows, 22 file hashes and 43 other comparisons. The analysis breaks paths recursively and prunes inconsistent choices. The recount reads only the pinned input tables. It intersects control sets, labels connected groups by merging endpoints, enumerates connected bipartitions for each forbidden pair and combines their cuts. Every irreducible repair contains a minimal separation for each forbidden pair and must equal their union. The recount tries every local three-way choice in each affected week and weights edges by the inverse number of controls. It reads no analysis output. Comparison rows use seven decimal places, with decisions made before rounding.

[Summary](summary.json) includes file hashes, support by group, cases, paths, counts, optimal link IDs and draw checks. Inventory columns are pace rows, missing peak rows, company, alone, clear company and clear alone. Support follows the first seven score columns. The screen arrays give count and digest for eligible pairs, then for connected pairs in original, nearest and drop-all order. Blocks give week, disputes, feasible choices and a digest of their sorted link lists. Certificates start with week count, assignments and minimum appearances, then the eight draw counts above.

[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, *AEON Raw Passive Acoustic Data* (2025), NOAA NCEI, [doi:10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12). The catalog gives mixed access terms. We link the archive, credit @abarsegov and earlier contributors for the derived pulse, direction and pace tables and redistribute no recordings or input rows. The [22 SHA-256 values](../faster-side.sha256) at `c8df707ac1229b0bf98614b11d9ed48c404cf089` match the Git blobs at `8d2b836245a5619f098f2ba48526efda2dee8cf8`. This rechecks derived tables, without reconstructing events from sound.
