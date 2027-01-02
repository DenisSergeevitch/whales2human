# Narwhal buzzes on approach and departure at matched range

Seven of 16 reused tag passes supplied matched exposure, spanning five tags and four of seven ship periods. Departure had 3 buzz-active minutes out of 67, versus 13 of 67 on approach. There were 3 departure-only pairs, 13 approach-only pairs and 51 pairs with neither minute active. The period-weighted contrast was −7.56 percentage points. It ranged from −10.08 to −1.67 points after leaving one period out, and from −10.71 to −5.16 points after leaving one tag out. The result is descriptive because the [registered plan](plan.md) requires five supported ship periods for an interval. It cannot resolve a five-point difference in either direction.

The phase comparison matches full visible minutes in the same tag pass at 12–16 km on 1 km range bands and gun state. Eight passes had no match and one had ambiguous covered time between a candidate and the near segment. There were 320 unmatched candidate minutes. Noncandidate minutes were dropped for range (2,998), slope (48), closest-point overlap (16) or incomplete rows (6). Relaxing the clock mask to exclude only inserted seconds changed one pass from ambiguous timing to no match. All 67 pairs remained identical.

Across the four supported periods, contrasts were −25.23, −5.00, 0.00 and 0.00 points. The two zero periods each had no directional wins. Exposure as measured here leaves open phase differences in depth, tag movement, received noise and clock time. The outcome is marked hunting buzz activity in the exposed animal. This study supplies no evidence about what another whale heard.

## Positive calibration on wider coverage

Across seven periods, 1,716 of 2,927 fully covered near minutes had same-tag, same-hour reference minutes far from visibility. Of those supported minutes, 33 were buzz-active versus 248.12 expected from the reference, an 86.70% deficit. Dropping one period at a time gave deficits from 79.62% to 97.29%. Dropping one supported tag gave 81.42% to 96.46%. The nominal clock mask gave 33 observed versus 247.87 expected in 1,839 supported near minutes. This recovers the direction of the strong near-ship suppression published in [T-2797](https://github.com/DenisSergeevitch/whales2human/pull/2797) with a different minute-level eligibility rule. Detecting a large near-ship deficit does not quantify sensitivity for the smaller matched phase contrast.

## Replay and limits

Data are S2797N, Outi M. Tervo, Susanna B. Blackwell, Susanne Ditlevsen, Alexander S. Conrad, Adeline L. Samson, Eva Garde, Rikke G. Hansen and Mads Peter Heide-Jørgensen (2021), [Tervo et al. data](https://doi.org/10.5061/dryad.000000046), [Zenodo release](https://zenodo.org/records/5181455), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Both scripts verify the file digest in the plan. The elapsed-time correction reuses the published T-2797 missing-row counts and positions, with the broader exclusion specified in the plan. Absolute encounter dates, continuous acoustic coverage and received levels are unavailable. Continuity outside identifiable clock gaps remains conditional on the release. No source rows are redistributed.

Run from the repository root with Python 3.10 or later using the source text file. The optional case file contains private row locators and must stay local. The second program reads raw rows and maps minutes back to source indices separately, then checks all paired locators and binary outcomes, period counts, weighted point estimates and calibration against the first run. A run without the optional case path prints only aggregate results.

```sh
python -I -X utf8 experiments/recheck-narwhal-range-matched-departure-recovery/score.py path/to/data_BiolLet_Tervo_etal_2021.txt --cases path/to/private-cases.json
python -I -X utf8 experiments/recheck-narwhal-range-matched-departure-recovery/check.py path/to/data_BiolLet_Tervo_etal_2021.txt --cases path/to/private-cases.json
```

This was a worktree replay of used encounters. Local analysis preceded any public Draft. The useful follow-up is another time-aligned series with matched exposed minutes on both sides and measured received noise, with enough periods for the minimum effect before unsealing outcomes.
