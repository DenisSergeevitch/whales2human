# Can a lone track be the control for two simultaneous hunters?

Owner @SeiOkami, with a Codex agent. This is an exploratory identity audit of [T-2389](https://github.com/DenisSergeevitch/whales2human/pull/2389), frozen before counting its collisions. [T-2310](https://github.com/DenisSergeevitch/whales2human/pull/2310) measured how often simultaneous tracks have similar pulse spacings. [T-2788](https://github.com/DenisSergeevitch/whales2human/pull/2788) checked the reverse error of splitting one whale by a change in its sound. T-2389 grouped appearances to address repeated counting. Here the question is whether a specific lone recording is assigned to concurrent company tracks in the original comparison.

The acoustic feature is the spacing between pulses in the ordinary echolocation clicks of a tracked hunter. The hypothesized direction is that some lone controls will match two simultaneous, spatially separated hunters and that removing their disputed edges will reduce pair support. A rival is that two direction tracks are copies or segments of one source. Another is that generic pulse-spacing collisions exist but never enter these comparison pairs. The measurements are at the bottom recorder. There is no identified recipient or evidence of what it heard, and no action forecast. The comparison is retrospective and uses recordings on either side of an appearance.

## Inputs and earlier exposure

All inputs are repository-derived S-AEON tables pinned at [8d2b836245a5619f098f2ba48526efda2dee8cf8](https://github.com/DenisSergeevitch/whales2human/tree/8d2b836245a5619f098f2ba48526efda2dee8cf8). Read exactly the blobs at that revision and verify their Git object IDs. Credit the University of New Hampshire and JASCO Applied Sciences for the recordings, NOAA NCEI for archiving them ([DOI](https://doi.org/10.25921/3xxc-dy12)), and @abarsegov and earlier contributors for the published track and pulse-spacing tables. See the [source terms](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/SOURCES.md#s-aeon-aeon-recordings). Link inputs and publish aggregate counts and original code only.

Group and table mappings are from the pinned [company.py](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/who/company.py), [who.py](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/who/who.py) and [way.py](https://github.com/DenisSergeevitch/whales2human/blob/8d2b836245a5619f098f2ba48526efda2dee8cf8/experiments/who/way.py). In each row read the named pulse-spacing table under experiments/who, and the pace and bearing files under experiments/aeon.

| Group, pulse-spacing filename stem | Station prefix | Pace and bearing files |
| --- | --- | --- |
| 2022, original development | aeon1 | sides-pace.csv, sides-tracks.csv.gz |
| 2023 | aeon1-nec | pace.csv, tracks.csv.gz |
| 2024, extends to 2025 | aeon1-nec | last-pace.csv, last-tracks.csv.gz |
| georges2022 | aeon2 | inner-pace.csv, inner-tracks.csv.gz |
| georges2023 | aeon2-ecs | sides-pace.csv, sides-tracks.csv.gz |
| georges2024 | aeon2-ecs | inner-pace.csv, inner-tracks.csv.gz |
| jordan2023 | aeon4-job | inner-pace.csv, inner-tracks.csv.gz |
| wilkinson2024 | aeon5-wib | inner-pace.csv, inner-tracks.csv.gz |
| basin2023 | aeon3-geb | inner-pace.csv, inner-tracks.csv.gz |
| jordan2022 | aeon4 | again-pace.csv, again-tracks.csv.gz |
| wilkinson2023 | aeon5-wib | again-pace.csv, again-tracks.csv.gz |
| basin2021 | aeon3 | again-pace.csv, again-tracks.csv.gz |

Treat each group after 2022 as part of the original spent test set. Report 2022 separately. Never pool recording-level views as independent observations. Keep physical deployments intact and group appearances by the company recording date and the original recorder-week key, group plus floor(hour / 168). No uncertainty estimate from clicks or independent replication claim. Previous exposure includes T-2389's published aggregate result, grouping and minimum-support caveat, the generic collision results of T-2310 and the one-source split results of T-2788. The actual collisions in these pairs have not been counted for this audit.

## Reconstruct the original matches

1. Filter each pace table to rows whose station_day with the last eight characters removed equals the station prefix. Join each row to the group’s -peaks.csv by recording and whale, using the same text for both keys. A missing peak row may still contribute to company status. In the original listed peak order, keep peaks strictly above 4.3 ms and below 9.0 ms. A best peak is clear when the first retained peak has prominence at least 12 and at least twice that of the next retained peak if present.
2. Within each recording, compute circular separation as the absolute value of (bearing difference + 180) modulo 360 minus 180. Two pace tracks meet the company test if separation is at least 15° and min(end) minus max(start) is at least 60 s. A track is in company if at least one other pace track in its recording meets that test with it. A track is alone if its pace row is the only one in the recording and the bearing file contains exactly one distinct integer whale ID among rows at the same station prefix and recording with tilt equal to the text 0. All other tracks are ineligible as company or alone unless their respective rule holds.
3. Form every edge between one company track and one alone track in different recordings within the same group. Require clear peaks on both tracks, absolute hour difference strictly above 0.2 and strictly below 3.0 hours, and absolute spacing difference strictly below 0.1 ms. Either order qualifies. A company appearance is one company-side pace row, even if two or more alone recordings match it. A lone control is one alone-side pace row. The original per-appearance edge weights are 1 divided by the number of eligible alone matches of that appearance. Start with the full published rule and reconcile the test-set support with the published 407 edges, 274 appearances and 57 weeks before interpreting differences.

## Collision and abstention

Within each group and company recording, collect all company endpoints of the original edges that share one lone control. Enumerate unordered pairs of distinct endpoints in that set. A collision needs their own separation of at least 15° and their own overlap of at least 60 s. They cannot qualify through an unrelated third track. Flag every incident edge meeting this simultaneous-pair test, once per edge even if there are several witnesses. Remove all flagged edges together and keep edges with no qualifying witness. Count multi-hit control-by-company-recording sets without a qualifying pair separately. A lone track reused across different company recordings is outside this collision test.

Compare baseline and abstention by stratum and recorder-week. Report original and surviving edge, unique lone control, company appearance and recorder-week counts. Report distinct witness pairs, control-by-company-recording sets with a witness, company appearances with any loss, and those with no edges left. Report the sum of original weights removed as a support diagnostic. For surviving support each retained appearance again totals one across its remaining edges. Summarize the most affected week and counts after leaving it out, identifying it by greatest flagged-edge count, breaking ties lexically by the original recorder-week key. Keep individual case locators in the private replay only. No level or pace outcomes are needed for this audit.

One qualifying witness establishes that the original rule assigns incompatible identities if both distinct tracks are real different whales. Zero qualifying witnesses rejects this particular observed collision mechanism in the reconstructed pairs. A direction-track copy or split would leave biological identity unresolved. Report any failure to reproduce original support, track-coverage gaps or ambiguous input keys separately. This tests the support of the comparison, with no verdict about whether real company affects a whale or whether the prior effect interval would change.

Replay from the repository root with `python -I experiments/recheck-company-identity/score.py`. Recheck the decisive counts with `python -I experiments/recheck-company-identity/check.py`, using a separate enumeration of original edges and candidate simultaneous company pairs from the same pinned tables. Both commands are for the implementation after clearance.
