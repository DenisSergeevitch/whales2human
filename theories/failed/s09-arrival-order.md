# F01 · If these are the first arrivals, neither pulse could be a reply

**In this selected recording, the pulse marked N precedes E at buoy A and follows E at B, C and D. If each mark identifies the same respective first arrival across buoys, neither pulse could have been an acoustic response to the other.**

A reply must wait for the cue to reach the responder. Sound taking that detour cannot beat the fastest route from the cue to any buoy. Each comparison uses one buoy's clock. Clock errors between buoys can still affect which pulses we group together.

The marks come from [Jörg Rychen and colleagues' WhaleSonic recording](../../SOURCES.md#s09-whalesonic), 29 December 2023, **17:20:53–17:22:53 UTC**. E and N label two groups of sounds. We do not know the species, the number of animals involved or whether we found the first arrivals.

## Check the sound at each buoy

Times are seconds from the start of the excerpt. Negative differences mean N came first. Each of the four hydrophones on a buoy provided a separate check. We picked the strongest absolute pressure within 5 ms either side of each mark. The last column uses a different method, pooling the energy of sample-to-sample changes across all four hydrophones within 2 ms of the marks.

| Buoy | E mark (s) | N mark (s) | N minus E on elements A, B, C, Top (ms) | Pooled (ms) |
|---|---:|---:|---|---:|
| A | 97.169139 | 96.955006 | −215.42, −219.94, −215.60, −215.43 | −214.78 |
| B | 96.700412 | 96.798507 | +98.34, +97.95, +97.96, +98.14 | +98.15 |
| C | 97.150230 | 97.246965 | +94.28, +94.34, +96.87, +94.43 | +96.84 |
| D | 96.709749 | 97.231615 | +521.84, +521.59, +521.86, +521.78 | +521.89 |

All 16 signs agree with the pooled check. The six decimals locate fitted centers. Samples are 10 microseconds apart. Agreement checks the peak we picked within each pulse. It cannot tell us whether we chose the right pulse.

## What could overturn the inference?

- **A different click in the train.** In the model, E and N repeated after about 676 and 677 ms respectively. Matching the second E with the preceding N instead gives N minus E of −891.5, −579.5, −580.4 and −155.7 ms at A–D. All signs then agree. A missed click, a common train or a delayed copy could change which two events belong together.
- **A nearby peak or a different cross-buoy association.** Other detected peaks within 30 ms of E were at A −29.79, C −28.59 and D +13.28 ms. For N they were at A +12.30 and B +14.01 and +27.06 ms. None alone flips the signs. Two other recurring A/B/C combinations shared at least one of our marks. The triples (96.499661, 96.700412, 96.480698) and (97.169139, 96.798507, 97.246965) missed the nearest D peak by 48.9 and 131.1 ms respectively. The search cannot exclude alternatives it missed.
- **A missed first arrival.** A reflection or other longer path can arrive after a weaker direct signal. Under the stationary shortest-path assumption the pooled picks would need about 215 ms of differential delay at A to allow E to prompt N, or about 522 ms at D for the reverse, before allowing for pick uncertainty. Misassignment can remove the inference altogether.

We also looked for an inverted copy from the sea surface. We compared a 1 ms template of sample changes with later windows, normalized by both windows' energies, averaged the four correlations and took the most negative lag from 1 to under 18 ms. The model treats the surface as a flat mirror.

| Mark | Predicted delay at A, B, C, D (ms) | Strongest negative match (ms) | Within 0.5 ms |
|---|---|---|---:|
| E | 1.307, 4.298, 2.529, 2.132 | 1.34, 4.74, 2.47, 10.33 | 3/4 |
| N | 4.212, 12.598, 4.665, 2.364 | 6.78, 6.56, 6.64, 1.00 | 0/4 |

The earlier check normalized by template energy alone. Across 13 N candidates it found 0, 0, 1 and 5 agreements at A–D. Neither method identifies a reflection or establishes a direct path. **N's path is especially uncertain.**

## How the marks were chosen

The [original search](../../experiments/s09-order-reversal-plan.md) failed with the archive's 0.50 m array side. A, B, C and D retained only 4, 3, 0 and 3 of 1,398, 1,364, 1,258 and 984 peaks. There were **zero** A/B/C matches. After inspecting the measured delays we tried 0.40 m. This exploratory assumption leaves the true sensor geometry unresolved.

With that change, 1,004, 841, 655 and 680 peaks remained. We used the differences in arrival times to fit possible sources without D audio. Of 43,994 candidate triples, the fit produced 16,909 solutions, 2,203 with recurring delays and 343 after preventing reuse of A/B/C peaks. One prediction fell outside the usable window. Of 342 remaining predictions, 124 came within 10 ms of a D peak. Requiring the estimated vertical direction to agree within 0.10 as well gave **114 hits and 228 misses**. The median absolute timing error was 22.622 ms overall and 3.491 ms among hits.

We shifted the D search times around the clip in 199 steps of 0.6 s. This preserves the spacing of D pulses while changing which pulses coincide. The first row uses the closest retained D peak. The last row discards windows containing multiple peaks before counting each D peak once.

| D comparison | Observed | Shift mean | Shift maximum |
|---|---:|---:|---:|
| Timing and direction | 114 | 25.99 | 40 |
| Count each peak once | 111 | 25.48 | 38 |
| Single peak in window, counted once | 108 | 25.00 | 38 |

The excess concerns coincidence. **We saw D before choosing the example.** The E and N groups gave 43/61 and 13/17 matches. Of eight combinations within one second of estimated emission time, six were too early under the model. Two showed opposite orders with margins over 20 ms. The first, at estimated times 95.408083 and 95.872909 s, gave N minus E of −222.001, +89.945, +89.107 and +513.837 ms. The second is detailed above. Combinations reuse pulses. Dropping this date leaves no data.

Both selected D windows contained a single peak, each used once. Keeping the marks fixed and omitting one buoy at a time gave observed minus predicted times of +0.203, −0.203, −0.553 and +1.969 ms for E and −0.385, −1.187, −4.362 and +0.425 ms for N. The largest vertical direction error was 0.0654. This checks consistency after selection. It cannot independently validate the assignments.

Under this exploratory fit, 1,163 m implies 791 ms of travel at 1,471.091 m/s, versus 465 ms between estimated emissions. Refitting at the cast's speed extremes gave a shortfall of 319–327 ms for the chosen assignments. Other geometries could give different answers. The cast reached only 185.54 m, the sensor tilt is unknown and some fitted locations moved by up to 289 m. The sign check itself needs no fitted distance.

## What remains open

The original rhythm test found one apparent fast cue and four ordinary cues from E, none with enough stable prior N timing. Restricting gaps to 0.25–1.5 s removed the fast cue. The reverse direction yielded neither kind. We cannot infer that an animal heard a cue or failed to reply. There is no response rate to compare. The [F01 launch verdict](rapid-invitation.md) stands. An earlier cue, shared pace and independent behavior remain possible.

[PR #29](https://github.com/DenisSergeevitch/whales2human/pull/29) used other listed Norway dates. [PR #43](https://github.com/DenisSergeevitch/whales2human/pull/43) shows why waveform similarity alone cannot establish direct arrivals. [PR #57](https://github.com/DenisSergeevitch/whales2human/pull/57) examines related timing bounds. F01's dated example is from January 2, but not all previously screened minutes are known. This is a distinct documented example without a claim of independent replication.

[Replay from the archive](../../experiments/README.md#four-buoy-arrival-order) · [Next test for shared rhythm](../current/shared-rhythm.md)
