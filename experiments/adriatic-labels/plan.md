# How often do repeated species labels change which click runs qualify?

27 December 2026 · @eugeneasib with OpenAI Codex · exploratory audit. [RenatBogdanov](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8011212523) identified this deposit. Our [prior check](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8117332359) linked the annotations to detections. [T-3562](https://github.com/DenisSergeevitch/whales2human/pull/3562) found that timing can separate constructed labels on other recordings. Here a small number of disputed marks could remove many otherwise usable series, or concentrate in a few already mixed runs. Only the event totals below are known. No run or day counts inspected. No caller, recipient, behaviour, sound classification or future prediction.

## Pinned inputs

[Constaratas et al., DataverseNO v1.0](https://doi.org/10.18710/38HOYX), CC0, [methods](https://doi.org/10.1111/mms.13204). One southern Adriatic station. Use only ADRIA_JD 01 and 02. Read just the two annotation matrices and corresponding TPWS MTT time vectors. No other deployments, audio, amplitudes or spectra. SHA-256 for annotation file bytes and original flattened MTT as little-endian float64.

| Period | File ID and annotation digest | File ID and MTT digest |
|---|---|---|
| 01 | 206690 · 6e110349f0a0ce8eca73e4308e66727e64bc61897ef103efc47e24e39901d103 | 206689 · baa922d0a2e4a2f7c0047c0819b048bd616569119664a9595ee8e3cf0985810a |
| 02 | 206691 · e3ad2577a39c042d3c12631f96d3029937bd0582cdc97acac6064afd6ce8b4ac | 206688 · 0b924a4d4e5eb0cc1315e0750e29dd619952f96d9578b4dd22a9630d85ab995e |

Stop on any mismatch. Require 3,304,355 finite detections, unique within each period. Match 88,205 annotation rows at exact stored time within period, no rounding. Require 87,920 distinct annotated times, including 145 with two codes of 3 and 140 with both 1 (sperm whale) and 3 (Cuvier's beaked whale). Each maps to one detection. A +1 day annotation shift must yield no matches.

## Fix boundaries independently of labels

Sort all MTT times within each period, preserving original row indices. Start a new run at the first detection or when the difference in stored MATLAB days times 86,400 exceeds 1.5 s. Repeat independently at 0.5 and 3 s to probe fragmentation and merging. These operational gaps do not establish silence. The time vectors alone cannot distinguish recorder downtime from missing detections or exclude shorter interruptions. Never connect periods. Keep runs across midnight intact, assign descriptive counts to the first day (floor of stored time), and group transitively linked days within each period for omissions and later splits.

Fix the denominator for each gap at all runs with at least three detections and at least one original annotation, including disputed ones. Report losses to short runs and then to no labels. Keep every detection and every boundary in all four policies.

- Main. Keep a repeated equal code once. Leave conflicts unlabelled. Require 18,303 sperm whale and 69,477 beaked whale labels.
- Strict. Remove labels at every repeated time. Require 87,635 remaining.
- Two sensitivity checks. Starting from main, set every conflict to 1, then in a separate run every conflict to 3.

A run qualifies for one species only if at least three detections and at least 80% of all detections have labels, with all assigned labels agreeing. Otherwise abstain. This deliberately requires two labelled intervals' worth of marks and limits missing labels without treating them as background. Unlabelled detections still count toward run length.

## Decision and handoff

For each policy report changes from main between the three outcomes (1, 3, abstain). The primary fraction is runs whose outcome differs under **any** alternative divided by the fixed denominator. Give counts and fractions by period and first day, pooled and after dropping each linked group of days, empty denominators unavailable. Report the number of runs and days containing each kind of repeated timestamp by actual event day. Count stable eligible runs per species separately. If any outcome changes, reject interchangeable cleaning rules. If none does, limit that conclusion to these rules and inputs. The two assignments alone need not bound arbitrary mixtures.

Independently reconstruct affected runs from ordered timestamps and annotation multiplicities. Make stable membership reproducible locally by period and zero-based sorted run start, including the mapping to original detector rows and linked days. Use the 1.5 s rule for downstream work, retaining only runs eligible for the same species in all four versions for the stable subset. Preserve the other policies for sensitivity. Publish summaries only. Neither a pure set of labels nor a run establishes a single animal or a social coda.
