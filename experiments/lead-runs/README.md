# Does a new first voice keep starting first?

[T02 verdict](../../theories/failed/sustained-lead.md) · [decision log](PLAN.md) · [archive search](search.md) · [researcher credits](../../SOURCES.md#s19a-retagged-deployment)

**Exploratory.** Among 24 observable changes of order, the second voice
started three consecutive pairs 17 times, including the change. After
the original voice started twice, it also started both subsequent pairs
64 of 93 times. The new leader showed no convincing extra persistence.
A 16-coda example survives a two-receiver check. Individual emitters and
a mechanism for handing over the initiative remain unverified.

Follow-up by @Bzunami with Codex. The first commit `7493b8f`
records the design, previous exposure and failure criteria. Subsequent
commits retain lower scores, amendments, exploratory tests and corrections.
This branch can be read independently of the earlier local one-pair
study. The [parent question](../../theories/current/shared-rhythm.md)
and [W03 discussion](https://github.com/DenisSergeevitch/whales2human/pull/36)
concern timing. This study requires six additional consecutive starts
after the opening pair. Recounting known dates supplies no fresh validation.

## Reproduce

From the repository root, with CPython 3.12 (tested 3.12.13), curl,
a working libsndfile installation or the binary SoundFile wheel, and a
writable temporary directory outside the checkout, run the following.

```sh
WORK="$(mktemp -d)"
EXP=experiments/lead-runs
python3.12 -m venv "$WORK/venv"
PY="$WORK/venv/bin/python"
"$PY" -m pip install -r "$EXP/requirements.txt"
"$PY" -I -B "$EXP/fetch.py" "$WORK/data" tables
"$PY" -I -B "$EXP/replay.py" "$WORK/data" --out "$WORK/tables" --tables-only
```

This small route verifies 29 files and includes order, attribution,
time-path bounds, earlier clicks, control shifts and independent recounts.
For movement, waveform and catalogue checks use the same shell and run

```sh
"$PY" -I -B "$EXP/fetch.py" "$WORK/data" tables sensors audio may more
"$PY" -I -B "$EXP/replay.py" "$WORK/data" --out "$WORK/results"
```

The full cache has 1,553 inputs, about 1.2 GiB. Only `fetch.py` needs
network access after setup. Public hosts may throttle, expire or change a
download. Keep verified files and retry a failed download, or place the
original byte-identical item at the named cache path. Hash mismatches
are errors. Use a **new output directory** for each replay. Run without
Python optimization so the checks stay enabled. No pretrained model,
annotator decisions during replay, or separate data from a fork are needed.
The literature and accessibility notes in [search.md](search.md) are
manual. The final line should be `Verified derived counts, locators and challenges`.
The two replays should agree on every shared result. Last digits of
floating point diagnostics may depend on platform.

| Input | Selection and provenance |
| --- | --- |
| [inputs.tsv](inputs.tsv) | SHA-256, relative file, URL and [source ID](../../SOURCES.md). S19A is the **full** 3,933-row retagged table at `aab40e2`, stored under the historical cache name `S19A/sw103a.csv`. S01 is the earlier dialogue table at `7228c8e`. S04 has 27 May first worksheets, one view per selected episode. |
| [motion.tsv](motion.tsv) | Fourteen S06 v2 tag files with digest, size, archive ranges and fallback URL. This includes both April tags. Use the tag's own time. |
| [clips.sha256](clips.sha256) and [more.sha256](more.sha256) | All 1,501 numbered S07 WAVs at `a2e5d6d`, split into 219 stereo 120 kHz files and the remaining 1,282. The `more` option also gets S01's historical Dominica catalogue, pinned in [fetch.py](fetch.py). |
| [may-mono.tsv](may-mono.tsv) | Eight S04 single-channel FLACs, five labelled checks and three unlabelled candidates. See the limits in `may.py`. |

The repository includes code, identifiers and digests. Source audio,
movement files and annotations remain with the original collections.

## Unit, prediction clock and exclusions

1. Count one S19A deployment per date, largest original row count then
   alphabetical tag. Use local positive Whale labels and preserve every
   intervening voice. No label follows an animal across recordings.
   Keep other tags only for matching. Of 233 original RECs across 23 tags,
   157 RECs (3,185 rows) on 14 dates enter screening. Reject five entire
   RECs with tied first clicks (1,000 rows, including 838 under the truncated
   `sw061b00` name). Split at ten other invalid calls. That leaves 151
   RECs in 159 pieces, 2,175 codas and 12,255 marked clicks.
2. A pair is two adjacent codas starting at most 1.5 s apart, distinct
   sources and positive lag. Walk left to right. Advance by two on a match,
   one on a miss. Each continuation must be the very next two starts by
   these same voices. Both must occur strictly after 0.5 s and within
   8 s of the preceding pair's second start. No skipping, crossing
   boundaries or imputing silence. Measurement is at the recorder.
3. Label the opening pair AB. After BA, score at its second onset + 0.5 s.
   Success requires two more BA pairs. After AB AB, compare two further
   AB pairs. In the separate earlier forecast, stop at B in the initial
   AB + 0.5 s and predict all three following BA pairs. Entry is early
   at <=0.5 s from A. In either analysis availability of follow-up,
   grouping and assignment are retrospective. Eligibility is not a
   prediction that the two whales will call again.
4. All 586 openings, with locators and stopping reasons, go to
   `openings.csv`. The `leaders` string gives one first voice per pair,
   so `ABBB` means AB BA BA BA. Lines count the CSV header as 1.
   `held` means the leader of pair two started pairs three and four.
   Overlapping windows reuse calls. Date summaries, omissions and a
   left-to-right disjoint analysis are included. Uncertainty from 50,000
   whole-date resamples is descriptive with few contributing dates.
   No count of independent encounters can be inferred from the REC names.

## Reproduction map

Each script writes a text log of the same stem unless indicated. Start
with the first three rows. Later rows challenge the interpretation.

| Files | Reproducible check |
| --- | --- |
| [runs.py](runs.py), [leadership.py](leadership.py), [context.py](context.py) | 320 observable transitions. 78 changes in 45 RECs on 13 dates. Of 48 with one further pair, 34 kept the lead. Of 24 with two, 17 did. Of 16 with three, 10 did. Of 13 with four, 7 did. Requiring A to lead at least twice before a change yields 6/9, three times yields 0/2. |
| [checks/recount.py](checks/recount.py), [checks/challenge.py](checks/challenge.py) | Separate source-level implementations. Compare `recount.json` and `challenge.json` to `openings.csv` and `pairs.json`. The recount partitions 78 into 17 retained, 15 known losses (14 immediate), 46 unresolved. Eight of the losses lack a second follow-up pair. |
| [before.py](before.py), [direction.py](direction.py) | Early vs later among complete openings 13/59 vs 4/58. Among observed changes 13/18 vs 4/6. Disjoint windows 5/24 vs 3/29 before change. Of 26 centres with three pairs each way, both forward positives are also backward positives. Same source on both sides of the interruption, rows 1614 and 1697 on 26 March. |
| [clocks.py](clocks.py), [phase.py](phase.py), [checks/grid.py](checks/grid.py) | Tempo forecast, offsets, rotations, exact phase integration and independent grid. In 42 eligible intact blocks, 9/12 vs conditional 71.24% or 73.96%. The initial 4,096-point grid missed a 0.02 tolerance (worst 0.03738). Refining affected blocks to 32,768 brought all discrepancies below 0.008. The coarse failure is printed too. |
| [views.py](views.py), [april.py](april.py), [suffix.py](suffix.py), [mismatch.py](mismatch.py), [paths.py](paths.py) | Match before testing role order. A 16-coda agreement on 1 April 2015 and an eight-coda disagreement on 29 April 2014. Click-one-blind matching is post hoc. It leaves the original 2 ms failure on coda 13 intact. |
| [prefix.py](prefix.py), [calibration.py](calibration.py) | Hold out dates. In 117 complete cases the first half second of A raises Brier loss from 0.132316 to 0.134533. Earlier landmark and disjoint checks are explicit. Alternative optimization checks the 104 standard fits. |
| [sensors.py](sensors.py), [state.py](state.py) | Conditional depth and posture, check clock origins, descent at prediction and sensitivity including date removal. |
| [audio.py](audio.py), [march.py](march.py), [quality.py](quality.py), [checks/stereo.py](checks/stereo.py) | 65 unique within-pair audio links, same PCM in overlap. All seven pairs of the deep March run. Independent sample and mark checks including shared clicks and the 12 ms pair. |
| [chain.py](chain.py), [catalog.py](catalog.py), [may.py](may.py) | Six S07 components with at least eight crops in `groups.json`, no complete attribution from the older catalogue. No accepted new May run. |

The alternative studies use the same recordings. S01 is a second
annotation view. Neither the other April device nor a second channel of
the March device increases the sample. Code checks can reproduce the
calculations. They cannot recover missing geometry, unannotated sounds,
unrecorded gaps, authors' label provenance or a whale's intention.
