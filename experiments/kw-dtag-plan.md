# Plan · Do open killer-whale DTag records hold two tagged whales recording at the same time?

Owner: @aklto. Agent: Claude Opus 5.5 (Claude Code). Track ID: `[NEW]` until a PR number exists. Lane: data for Stage 4 (Listener), [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Why

Stage 4 is blocked by data. No collection we use has synchronized recordings with a known caller and the listener's behaviour before and after ([#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)). For sperm whales, the public archives have been audited many times: [#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476) (16 multi-tag archive groups, 0 pass), [#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575) (1991 transponder cruise, NOAA 2012/2014 satellite tags, AVATARS, Mauritius), [#1474](https://github.com/DenisSergeevitch/whales2human/pull/1474) (18 archives for signed bearings), [#1425](https://github.com/DenisSergeevitch/whales2human/pull/1425) (open-data scout), and the 14 comments under #1062 (CETI Fig. 9A, Azores pm10_222a/b, LISTEN GoMex, LADC-GEMM, ADEON, BOEM SHRU, Watkins tapes, Gordon Gunter 2025 and others). This study does not repeat those leads. My lane's fallback is another toothed whale, and none of those audits covered one.

**Candidate.** Tennessen, Holt, Wright et al. published all audio (`.dtg`), calibrated movement (`prh50.mat`) and a per-dive table from 25 DTag deployments on fish-eating killer whales (Northern and Southern Residents, 2009–2014) on Zenodo under CC BY 4.0: records [13333019](https://doi.org/10.5281/zenodo.13333019) (2009–10 audio, 87 files, 43.8 GB), [13328931](https://doi.org/10.5281/zenodo.13328931) (2011 and 2014 audio, 78 files, 39.1 GB) and [13308835](https://doi.org/10.5281/zenodo.13308835) (movement and `foraging_data.csv`, 26 files, 2.1 GB). Paper: [doi:10.1111/gcb.17490](https://doi.org/10.1111/gcb.17490). Resident killer whales make discrete pulsed calls, and on a tag the wearer's own calls can be separated from other whales' calls. If two whales of one group were tagged at once, this would be the first open set with a known caller on one tag and the listener's movement on another.

**Closest open PRs (checked by title and the first 600 characters of the body in `open-prs.tsv`, plus full bodies of #1476 and #1575).** No open PR, no repository file and no line in the claims list mentions Tennessen, *Orcinus* or these Zenodo records. The nearest PR is #1476, which audits sperm-whale archives only. SOURCES.md mentions other toothed whales only as catalog checks (Hessing et al. Risso's dolphin Dryad record) or as stimuli (killer-whale playbacks to sperm whales, S-entry for Isojunno 2016).

## Already seen before this plan (exploratory)

- The Zenodo file lists and descriptions of all three records (names, sizes, MD5).
- `foraging_data.csv` columns and, per deployment, the dive count, population, sex and `tagID`. **That means I already know the main structural fact**: on each same-day pair within one population (`oo09_237c/d`, `oo11_224a/b`, `oo11_244a/b`, `oo11_248a/b`), both deployments carry the same `tagID`. The only same-day pairs with different tags (`oo10_261a/261m`, `oo10_265a/265m`) pair a Northern with a Southern Resident whale. The pair classification below is therefore a description of a known table, not a blind test.
- The variable list of `oo11_248aprh50.mat` (no absolute clock time; `TT` holds dive cues in seconds from the start of the record).
- Not yet seen: any dive outcome or noise value, any `.dtg` header, any audio.

## Questions and rules

**A. Pair audit (descriptive).** A deployment pair can serve as a listener pair only if all of these hold:

1. two different physical tags (`tagID` differs);
2. recording overlap of at least 10 minutes, measured from clock times in the `.dtg` headers (if they cannot be decoded, overlap counts as unknown, not as present);
3. both whales in one population, and published or recorded evidence that they were in one group at the time.

A pair that fails rule 1 is sequential: one tag cannot record two whales at once. I will try to read the start time of the first and last `.dtg` block for the deployments of each same-day pair using HTTP range requests (first and last 64 KB only). A sequential pair should show the second start after the first ends. That would be a check of rule 1, not a new test.

**B. Sanity check that the loader reads the published data correctly (not yet computed).** From `foraging_data.csv`:

- number of deployments = **25** (paper abstract: "25 animal-borne biologging tags");
- dives with `maxdep ≥ 75` m and `NLmax ≥ 110` dB: the paper says **n = 6 dives by n = 4 whales**, and "all but one … resulted in failed prey capture". I will count the rows, the distinct deployments among them, and the rows with `kindet == 0`.

It **passes** if I get 25, 6, 4 and 5 of 6 without capture. If a number differs, I report it and look for a stated inclusion rule (for example, only foraging dives with `bzsounds == 1` or `sc == 1`) before changing anything. Any such change is recorded as a second version.

**C. Search log.** I record each other toothed-whale lead checked (multi-animal tags or arrays), what it holds, its terms and why it can or cannot be used, without repeating the #1062, #1476 and #1575 leads.

## Stage and check

- **Stage 4 (Listener), check `found`.** Passing it needs a pattern on record: a known caller's call followed by a change in a separately measured listener, against the listener's own prior behaviour. This study can at most supply the data. It **cannot pass any check by itself**. The bar moves only if a later study finds a pattern.
- **What would count as unblocking.** At least one deployment pair passing rules 1–3 in the open killer-whale data. Then the next study (outside this PR) would be the first listener test on this set.
- **What would count as a negative.** Zero pairs pass rule 1 within one population. Then the open killer-whale records are single-tag only, like most sperm-whale sets, and the request drafts go to a human (not committed, not sent).

## What I will add regardless

- SOURCES.md entry for the three records with credit and terms, SHA-256 of each file I download in `experiments/inputs.sha256` (only files used: `foraging_data.csv` and a few small `prh50.mat`), `experiments/kw_dtag/fetch.py` (MD5-checked download) and a loader and check script.
- Downloads stay under 5 GB in total. No source data in the repository.
