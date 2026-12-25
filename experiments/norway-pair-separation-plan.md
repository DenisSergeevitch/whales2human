# Exploratory Audit Plan: Physical Separation and Pair Validity Across All Norwegian Paired-Tag Sperm Whale Archives (2005-2019)

Status: **Exploratory retrospective measurement and data-integrity audit** (companion to [T-95 / #164](../theories/failed/two-tags.md), which showed that overlapping 2019 tags can be mounted on the *same* animal).

## 1. Audited Claim and Motivation

Across twelve merged studies in this repository ([T-95](../theories/failed/shared-foraging.md), [T01 buzz depth](../theories/failed/buzz-depth.md), [T-101](../theories/failed/pursuit-rate.md), [T-119](../theories/failed/buzz-peaks.md), [T-123](../theories/failed/duration.md), [T-95 two-tags](../theories/failed/two-tags.md), [T-174](../theories/failed/gulf-ascent.md), [T-179](../theories/failed/repeated-buzz.md), [T-199](../theories/failed/trio-choice.md), [T-216](../theories/failed/regular-time.md), [T-236](../theories/failed/mid-buzz.md), and [T-246](../theories/current/buzz-ends.md)) and more than two dozen open pull requests, temporally overlapping Norwegian sperm whale DTAG records from three field seasons (July 2005, July 2017, and August-September 2019; 7 dates, 9 distinct-whale pairs plus 2 double deployments) have been used to test whether one whale's feeding buzzes or click timing forecast another whale's subsequent diving, buzzing, or movement.

The implicit operational premise is that temporally overlapping distinct-whale tags from these Norwegian archives represent proximate companions within acoustic interaction range for feeding buzzes.

This audit tests that premise directly from the primary minute tables and official cruise reports across **all three Norwegian cruises (2005, 2017, and 2019)**:

- **Expected direction:** Because the 3S-2017 and 3S-2019-OPS protocols explicitly deployed second (non-focal) tags to sample whales at wider, uncontrolled distances from the sonar vessel (`S101T` pp. 12-13; `S164F` p. 112), we expect multiple standard "pairs" in both 2017 and 2019 to be separated by 5-60+ km, accompanied by large received-level (`SPLmax`/`SELmax`/`SEL_max_incr`) and ambient-soundscape (`UPAS`/`DW_2h`) asymmetries.
- **Condition under which the separation concern would fail:** The premise of proximate paired companions would survive only if tag-on coordinates, track/recovery geometries, simultaneous sonar range bounds, and received levels were consistent with sustained multi-hour proximity (e.g., within a few kilometers) across most of the 9 distinct-whale pairs, and if removing separated pairs left merged `S160W` forecast sensitivities (`T-174` and `T-179`) materially unchanged.
- **Strongest alternative explanations:**
  1. Large received-level differences (`SPLmax` or `SELmax`) alone can be inflated by whale depth, body shielding, or sound-speed propagation effects (typically 5-15 dB, though sometimes more near shadow zones). Therefore, received-level gaps are treated strictly as *corroborating* evidence alongside direct geographic coordinates (`S101T` Table 3.7, `S148M` focal `Lat`/`Lon`, `S164F` Table 3.8 & track figures) and exact triangle-inequality range bounds (`S160W` `25 - SL_hrange_min`).
  2. Recovery-position separation includes post-detachment surface drift (notably 9.66 h on `sw17_186a`); therefore, tag-on positions, focal minute-by-minute `Lat`/`Lon` tracks during active attachment, and during-exposure acoustic bounds are always reported separately from recovery positions.
  3. High lagged depth correlations (e.g., `sw19_255b/255c`) could reflect either a clock offset or shared ~55-65 min dive periodicity across distant whales; we separate these directly via simultaneous sonar onset alignment (`SEL_max_incr` / `SPLmax`) and an explicit long-range negative control (`sw19_254a/255b`, tagged 58.56 km apart).

## 2. Transparency on Prior Data Inspection and Prior Repository Credit

This is an **exploratory retrospective audit**. Before freezing the script, we inspected all five primary sources listed in Section 3, visually inspected the track maps in `S101T` (Figures 2.1, 3.4, 3.5) and `S164F` (Figures 3.5, 3.7, 3.12, 3.14), and inspected the merged scripts `experiments/gulf_ascent.py` and `experiments/repeated_buzz.py`.

We explicitly credit related open and merged contributions:
- **Merged [#164](../theories/failed/two-tags.md) (`@vezmenov`):** Identified `sw19_248a/b` and `sw19_250a/b` as same-whale double deployments from `S164F` Table 3.1 note 1 and Figures 3.8-3.9. Here we reuse those two same-whale pairs as empirical calibration controls for bin-phase range error (`<= 0.25 km` at `-24.8 s` offset on `250a/b`).
- **Open [#339](https://github.com/DenisSergeevitch/whales2human/pull/339) (`@ildarshidullin-png`):** First computed the 2019 `SL_hrange_min = 25 - DISTmin` session-level lower bounds (`241a/b: 0.75/1.39/2.04 km`; `244a/245a: 22.86/23.56 km`; `255b/c: 5.55 km`) and baseline lag-0 depth correlations, while explicitly noting that `S148M` lacked positions for both whales in 2005 and 2017.
- **Open [#333](https://github.com/DenisSergeevitch/whales2human/pull/333) (`@9yocat-rgb`):** First noted the duplicated Table 3.8 tag-on coordinate and GPS filename between `sw19_255c` and `sw19_255d` in `S164F` and used `sw19_254a` as a separate-experiment track comparison (`S164F` Figs 3.11-3.12).

The genuinely new contributions of this audit are:
1. Full 2017 separation and geometry audit combining `S101T` (`TNO-2018-R10958`, Table 3.7, Figures 2.1/3.4/3.5, pp. 10-13 & 90) with `S148M` minute-by-minute focal `Lat`/`Lon`, `Bathy_First`, simultaneous sonar `SPLmax`/`SELmax` gaps (`40-53 dB`), and `UPAS_tsince` asymmetries on `sw17_182a/b` and `sw17_186a/b`.
2. Full 2005 geometry and incidental-sonar audit combining `S95T` (Teloni et al. 2008, p. 124 visual tracking limits) with `S148M` `UPAS` `SPLmax` windows on `sw05_199a/b/c`.
3. Full 2019 cruise-report geometry and protocol audit combining `S164F` Tables 3.2/3.8, p. 112 second-tagging limits (`<= 2 h`, `<= 3 nmi` / `<= 1 nmi` offshore), Figures 3.5/3.7/3.12/3.14, `250a/b` empirical bin-phase calibration (`<= 0.25 km`), `SEL_max_incr` clock-sync & `32.1 dB` RL gap, `DW_2h`/`UPAS_2h` ambient mismatches (including `259a/b`'s 3-hour blackfish mismatch and `244a`'s 165 missing `BUZZ_pres` minutes), and the 58.56 km `254a/255b` lagged-periodicity negative control (`r = +0.819 @ +24 min`) vs cross-day surrogates.
4. Direct sensitivity re-audits of both merged `S160W` forecast studies in `main`: [T-174](../theories/failed/gulf-ascent.md) (`experiments/gulf_ascent.py`) and [T-179](../theories/failed/repeated-buzz.md) (`experiments/repeated_buzz.py`).

## 3. Primary Sources and Checksums

All primary files remain outside the repository; the audit script verifies SHA-256 digests before computing:

1. **S148M** (`Manuscript_mtab_etab.Rd`, Isojunno et al. 2020, University of St Andrews, CC BY 4.0):
   `SHA-256 = 966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`
2. **S160W** (`Supplementary_data.Rdata`, Wensveen et al. 2025, commit `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`):
   `SHA-256 = aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`
3. **S101T** (`TNO-2018-R10958.pdf`, Lam et al. 2018, 3S-2017 cruise report):
   `SHA-256 = 1a3e36322a4ab6c0104925e7a4bc829a7347bf060e8b95fb05a7310462c50889`
4. **S164F** (`3s2019_report.pdf`, Kvadsheim, Lam et al. 2020, FFI-RAPPORT 20/01749, 3S-2019-OPS cruise report):
   `SHA-256 = 204ab773f3a29f212563e7c801afc54b4640a433c03f39f147d762a3b3a0ec07`
5. **S95T** (`teloni_et_al_2008a.pdf`, Teloni et al. 2008, *JEMBE* 354:119-131):
   `SHA-256 = 2ff54b9186b8a87b1600a0ccba0c48468d2ebc3167c266f7e14f37c262860d5f`
6. **Wensveen et al. (2025) article PDF** (*Marine Pollution Bulletin* 214, 117742, CC BY 4.0, Section 2.4 field definitions for `SL_hrange_min = 25 - DISTmin`, `SEL_max_incr = SELmax - 60`, and `DW_2h` / `BF_2h`):
   `SHA-256 = 79b7477fa872103c6572354977cbdf8e1d91480e5de35b80b6b72685c80d3002`

## 4. Planned Analysis Sections and Verification

`experiments/norway_pair_separation.py` will execute six deterministic checks from the verified archives:
1. **2005 Trio (`S148M` / `S95T`):** Overlap spans, lag-0 and peak-lag (`-35..+35 min`) depth correlations, and `UPAS` `SPLmax` windows comparing `sw05_199a`, `sw05_199b`, and `sw05_199c`.
2. **2017 Pairs (`S148M` / `S101T`):** Exact Haversine distances and bearings from `S101T` Table 3.7 (tag-on and recovery), `S148M` `Lat`/`Lon` parity check against Table 3.7, minute-by-minute focal distance from non-focal tag-on by experimental phase (`Baseline`, `NS`, `MPAS`, `CAS`, `HPAS`), simultaneous exposure onset-minute sync and `SPLmax`/`SELmax` gaps, `Bathy_First` gaps, `UPAS_tsince` asymmetry, and depth lag correlations.
3. **2019 Pairs (`S160W` / `S164F`):** All 11 temporally overlapping tag pairs (2 same-whale controls + 9 distinct-whale pairs): Table 3.8 tag-on time/Haversine gaps vs `S164F` p. 112 protocol, `248a/b` and `250a/b` empirical bin-phase range calibration, running-minimum triangle-inequality lower bounds (`25 - SL_hrange_min`, under both nearest-minute `<= 30 s` and floor-minute alignments, distinguishing strictly-decreasing instantaneous bounds from session maxima), `SEL_max_incr` clock-sync alignment and peak RL gap, `DW_2h`/`UPAS_2h` ambient agreement, `sw19_244a` missing `BUZZ_pres` block, and lagged depth correlations (`-35..+35 min`) against all cross-day surrogate pairs (`|delta_date| >= 2 days`, overlap `>= 240 min`).
4. **Merged `T-174` (`gulf_ascent.py`) Sensitivity:** Exact self-contained leave-one-pair-out replay on all 4 standard 2019 pairs, omitting `244a/245a` (3 pairs), and restricting to non-divergent `241a/b` and `259a/b` (2 pairs), matching `experiments/gulf_ascent.py` bit-for-bit on the original 4-pair specification.
5. **Merged `T-179` (`repeated_buzz.py`) Sensitivity:** Direct replay of `experiments/repeated_buzz.py` quantifying the training-set share from separated 2017 pairs (`89/178`), the 4-pair test log-loss saving (`-.001720`), the 3-pair saving omitting `244a/245a` (`-.003990`), and the 2-pair saving on `241a/b` and `259a/b` (`-.005424`).
6. **Independent Cross-Model Audit:** Before opening a PR, run independent recalculation and adversarial review via OpenAI Codex (`gpt-6.3-astra`) and Claude Opus 5.5 directly against the raw archives and cruise reports.

## 5. Planned Reproduction Command

```sh
python3 -I experiments/norway_pair_separation.py \
  --s148m "$D/Manuscript_mtab_etab.Rd" \
  --s160w "$D/Supplementary_data.Rdata" \
  --s101t-pdf "$D/TNO-2018-R10958.pdf" \
  --s164f-pdf "$D/3s2019_report.pdf" \
  --s95t-pdf "$D/teloni_et_al_2008a.pdf"
```
(The PDF arguments are optional SHA-256 verification checks; all numerical tables reproduce from `--s148m` and `--s160w` plus the published coordinates encoded from `S101T` Table 3.7 and `S164F` Table 3.8.)

---

## 6. Post-Audit Corrections and Review Refinements (2026-12-21)

Preserving the original exploratory plan above word for word, the following corrections were applied after recalculation and peer/maintainer review:

- **Owner, units, and exclusions:** Accountable contributor `@antonakulov`. Units of comparison are tag pair (9 standard distinct-whale pairs across 2005, 2017, and 2019, plus all 7 remaining overlapping 2019 pairs: 2 same-whale controls, 2 `sw19_255d` trio pairs, and 3 `sw19_254a/255*` cross-experiment pairs), overlapping minute, active exposure session, and forecast case. No binary programmatic proximity threshold is imposed from tag-on distance alone. For cross-day surrogates, the primary null retains one deployment per distinct individual (excluding double-tag copies `sw19_248a`, `sw19_250b`, and repeat-tagged `sw19_253b` per Wensveen et al. 2025; `sw19_255d` is retained where overlap reaches `>= 240 min`).
- **Zero redistributed coordinates (superseding Section 5 note):** Because `S101T` (`© TNO, all rights reserved`) and `S164F` (`link only`) prohibit redistributing raw positions or tables, `experiments/norway_pair_separation.py` requires the local SHA-256-verified PDFs (`--s101t-pdf`, `--s164f-pdf`, `--s95t-pdf`), parses Table 1 (`S95T`), Table 3.7 (`S101T`), and Table 3.8 (`S164F`) directly from them at runtime with zero coordinates embedded in code or commit history, and outputs only derived distances, elapsed times, and summaries. Optional `--wensveen-pdf` verifies the sixth SHA-256 directly in code.
- **Sign typo corrected:** The `sw19_254a/255b` lagged depth correlation peak in Section 2 is at `-24 min` (`r = +0.8189`), not `+24 min`.
- **Protocol correction:** `S164F` (printed p. 110 / PDF p. 112) limits the tag boat to `<= 3 nmi` from `HUS` (`1 nmi` offshore) and `<= 2 h` per second-tagging attempt while explicitly aiming for *"the one closest to the first tagged whale"*. We remove any claim of protocol violation on `244a/245a` (a next-day focal switch per Table 3.2) and drop programmatic protocol-violation labels.
- **Acoustic and forecast refinements:** Report both `UPAS_tsince == 0` active minutes and `GMOO_tsince == 0` active minutes in 2017 (showing shared early/late-Baseline detections before exposure divergence); remove `DW_2h` agreement percentage as separation evidence after same-whale controls (`248a/b` `24.7%`, `250a/b` `22.8%`) showed it reflects annotation coverage on duplicate tags; compute exact window-inclusion triangle-inequality bounds (`t_far >= t_near` on strictly decreasing bins `j >= 1`); run all four leave-one-pair-out omissions on `T-174` (using exact frozen roles, 4-minute ascent horizon, and LOO split from `experiments/gulf_ascent.py`) and `T-179` (using exact frozen roles, reversal horizon, and 2005/2017-to-2019 split from `experiments/repeated_buzz.py`); and update the merged Norwegian corpus count to include newly merged `T-368` and `T-372`.
- **Peer-review scope refinement (`S299R`):** Following `@vezmenov`'s review comment on PR #401, added optional `--s299r` (`Supplement_data.csv`, Isojunno et al. 2022, SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, also used in `#299` and `#385`) to distinguish absent direct simultaneous paired fixes in `S148M`/`S101T` from model-reconstructed onset positions in `S299R` during 2017 Baseline and exposure phases, including `a`-side and `b`-side endpoint parity checks against `S101T` Table 3.7.
- **Maintainer-review wording and history hygiene:** Rewrote the PR branch cleanly onto `main` so no commit in branch history contains `S101T` Table 3.7 or `S164F` Table 3.8 coordinates; reserved `"direct"` exposure separation strictly for the 2019 `SL_hrange_min` bounds, described 2017 exposure separation as estimated from `S299R` model tracks (`51-65 km`) and consistent with the `+40.4 to +53.1 dB` received-level gaps and phase-end kinematic bounds, and removed subjective feasibility labels on `182a`'s straight-line speed bounds.
