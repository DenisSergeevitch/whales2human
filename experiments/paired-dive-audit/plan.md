# T01 · Public Multi-Tag Archive Audit Plan

**Date:** 2026-12-22
**Owner:** `@svetamorag` (with Antigravity agent)
**Track:** [T01 · Dive intentions](../../theories/current/dive-intention.md) · [Paired recording inventory](../../theories/current/paired-data.md)
**Status:** Exploratory public-archive feasibility audit (no behavioral outcomes fitted or scored)

## Goal and competing possibilities

[T01](../../theories/current/dive-intention.md) asks whether a fast five-click opening (`< 500 ms`) from caller A predicts a sustained dive departure by listener B beyond B's own prior depth, vertical speed, pitch, surface time, and shared dive state. Earlier Dominica 2014–2016 checks ([F05](../../theories/failed/fast-listener.md), [paired descent](../../theories/current/paired-descent.md), [one-minute departure](../../theories/current/one-minute-departure.md), [surface pairs](../../theories/current/surface-pairs.md)) left only six shallow, level paired windows (1 fast, 5 slow), zero departures, and zero matched dates with both tempos.

Since [#147](https://github.com/DenisSergeevitch/whales2human/pull/147) established the nine-gate blinded feasibility checklist (`tools/check_pair_inventory.py`), many additional multi-tag and biologging archives have entered [SOURCES.md](../../SOURCES.md) (`S590Z`/`S600Z`/`S601Z`/`S704C` CETI 2024, `S148M`, `S160W`, `S300A`, `S429C`, `S340A`, `S-PAIR-RECORDS`, `S174G`/`S344L`, `S300Z`/`S365O`, `S300C`/`S300D`, `S300E`, `S1230A`, `S1230J`, `S147M`/`S-MAU-APP`, `S185B`/`SAON`).

This audit tests two competing operational claims before touching any behavioral outcomes:

1. **Qualifying public archive exists:** At least one fresh, independent public multi-tag archive passes all nine [paired-data.md](../../theories/current/paired-data.md) gates (or provides fresh paired shallow movement windows with an annotated acoustic cue suitable for a frozen listener departure forecast).
2. **Public archive gap persists:** Zero public archives currently pass all nine gates, and every candidate archive fails at least one verifiable, pre-outcome structural gate (spent date, no simultaneous overlap, no shallow `<= 10 m` coverage, no social coda annotations, no continuous movement on B, or no bounded cross-tag clock / source verification).

## Scope, sampling unit, and prior inspection

- **Unit:** One independent public deployment group / archive row in the nine-gate feasibility CSV checked by `tools/check_pair_inventory.py`. Physical encounters shared across multiple tables (e.g., `S01` and `S19A` on Dominica 2014–2016; `S148M` and `S300A` on Norway 2017 `182a/b` and `186a/b`; `S174G`, `S344L`, `S344J`, and `S429C` on Gulf 2002 `254a/b/c`) are grouped and never double-counted.
- **Prior inspection:** Existing repository summaries (`paired-data.md`, `paired-descent.md`, `surface-pairs.md`, `dive-phase.md`, `paired-records.md`, `experiments/buzz-history/availability.md`) and public repository file headers/catalog APIs (Zenodo, Dryad, DataCite, OSF, Figshare) were inspected during scoping on 2026-12-22. Accordingly, this audit is **exploratory** and fits or scores **zero** dive-departure outcomes.
- **No raw data in checkout:** All downloaded public files stay in an external directory outside Git (e.g., `/tmp/whales2human-data/option-d/`). Only pinned SHA-256 digests, pure-stdlib scripts, and derived aggregate counts are committed.

## Nine feasibility gates (unchanged from `tools/check_pair_inventory.py`)

Each audited group is classified (`yes`, `no`, `unknown`) on the exact schema of [paired-data.md](../../theories/current/paired-data.md#blinded-inventory):

1. `fresh` — encounter dates not already spent on T01/W02/F05/F04/T-325/T-373/T-502.
2. `split_checked` — all linked tags, reannotations, and excerpts grouped by encounter/date and checked against `SOURCES.md` overlap rules.
3. `source_verified` — independent evidence distinguishing caller A from listener B (not unverified single-tag role labels).
4. `clock_bounded` — common clock or verified offset between A and B with bounded drift and acoustic travel time.
5. `both_tempos` — both fast (`< 500 ms`) and slower (`>= 500 ms`) five-click coda openings present (or documented alternative shallow dive-departure call classes).
6. `motion_a` — continuous sender A movement record (depth/posture) covering baseline and decision.
7. `motion_b` — continuous listener B movement record (depth, vertical speed, pitch) covering baseline and follow-up.
8. `prior_coverage` — shallow (`<= 10 m`), level (`>= 5 s` prior) baseline windows present.
9. `followup_coverage` — complete `>= 180 s` post-cue follow-up coverage for 60 s onset and 120 s descent to 30 m.

A group qualifies as a `candidate` if and only if all nine flags equal `yes`.

## Deterministic checks to build and verify

1. **SHA-256 pinning (`inputs.sha256`):** Verify exact byte digests of all 17 downloaded public files (plus the sorted filename-digest hash of the `S06` v2 Mendeley inventory matching `T-1230`).
2. **Dominica 2014–2016 (`S01`, `S19A`, `S06` v2):** Verify 27 `.mat` sensor files (10 multi-tag dates, 4 single-tag dates) and 30 2018 vertical-array WAVs. Run modal 4-gap (`< 2 ms`, `>= 5` matches, unique modal 1 s bin) cross-tag linking on both `S01` and `S19A` across all 8 annotated multi-tag dates (`106`, `114`, `119`, `078`, `090`, `091`, `100`, `133`) to verify whether `S19A` adds any newly anchored tag pair beyond `S01`.
3. **DSWP & CETI 2024 (`S590Z`/`S600Z`/`S601Z`/`S704C`):** Verify `manifest.csv` digests and count total rows, distinct deployments/units, minimum depth, rows at `<= 10 m` and `<= 50 m`, coda columns, and absolute UTC clock columns in `dswp/buzz_events.csv`, `dswp/trajectory_index.csv`, and `ceti2024/buzz_features.csv`.
4. **Norway 2005, 2017 & 2019 (`S148M`, `S160W`, `S300A`):** Decode `S148M` (`RDX2`) and `S160W` (`RDX3`) `mtab` tables in pure stdlib Python; verify row counts, tag counts, continuous 60 s grids, all overlapping tag pairs, exact overlap minutes, simultaneous shallow (`depth_first <= 10 m`) overlap minutes (overall and baseline), and shallow-overlap buzz/regular-click/coda counts. Separately verify `S300A` train labels, overlapping GMT pairs, and shallow buzz counts.
5. **Multi-site click catalogue (`S429C` / `S300T`):** Parse `ListOfTagsUsed.txt` to enumerate all 118 tags and all multi-tag same-day groups across regions, and verify overlap against `S06` v2.
6. **Azores PANGAEA (`S340A`) & OSF (`S-PAIR-RECORDS`):** Verify zero overlapping time windows across all tag pairs in `PANGAEA.964726` and `PANGAEA.968456`, and verify the four same-day label pairs in Burslem et al. (`956fs.csv`, `m2s4z.csv`).
7. **Blinded inventory execution:** Emit an opaque-key inventory CSV covering all audited public multi-tag and comparison collections and pass it directly to `python3 -I tools/check_pair_inventory.py`.
8. **Self-test and zero-shared-code check:** Implement `--selftest` inside `audit.py` and an independent, zero-shared-code verifier `check.py` that re-parses every file and asserts exact agreement on every integer count, overlap duration (to 0.01 min), shallow-overlap count, modal link count, and inventory summary.

## Stopping and decision rule

- If **any** fresh public group clears all nine `paired-data.md` gates (or provides fresh paired shallow `<= 10 m` movement windows with a verifiable cross-tag acoustic cue), stop the inventory phase and commit a separate frozen behavioral forecast plan before inspecting outcomes.
- If **zero** public groups qualify (`candidates == 0`), record the exact per-archive blockers, quantitative overlap and shallow-coverage counts, and the highest-leverage data request targets in `theories/current/paired-dive-audit.md`, leaving T01 open and the translation progress bar unchanged.
