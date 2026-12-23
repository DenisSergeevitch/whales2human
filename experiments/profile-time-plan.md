# Does a same-campaign sound-speed profile beat one from an earlier visit?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory propagation check before timing scores

Follow the arrival caveat in [T02](../theories/current/shared-rhythm.md) and [#953](https://github.com/DenisSergeevitch/whales2human/pull/953). A fixed 1,500 m/s is often a working assumption. Compare that and a stronger same-site alternative against a local profile on **measured two-way times**. This is an independent instrument test with no whale observations. It cannot set delay bounds for a different place, a one-way path, or a specific animal.

[Tomita et al., Hokkaido GNSS-A v1](https://doi.org/10.5281/zenodo.18277176), archive SHA-256 9b2ee41377c41c379b5bf19c626b31a687a4076f8571ad5d8739239df5d7369a. Use SeaGap [definitions](https://f-tommy.github.io/SeaGapDocs/dataformat/) and [rotation convention](https://github.com/f-tommy/SeaGap/blob/7dc26d4f69dc3eadf10e729ca05aedfc265de056/src/anttena2tr.jl). I read file layout, survey dates, nominal depth ranges, platform offsets and coverage. No timing scores seen. Keep source observations and positions out of Git.

## Campaign units

All 18 site visits to G21, G22 and G23. The July 2019 visit to each site supplies a fixed calibration. For each later visit predict platform 1 round trips to transponder 4, never used to estimate speed. Take the earliest transmission per nonempty 5-minute bin of the released time scale, first file row on ties. Stop on malformed selected records. Use column 2 as reference, not the difference between timestamps. Other platform rows and other transponders do not enter evaluation.

Group sites by cruise, keeping all overnight portions together. Test cruises begin October 2020, April 2021, May 2022, April and October 2023, April 2024. Equal absolute error weights within site visit, then equal sites within cruise, then equal cruises. Require all three sites, all six cruises and ≥10 retained pings per visit. Otherwise inconclusive.

## Four predictions

Use the same two surface endpoints (antenna position plus antenna-to-transducer vector rotated by roll about y, pitch about x, then negative heading about z) and nominal seafloor position for all. Local east, north and up, flat Earth. Depth is minus up. Extend the shallowest sound speed unchanged above zero. No station corrections fitted to test times.

1. Straight-line outgoing plus incoming length divided by 1,500 m/s.
2. Same, with a separate constant per site, median apparent round-trip speed on **all** platform 1 pings to transponders 1–3 in July 2019.
3. Refracted path using the preceding visit's profile at this site, even if another site is closer in time.
4. Same path algorithm with the present campaign's measured and extrapolated profile. Both profiles are available offline. The time relative to the cast is not an acoustic forecast.

Use direct rays in horizontal layers. Split each vertical span into equal thicknesses of at most 5 m. Interpolate sound speed linearly at midpoints. Solve separately per leg for constant horizontal slowness by bisection to match horizontal range. Reject an unbracketed comparison for all models, giving counts. Verify with a separate endpoint calculation and ray solver. Check sensitivity to transponder 3 (calibration reuse for the constant) and halved layer thickness. Report counterexamples, cruise-level differences, omissions and whether differences would exceed 1 ms. Geometry estimates may themselves use the recordings.

Predict a reduction of ≥0.10 ms in mean absolute round-trip error against **each** control and a positive reduction on omission of each cruise and each site. A supported miss retires this rule. No population significance claim. Report even when nominal propagation assumptions lose. Independence from whale archives does not imply independence of repeated transponder surveys.
