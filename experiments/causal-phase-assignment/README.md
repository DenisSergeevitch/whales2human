# T-4566 · Cleaner click selections did not identify whose turn triggered the warning

Following [the source-seeded transfer test](../seeded-bearing-transfer/README.md), we asked whether the rhythm of a seeded click train could prevent a nearby rival from contaminating the comparison *before* a turn as well as *during* it. This is a measurement test on artificial sounds mixed into [four ADEON background recordings](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), not observations of four whales reacting.

**The answer depends on what is being scored.** In the primary condition, with two nearby trains running at different rates, conditioning on the learned click phase raised baseline precision from 82.3% to 95.4%. Yet neither method produced a single timely, correct-sign alert with an unambiguously assigned baseline *and* recent window. A useful way to reject rival clicks is not by itself a source identity.

| Prespecified primary measures (four dates, different cadences, 7° apart) | Bearing alone | Bearing + timing |
| --- | ---: | ---: |
| Baseline: target-only matches / selections (flat scenes) | 153/186 | 146/153 |
| Baseline: target clicks recovered / injected | 153/192 | 146/192 |
| Fixed 12 s evaluation window: target-only matches / selections (flat scenes) | 36/47 | 39/39 |
| Same fixed window: target clicks recovered / injected | 36/48 | 39/48 |
| First 0.8° / 12 s alerts timely and right-sign (signed scenes) | 6/8 | 7/8 |
| Of these, recent window unambiguously target-associated | 1/6 | 4/7 |
| Of these, **both** windows unambiguously target-associated | **0/6** | **0/7** |
| Strict alerts / **all** planned signed cases | **0/8** | **0/8** |
| First warning in a flat scene / all flat scenes | 1/4 | 1/4 |

The timing rule rejected more baseline observations: only 153 of 192 bins supplied a selection, vs 186 for bearing. Seven of those 153 selections were not uniquely target-associated: four matched just the competing train's planted time and three matched the ±8 ms tolerance of **both** trains. The seven otherwise timely phase-based warnings all lacked an unambiguously target-associated baseline. Four contained only dual-time ambiguity as the disqualifying evidence, two only rival-only associations and one both. Neither a shared match nor inclusion of a rival establishes which pulse *caused* the warning. The fixed 12 s evaluation window is not the first-alarm window. The [full condition aggregates](aggregate.json) keep the two apart.

**Controls reveal the limits.** With the target alone, both methods recovered all 8 signed turns under the strict primary-window rule. With a distant rival, both recovered 5/8. With a nearby rival at the *same* nominal period but persistent, separately drawn phase, the bearing method had 0/8 and phase had 8/8. That last result is not speaker identification: the trains can maintain their separation in time; at different rates they can pass through each other's timing gates. The clock and jitter here are deliberately schematic, not whale-specific markers.

With only a nearby rival present from the start, the phase reader attached all 163 accepted baseline clicks to that rival's timetable and warned on 1/4 flat scenes; the bearing reader warned on 0/4. Both abstained on all four untouched recordings. A second check scored **the exact same mixtures twice** after a joint gap: once with source names retained, once with the hidden names exchanged. In the fixed end window of the flat scenes the phase reader's same 32 selections changed from 32/32 target-associated to 0/32. A positive turn in the first reading belongs to the rival in the second. These are two incompatible latent interpretations of the same observations, not two independent recordings or evidence that real whales switched places.

**Decision: the frozen advancement gate failed.** Precision gains (+13.17 and +23.40 percentage points), the minimum recall and the near-flat sham condition passed. The requirements of at least four strict signed cases and at least two more than the reference both failed. The longer window and borrowed thresholds were sensitivity checks, not fallback targets. No change of thresholds, exclusions or first-alarm rule after seeing outcomes. Four purposely selected dates in two reused deployments bound this conclusion; even perfect assignment on all four would not estimate field performance. Stop changing clocks on this fixture. A claim about a real recipient first needs independent source identity and a verified recipient path.

## Design, credit and verification

- The [first local commit](plan.md), `6b343cbea9af443f97cc022ad8aa53baf6ef880a`, fixed dates, generators, pre-cue seed, abstention, qualification, windows, thresholds and score before these four files were read. Both methods have a privileged seed direction and initial target-only training, except explicit negative controls. The baseline was frozen at its actual issue, not retroactively estimated with end-window observations. Exact source paths/generations/digests in [input pins](selected.json); the [implementation note](implementation-note.md) clarifies the convenience filename label only. 4 hosts × 16 distinct raw mixtures = 64. Eight are adjudicated a second way without making any new audio. No individual identity, movement, behavioral response or language claim.
- Prior work: [#3979](https://github.com/DenisSergeevitch/whales2human/pull/3979) studied ICI-assisted track-end relinking; [#1435](https://github.com/DenisSergeevitch/whales2human/pull/1435) compared click assignment features. [#3536](https://github.com/DenisSergeevitch/whales2human/pull/3536) tested substitution; [#3948](https://github.com/DenisSergeevitch/whales2human/pull/3948) exposed look-ahead erasing pauses. Here the output is prospective joint baseline/alert purity at the original 0.8° and borrowed thresholds. See also the [T-4566 guide](../../theories/current/appearance-turn-resolution.md). Continuity is established prior art, not our invention: [Gubnitsky et al. (2025)](https://doi.org/10.1109/TASLPRO.2025.3602321), [Baggenstoss (2011)](https://doi.org/10.1121/1.3578454). No third-party deinterleaving implementation or MATLAB assets run or redistributed.
- University of New Hampshire and JASCO Applied Sciences (2020), **ADEON Raw Passive Acoustic Data**, NOAA NCEI, [DOI 10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90), accessed 2027-01-02. Credit ADEON and NOAA; [official archive, access and use](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data). The two BLE and two CHB dates are distinct from #5659/pilot dates; reused deployments, not independent animals. Native detection/calibration: @abarsegov and @lemonleks; original turn question: @a-sido; minute-grid predecessor @SeiOkami. @Djaler with OpenAI Codex designed and checked this follow-up, using separate implementations for verification.
- Independent review rechecked the frozen plan before scoring, both deployment manifests, the four file checksums and clocks, then 128 native prefixes spanning 2 hosts and 66,866 candidate row appearances (identical time/SNR; bearing difference <6e−14°), not every raw prefix. Across **all** scenes, 20,736 per-bin records, 576 method/window/threshold/label-world first-alarm decisions and 3,024 stage counts matched independent adjudication, including all six advancement gates. Repeated labels/ticks/bins are verification counts, not sample sizes. No event rows or source-derived individual measurements are distributed.

## Reproduce outside the checkout

Python 3.12, `numpy==2.3.5 scipy==1.17.0 numba==0.63.1 llvmlite==0.46.0 soundfile==0.13.1`. From this folder, use a **new private directory outside the checkout**. The first command verifies the upstream code, deployment manifests, pinned inputs and synthetic unit cases without reading audio. The second runs the complete generator, reads the four FLAC files directly from the credited archive, and checks exact aggregate results against `aggregate.json`.

```sh
python replay.py /tmp/w2h-phase-prepare --prepare-only
python replay.py /tmp/w2h-phase-run --jobs 2
```

Keep raw files, generated waveforms, full per-prefix rows, per-bin labels, alert records and host-derived diagnostics in private scratch. Do not upload them. The repository diff is limited to the frozen plan, input metadata, code, ledgers and condition aggregates.
