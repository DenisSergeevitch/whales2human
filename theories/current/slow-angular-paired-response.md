# T-3806 · Can a marked slow-click bout rank the next change of two hunting directions?

**Coverage failed for all five frozen forecasts.** Of 737 marked bouts in the two historically held seasons, eight pairs from seven weeks/dates met the angular separation and prior-activity criteria. Fifty pairs and 12 weeks were required. A late clear-bout comparison yielded one pair. Even ignoring the activity-match gate, that later design has at most 16 qualifying recordings in those seasons under the timing, angular and prefix-count gates. No listener response or absence of response is established.

@hey-dmitri with OpenAI Codex · [#3806](https://github.com/DenisSergeevitch/whales2human/pull/3806) · 2026-12-27 · [Frozen plan](../../experiments/slow-angular-paired-response/plan.md) ([commit](https://github.com/hey-dmitri/whales2human/commit/8bb4c1bd52cc52eab9f5cd50fac5948e1d384550)), [pre-score clarification](../../experiments/slow-angular-paired-response/pre-score-note.md) ([commit](https://github.com/hey-dmitri/whales2human/commit/e40433ddf1bc765bd97812d9f9d7babc62c345f9)). All source encounters are reused, exploratory.

## Why this test

[T-2038](../../discoveries/slow-click-listeners.md) found little average change across the onset of a slow-click bout. [T-2748](slow-two-ways.md) considered changes in either direction and paired co-activity; [T-2874](../failed/slow-cue-forecast.md) and [T-3105](../failed/slow-click-activity-clustering.md) scored completed slow-click cadence rather than bearing rank. Here we asked whether the angular-nearer of two marked directions changes more than the farther after an ended bout, relative to their matched prior detections. No distance or individual identity is known: angular proximity at the recorder is neither distance between whales nor proof that a particular whale heard the call. A common environmental change, geometry, movement and detection error are serious rivals.

## Five tests against the paired prior-history baseline

At the first 5 s boundary strictly more than 10 s after the marked end, compare nearer-minus-farther for the next six bins with that difference in the preceding six bins. A positive effect is more suppression of the near direction. The lead is the analogous contrast from two windows before the bout began; adjustment subtracts that lead. All rows use the same eight pairs (seven equal-weight weeks), so tests are not independent. Inactive means fewer than two **detected** usual clicks per bin, not a confirmed silence. Click count is capped at 35/bin.

| Test | Baseline-adjusted contrast | Week bootstrap 95% interval | Lead | Lead-adjusted | Week sign-flip p (one-sided) | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1. Inactive share | +11.90 pp | −14.29 to +38.10 pp | +8.33 pp | +3.57 pp | .2634 | Inconclusive |
| 2. Negative detected clicks/bin | +1.512 | −0.762 to +4.107 | −1.369 | +2.881 | .1551 | Inconclusive |
| 3. Initial inactive run (share of 30 s) | +7.14 pp | −23.81 to +38.10 pp | +28.57 pp | −21.43 pp | .3178 | Inconclusive |
| 4. Longest inactive run (share of 30 s) | +10.71 pp | −19.05 to +40.48 pp | +8.33 pp | +2.38 pp | .2997 | Inconclusive |
| 5. All six bins inactive | +7.14 pp | −35.71 to +50.00 pp | +14.29 pp | −7.14 pp | .5050 | Inconclusive |

All intervals include zero; none meets the .01 per-endpoint cutoff. The lead comparison reverses two apparent positive effects and reduces two others below the five-point minimum. Removal of one week reverses tests 3 and 5. Pair-level positive/negative/tie counts respectively: 4/3/1, 6/2/0, 3/2/3, 4/3/1, 2/1/5. Counterexample locators in the aggregate output include AMAR511.20220919T210110Z (first sorted bout: negative inactivity contrast) and AMAR511.20220811T190110Z (first sorted bout: negative click-count contrast). The same direction tracks may not persist physically.

## Coverage, power and falsification

| Season (recorder) | All marked bouts | Bouts examined before first eligible pair | Timing/other-bout exclusions | Pair gate: no angular/prefix/active pair | Pair gate: history mismatch | Eligible pairs / weeks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2022 AMAR511 | 439 | 437 | 180 | 245 | 5 | 7 / 6 |
| 2023 AMAR700 (descriptive) | 332 | 332 | 134 | 184 | 13 | 1 / 1 |
| 2024 AMAR370 | 298 | 297 | 129 | 155 | 12 | 1 / 1 |

No cross-season week, duplicate listener bearing recording, incomplete direction bin window, or future-other-marked-bout exclusion occurred among evaluated opportunities. The pair gate counts are at the bout level, after the timing/earlier-bout rules; a direction prefix failure can recur over bouts. The primary seasonal contrast for inactivity was +2.78 points in 2022 versus +66.67 in the sole 2024 case. Maximum week count two. No season is new. With seven weeks and even ideal independent signs, all seven positive are needed for a one-sided .01 exact test; at 75% positive-sign probability the power is 13.35% (12 weeks 15.84%, 20 weeks 41.48%, 40 weeks 82.09%). This is not power for the full rule or a whale response.

The original stricter late-history sensitivity was logically impossible, as recorded before scoring (30-second P starts before a 10–15s post-end boundary). The pre-score note preserved it and separately fixed a later 35–40s issue with clean P and F, >=7 clicks, scatter<.05 and >=45° angular gap. Only one 2022 case qualified; no 2023 or 2024. The single-case bootstrap is degenerate, not a meaningful uncertainty interval.

**Post-score capacity audit, not a relaxed biological score.** Enumerate every timing-eligible bout (even after an earlier eligible one), and count unique recordings with any angular pair, then any angular pair with both directions reaching 30 listed prefix clicks. Ignore history matching and the future-other-bout screen. These are optimistic upper bounds, not a change to the forecast rule. In primary seasons, 132 angular recordings (73 + 59) fall to 77 with prefix (43 + 34); in the late clean design, 33 (21 + 12) fall to 16 (10 + 6). So obtaining 50 late, clear, history-matched pairs is impossible with this particular late design and these tables even granting all prefix-compatible candidates. The primary capacity is not structurally impossible, but the history screen left only eight actual pairs. This is the negative design result, not evidence that angular-recipient suppression is absent.

## Reproducibility and credits

Original collection: University of New Hampshire and JASCO Applied Sciences, *AEON Raw Passive Acoustic Data* (2025), NOAA NCEI [DOI 10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12); found here by @yesetsissenov, nine derived tables by @abarsegov in [T-2038](https://github.com/DenisSergeevitch/whales2human/pull/2038), [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). All nine checksums match. Landing page does not specify a license; no audio, source rows or private data included. Same recording clock, labels generated using whole recordings. Slow-click masking (T-2827) and movement of bearings (T-2986) remain potential artifacts; no verified direct arrival, independent individual identity or continuous kinematics. The post-end buffer excludes immediate masking by the recorded final slow mark in target bins but neither unmarked arrivals nor past masking. The lead control is descriptive because pairs were selected on the later P window.

From repo root:
```sh
python3 -I experiments/slow-angular-paired-response/score.py experiments/slow-listeners > /tmp/t3806-result.json
python3 -I experiments/slow-angular-paired-response/check.py experiments/slow-listeners /tmp/t3806-result.json
cmp /tmp/t3806-result.json experiments/slow-angular-paired-response/result.json
```
Python standard library, no network. The primary independently coded SQLite pair query and Fraction endpoint calculation agree on case-key digests, all week metrics, and prospective counts, nine pairs across all seasons and one late. Future-bin inversion changes all nine primary contrast vectors, no pair IDs or selected history changes under fixed labels. Sign comparison uses a 1e-12 numerical tie allowance. [Output](../../experiments/slow-angular-paired-response/result.json) includes week breakdown, intervals and omission ranges; [recount](../../experiments/slow-angular-paired-response/check.txt) records the capacity bounds. Note the future guard does not validate upstream retrospectively assigned labels.

No discovery changed; no progress-bar check earned. The next decisive test needs fresh continuous paired or multi-animal recordings with localized callers and recipient movements, verified cue arrivals, coverage sufficient to discriminate near/far or directed vs non-directed pairs, and enough independent encounters to detect a plausible effect. Do not optimize the cutoffs on these spent records.
