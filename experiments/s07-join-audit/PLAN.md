# S07J frozen plan · is the S07 48 kHz ↔ DominicaCodas join wrong for audio use?

Frozen 2026-12-21 before any 48 kHz, 44.1 kHz stereo or 96 kHz clip was scored by
S07J. Seen before freezing: REPORT-IDS2 (48 kHz rank ≥ 0.9 in 15 %, 44.1 kHz
stereo 8 %, positive controls 68–85 %), #133's per-format end-pulse table, #162's
"no catalogue solution" for 48 kHz overlap groups, and a pre-plan sanity look at
40 + 40 positive-control clips (44.1 kHz mono, 120 kHz): the 0.5 s crop rule holds
there (row click within 3 ms of the predicted time for 86 % / 85 % of clicks;
44.1 kHz mono envelope peaks lag the annotation by about +1.4 ms). The claim
under test is that of IDS2; this plan is a second, separate implementation.

## Inputs
S07 = orrp/DSWP a2e5d6dd, 1,501 WAVs (verify the concatenated-digest SHA-256
69315b65… from SOURCES). S01 `DominicaCodas.csv` (SHA-256 53dd44fb…). Map under
test: IDS2 `clip_source_map.csv` (5b4c5b8c…), clips 1–1203 → DC lines; checked to
equal R2 `s07_dc_map.csv`. 120 kHz positive control: IDS2 DC chain lines whose
codaNUM2018 equals the codaNUM2018 of the clip's S19A line (200 clips). Zer0dot
`join.csv` (abf90338…) read as data for comparison only.

Blocks: 44.1k mono, 44.1k stereo, 48k, 96k, 120k (by sample rate and channels).
Positive controls (PC): 44.1k mono and 120k. 96k is an untouched boat-recording
control (not used for tuning).

## Detector (fixed by tuning on PC only)
Per channel: 4th-order Butterworth band-pass 2 kHz–min(20 kHz, 0.45 fs),
zero-phase; Hilbert envelope; 0.5 ms boxcar; divide by channel median. Peaks
above max(1 + k·MAD, rel·channel max), at least `sep` apart.
Grid: k ∈ {6, 10, 15}, rel ∈ {0.05, 0.1, 0.2}, sep ∈ {5, 10, 20} ms,
tol ∈ {2, 3} ms. Tuning set: odd-numbered PC clips. Objective: mean over clips of
[joined row supported at the anchor] − [one decoy row supported at the anchor]
(decoy = random DC row with the same nClicks from another date, seed 7). Ties →
larger k, then larger sep, then smaller tol. Held-out PC check: even-numbered PC
clips and the 96k block, reported with the same objective.

## Evidence per clip (rows with nClicks ≥ 3 and all ICIs > 0)
- Predicted click times p = 0.5 s + cumsum(ICI) (crop rule), times scale s.
- **Anchored match** a: best number of row clicks with a detection within tol,
  first click anywhere in 0.5 s ± 5 ms (0.25 ms steps), scales {0.99, 1, 1.01};
  computed per channel, clip score = max over channels. f = a / n.
- **Free match** f_free: same, pattern placed anywhere in the clip.
- **Decoys**: 40 DC rows with the same nClicks from other dates (seed per clip);
  q = fraction with anchored f ≥ 0.8; q_free likewise for free placement.
- **Neighbours**: anchored f of rows line ± k, k = 1…20 (ordering check).
- **Click count**: detections on the loudest channel inside
  [0.5 s − 7 ms, end − 0.5 s + 7 ms] vs nClicks (descriptive).
- Readable: ≥ 3 detections in the clip on some channel. Informative: q ≤ 0.25.

## Decision rule per clip
- **unreadable**: not readable, or not informative (q > 0.25).
- **supported**: readable, informative, f ≥ 0.8.
- **contradicted**: readable, informative, f < 0.5 and f_free < 0.8.
- **unclear**: otherwise.
Block rates: supported / (readable ∧ informative), with Wilson 95 % CI and a
date-cluster bootstrap 95 % CI (2,000 resamples, seed 11); chance level = mean q
over the same clips. Block verdict: **join supported** if the bootstrap lower bound
≥ 0.5 × the PC support rate; **join contradicted** if the upper bound
< 0.5 × the PC rate and contradicted > supported; otherwise **unresolved**.

## Artefact checks (all reported, none changes the frozen rule)
1. Multipath / several whales: matching ignores extra detections; report detections
   per second, the share of clips with a repeated constant-delay copy (≥ 3 pairs at
   one delay 2–60 ms), and support restricted to clips with ≤ n + 2 detections in
   the coda window.
2. Dead channel: per-channel support; channels ≥ 30 dB below the other flagged.
3. Crop: free vs anchored support; a click within ±5 ms of 0.5 s and of end − 0.5 s
   vs the same test at 36 displaced positions (±25…±450 ms); search of the joined
   row in every clip of its exact-overlap group (own overlap finder: ≥ 50 ms of
   identical multichannel PCM, same rate and channels).
4. Sample-rate assumption: scales 44.1/48, 48/44.1, 0.5, 2 and a ±3 % grid.
5. Ordering: support of row line + k, k = −20…20; overlap-pair consistency
   (overlapping clips must map to rows on one date, in the order of their offset).

## Phase 2 (only if a 48k or 44.1k stereo verdict is "contradicted")
Score every candidate DC row against each clip with the anchored match only (click
times; no type, unit, IDN, length, or any study outcome). Candidates: all DC rows of
the block's years (48k: 2008–2010; 44.1k stereo: 2005); variant: all DC rows.
Confident unique match: best f ≥ 0.9 with n ≥ 5, and every other candidate at least
two matched clicks lower. Precision is measured on PC odd clips, validated on PC even
clips and 96k (recovered = known join). On 48k it is validated by structure only:
recovered rows' Duration vs clip length − 1 s, date agreement within exact-overlap
groups, and order vs clip number. A corrected map is written only if held-out
precision ≥ 0.9; it holds clip→line locators only.

## Phase 3
For each Phase 0 use, state whether its conclusion depends on 48k or 44.1k stereo
clips, using only S07J code.

SHA-256 of all lines above this one: `dcc5f1c73e32bdd24a550aa86ee2f0a15bf30b0e4922ce94437fb873a3d4390c`
