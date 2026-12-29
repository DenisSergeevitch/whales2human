# Can local identity choices contradict each other along a chain?

2026-12-27, before scoring repairs. Local exploratory audit by OpenAI Codex, contributor handle unassigned.

On the same spent Gulf of Maine hunting encounters as [#2389](../../discoveries/alone-or-in-company.md) and [#3130](../../discoveries/company-identity.md), this audit asks whether following all accepted identity links joins simultaneous separated tracks and whether preventing such joins overturns either appearance-level mean verdict.

## Prior exposure and limits

**Exploratory motivation already seen**, including an earlier search on Georges, 2022-07-14. Of 407 test links, 42 were disputed. Nearest spacing kept 386 links and 267 appearances. Four-link paths joined tracks 0 and 1 in AMAR507.20220714T004110Z (23.6 degrees, 240 s overlap) and AMAR507.20220714T010110Z (18.9 degrees, 90 s). In that 26-link component the reported minimum was four deletions, seven minimum solutions, four deleting only disputed links. Dropping all 42 left 365 links with no observed conflict. The published original, nearest and drop-all estimates and earlier grouping caveats are known. Pace and level under the repairs and alternative global assignments have not been scored. I expect both limits to hold, but a few heavily reused controls could move either interval.

This is a retrospective arithmetic and identity check in the [hunting question](../../theories/current/listener-summary.md). It can resolve sensitivity to inconsistent chains on these tables, with no unused encounters, new progress check or listener detection claim. A track describes ordinary hunting clicks at a bottom recorder. Either recording may come first. There is no forecast time, action horizon, assigned recipient, prior-behavior control or evidence of hearing. Different animals can share pulse spacing. Split tracks, reflected paths or copies could mimic two sources. No offset correction, waveform check, range, clock-drift bound or independent source verification is available here. Shared food and undetected companions remain plausible. Do not infer causality or identity.

## Inputs and exact reconstruction

Use only Git blobs at 8d2b836245a5619f098f2ba48526efda2dee8cf8, checking Git IDs and SHA-256 against the existing [22-file manifest](../faster-side.sha256) at c8df707ac. [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI, [2025 archive](https://doi.org/10.25921/3xxc-dy12), derived tables by @abarsegov and earlier contributors. Link only, no new audio. Follow [#3130's groups and definitions](../recheck-company-identity/plan.md). All dates of all listed deployments are spent, including cross-midnight matches and possible repeated animals across deployments. No training or independent split. Keep uncertain overlap in this same reuse category. The 2022 entrance development group is a separate reconstruction and conflict inventory only, never part of test searches or scores. No reservation or data request. Offline scope excludes a live PR or issue check.

Read experiments/who/GROUP-peaks.csv and experiments/aeon/PREFIXpace.csv and PREFIXtracks.csv.gz with these group, station and prefix triples (dash means empty).

| Group | Station | Prefix |
|---|---|---|
| 2022 (development) | aeon1 | sides- |
| 2023 | aeon1-nec | - |
| 2024 | aeon1-nec | last- |
| georges2022 | aeon2 | inner- |
| georges2023 | aeon2-ecs | sides- |
| georges2024 | aeon2-ecs | inner- |
| jordan2023 | aeon4-job | inner- |
| wilkinson2024 | aeon5-wib | inner- |
| basin2023 | aeon3-geb | inner- |
| jordan2022 | aeon4 | again- |
| wilkinson2023 | aeon5-wib | again- |
| basin2021 | aeon3 | again- |

1. Strip the final eight date characters from station_day to select station for pace and tracks. Use group, recording and whale text as the node. Reject duplicate pace or peak keys or missing zero-tilt coverage. In listed peak order filter to 4.3 < spacing < 9 ms. Require first prominence >= 12 and at least twice the next retained prominence if present. Missing or unclear peaks cannot match but still allow company screening.
2. Compare all distinct pace rows in each recording. Separation is abs((bearing difference + 180) modulo 360 - 180), overlap is min(end) minus max(start) in recording seconds. Require measured spans for overlap. Company needs a partner at >= 15 degrees and >= 60 seconds. Alone needs exactly one pace row and one distinct integer whale ID among tracks with tilt text 0. Otherwise abstain.
3. Pair every clear company row with every clear alone row in another recording of its group if 0.2 < absolute hour difference < 3 and absolute spacing difference < 0.1 ms, using parent binary floats. Require 407 links, 274 company appearances and 57 company weeks before interpretation. A dispute is a pair of company rows meeting step 2 with each other and sharing the same alone control. Flag both edges. Verify two alternatives per disputed control and company recording. Compare raw, drop every flag and [nearest](../recheck-company-identity/sensitivity.py) (restore the unique smallest rounded absolute gap in thousandths of a ms in each dispute, none on ties).

## Whole-table check and exact alternatives

For every recording in every group screen every pair, including those without a shared control. A conflict requires the two nodes in one connected component of undirected kept links, overlap **> 60 s** and circular separation **> 15 degrees**, using reported precision for these strict comparisons. Repeat with **> 10** and **> 20** as secondary screens, holding the original links and disputes fixed. Count each endpoint pair once and trace shortest paths. A single conflict falsifies global consistency conditional on distinct sources.

- For each conflicting component of the nearest graph enumerate every minimum-cardinality edge deletion that leaves no conflict, allowing any retained edge to go. Also enumerate inclusion-minimal repairs (no single deleted link can be restored), distinguishing larger repairs. Combine independent components by Cartesian product. No deletions elsewhere.
- Separately fix all undisputed links and allow either disputed link or neither in each case. Exhaustively count consistent assignments by component backtracking, rejecting any path joining forbidden endpoints. Report the number retaining one per case and the distribution of active component counts. A component counts only if it retains an edge. Maximize retained links, then minimize summed rounded spacing gaps of retained disputed links, then choose lexicographically smallest sorted retained edge list by node text (company first). This objective uses no outcomes. An unavoidable conflict in fixed links means no such solution. This is not one-to-one matching across different recordings.
- Count links, controls, company appearances, recordings, group-dates, weeks and components. Show affected weeks, and omit the week with most flagged links (lexically first on ties) for a secondary baseline and best-assignment check without refitting. Never call components verified whales. Even >= 100 components cannot establish >= 100 distinct individuals. Fewer than 100 cannot meet that gate under the proposed links.

## Scores and failure rule

Follow [the original plan](../who/company-plan.md) and [implementation](../who/company.py). For each retained edge subtract alone from company in 100 times natural log median click interval (approximate percent) and in snr plus noise (received dB). Stop on missing or nonfinite matched measurements. Average controls within each surviving appearance, then average appearances. Group by lexical company group + space + floor(hour / 168). Draw as many whole weeks as present with replacement 4,000 times, NumPy default_rng(0) integer stream (PCG64, seed reset per support, standard-library equivalent allowed). Divide each drawn total by drawn appearance count. Use linear percentiles at 2.5 and 97.5.

Score each repair, baseline and optimum explicitly. For the up to 3^21 global choices, compute each verdict exactly by factoring independent choices and certifying whole sets at once. For each distinct week support bound each draw using extrema of possible weekly totals and counts or of sums minus threshold times counts. Order the resulting bounds at the same percentile ranks. Subdivide unresolved sets until decided, down to individual assignments if needed. Never report an envelope as an attained interval. Retain per-repair scores, assignment counts, failures and a concrete witness for any reversal.

At appearance level fewer than 100 appearances or ten weeks gives no verdict. Otherwise exclusion of zero means change, inclusion of zero strictly inside (-8,8) or (-2,2) means no change beyond that limit, else open. One failing solution defeats robustness for that endpoint and family. Empty families are inconclusive. Keep the distinct-animal gate separate. The main verdict concerns only the 15-degree families above, never arbitrary deletion of other matches.

Replay from repository root with python3 -I experiments/recheck-company-identity-conflicts/analyze.py and independently with python3 -I experiments/recheck-company-identity-conflicts/recount.py. Compare hashes, edge sets, every conflict pair, cuts, feasible choices, optimum and both verdicts. Resolve differences before claiming a result. Next decisive evidence would be synchronized independent tags identifying both tracks and each matched control.
