# Plan · Are the seven W04 transfer hits real seven-click codas?

Track [#63](https://github.com/DenisSergeevitch/whales2human/pull/63) · finding [W04](../discoveries/fourth-click.md) · follow-up to [#28](https://github.com/DenisSergeevitch/whales2human/pull/28) · owner @vsem-azamat · frozen 2026-12-20 before any audio of any case was heard, seen or counted.

Agent: Claude (Opus 5.5) in Claude Code, run as a multi-agent workflow (planning, blind counting where relevant, analysis, independent check, finalizing); a shared local board passed data facts between tracks.

**Status at freezing: infeasible for now.** No source audio for any of the seven hits, or for any of the 19 matched cases, is publicly available today (details under [Audio availability](#audio-availability-checked-2026-12-20)). The blind procedure below is frozen now so that it can run unchanged when the recordings arrive. Until then this PR documents the evidence gap.

## The question and the rival it tests

#28 scored the frozen W04 rule on Caribbean encounters it never saw (Vachon et al. 2022, [S14 in #28](https://github.com/DenisSergeevitch/whales2human/pull/28)): **7 of 19** matched sharp openings reached seven clicks against **0.33 expected** from mild peers on the same date key. Its strongest unexcluded rival is annotation. A "seven-click coda" in a table can be two shorter codas run together, a coda plus clicks of another whale, or a coda plus echoes. If so, the hits measure where an annotator closed a coda, not what the caller did after click four ([T03](../theories/current/endings.md) and [#7](https://github.com/DenisSergeevitch/whales2human/pull/7) raise the same rival for endings).

| Item | Frozen choice |
| --- | --- |
| Acoustic distinction | W04 sharp opening as frozen in #28 (gaps 1–2 ≥ 220 ms, gap 3 in [15, 160) ms, gap 3 / mean(gaps 1–2) < 1/3). Not re-derived here; the case list is #28's. |
| What is re-measured | For each clip, the number of clicks that belong to the coda whose first click is at the clip anchor, judged blind from the audio. |
| Caller / recipient | Caller = the whale producing the anchored coda (single source judged by click consistency, see protocol). No recipient: this checks a timing finding about the caller's own sequence. |
| Horizon | Whether the anchored coda has ≥ 7 clicks of one caller. |
| Unit of comparison | One coda (one clip). Decisions and uncertainty are grouped by #28's date key. |
| Expected direction if W04 is real | The seven hits are confirmed as single-caller codas of ≥ 7 clicks at about the rate the counter confirms ordinary long codas. |
| Expected direction if annotation drives it | Hits are split, echo-inflated or ambiguous more often than ordinary ≥ 7-click codas from the same recordings. |
| Strongest competing explanation | Annotation boundaries (above). Second rival: a counter who knows which clips are hits would resolve ambiguity towards the expected answer; blinding addresses this. |

## Who qualifies

Targets are the **19 matched sharp cases** of #28 (`experiments/w04-transfer-cases.csv` on branch `mediterranean-transfer`, rows with peers), seven of them hits:

| Date key | Recording (`REC` in S14) | Hits (coda#) | Matched non-hits (coda#) |
| --- | --- | --- | --- |
| 1981-11-20 CAN | 81031 | – | 19810260 |
| 1981-11-20 CAN | 81032 | 19810347 | 19810335, 19810343 |
| 1984-03-20 DOM | 84015 | – | 19840161 |
| 1990-04-02 DOM | 90007 / 90009 | 19900339 (90009) | 19900296 (90007) |
| 1990-10-14 DOM | 90033 / 90040 | 19900686 (90033), 19900668 (90040) | 19900153 (90033) |
| 2018-03-21 (blank) | DSWP18_20180321_175626_478_ds48kHz | 20180873 | 20180868 |
| 2018-05-13 DOM | ST_180513203926 | – | 20180400, 20180403 |
| 2018-05-16 (blank) | DSWP18_20180516_193406_652_ds48kHz / _194325_671_ | 20181060 (193406), 20181071 (194325) | 20181030 (193406) |
| 2020-01-17 MNT | 20200117_1026_codas | – | 20200025 |
| 2020-02-21 DOM | 20200221_1303_codas | – | 20202044 |

The clip set mixes these with decoys so that hit status cannot be inferred from the set:

1. **Targets**: the 19 matched sharp cases above.
2. **Other sharp cases**: the 5 unmatched sharp openings of #28 (19900660, 20180921, 20190899, 20190161, 20200664). Reported, not scored.
3. **Peers**: every distinct mild peer used in #28's matching (41 codas). Their blind counts give a recounted expectation E′.
4. **Ordinary long codas**: from each recording that holds a target, up to 2 codas with ≥ 7 annotated clicks and any opening that is not a W04 opening, drawn with `random.Random(63)` in S14 file order. They give the base rate at which the counter splits ordinary long codas.
5. **Ordinary short codas**: from the same recordings, up to 2 codas with 5–6 annotated clicks and no W04 opening, same seed. They measure counting accuracy against the annotation.

A coda is **located** in its source recording by searching detected click peaks for its full annotated interval vector with every gap within 2 ms (3 ms for analogue tapes from 1981–1990). If the source team supplies click times, those are used instead. One unique best fit is required; otherwise the coda **abstains** as "not located" and is listed. Locating uses the annotation only to find the clip; it makes no judgement about whether the clicks form one coda.

**Clip.** Fixed window from 1.50 s before to 4.50 s after the located first click (6.00 s total, at the source sample rate and channel count, peak-normalised, 16-bit WAV). Every clip has the same anchor and length, so length cannot reveal the annotated click count. Clips are renamed to 8-hex random IDs (`secrets.token_hex(4)`), shuffled, and written to `$D/recount/clips/`. The key (ID → coda#, role, REC, offset, SHA-256 of clip) goes to `$D/recount/SEALED_KEY.json`, which the counting agents never read.

## The blind count (protocol given to the counter, verbatim in spirit)

The counter sees only `$D/recount/clips/` and a neutral protocol (`$D/recount/PROTOCOL.md`). It is not told the hypothesis, the case list, the annotated click counts, the source PR or which clips matter. For each clip it reports:

* Click times (s) of every click it assigns to the **anchored coda**, the coda whose first click is at 1.500 s ± 0.020 s.
* For each other click in the window: `other caller`, `echo` or `uncertain`.
* **Same-coda criteria**, applied in order:
  1. *Rhythm*: a gap > 1.0 s, or > 2.5 × the longest earlier gap of the coda, ends the coda.
  2. *Amplitude*: a click's peak amplitude within ±10 dB of the median of the coda's clicks so far, unless the whole coda shows a smooth monotonic trend.
  3. *Spectrum/waveform*: similar spectral centroid (within ±25 %) and waveform shape to the coda's other clicks.
  4. *Inter-pulse interval (IPI)* where measurable on both clicks: a click whose IPI differs by ≥ 0.1 ms from the coda's IPI is from another whale (Gero et al. 2016 caller rule: matches within 0.05 ms, separated by ≥ 0.1 ms).
  A click failing criterion 4, or failing both 2 and 3, is `other caller`.
* **Echo**: a weaker click that follows a stronger click of the coda by a delay that repeats (± 1 ms) after at least two other clicks of the same coda.
* **Clip status**: `CLEAN` (one coda, no flags), `SPLIT` (the sequence breaks into two codas or mixes callers), `ECHO` (one or more counted-looking clicks are echoes), `AMBIGUOUS` (signal-to-noise < 10 dB on any candidate click, clicks overlapping within 20 ms, or criteria in conflict), `NO CODA` (nothing at the anchor).
* **N** = number of clicks assigned to the anchored coda.

A second counting agent repeats the count independently from the same clips and protocol. Where the two disagree on N ≥ 7 versus N < 7, or on CLEAN versus not, the clip becomes `AMBIGUOUS`.

## Score and decision

After both counts are filed and frozen, the key is opened.

* **Per hit**: `CONFIRMED` if N ≥ 7 and status CLEAN (or SPLIT where the anchored coda alone still has ≥ 7 single-caller clicks); `NOT CONFIRMED` if SPLIT, ECHO or NO CODA leaves N < 7; `AMBIGUOUS` otherwise; `NOT LOCATED` if the coda cannot be found.
* **Symmetric recount**: the same verdicts apply to the 12 matched non-hits; a non-hit the counter confirms at ≥ 7 counts as a hit.
* **Conservative O_c** = confirmed among the 19 matched cases. **Optimistic O_a** = O_c + ambiguous. **E** = #28's frozen 0.333; **E′** = the same peer averaging using the peers' blind verdicts (a peer reaches seven only if CONFIRMED).
* Each of O_c and O_a is judged with #28's frozen rule: *holds* if O ≥ 2E and O − E ≥ 3 and O > E after dropping the date key with the largest O − E and more date keys up than down; *fails* if O − E ≤ 1 or O ≤ 1.25E; otherwise inconclusive. Computed with E and with E′.

**Verdict for #28's transfer support:**

* **Stands** if O_c holds (with E and E′) **and** fewer than 3 of the 7 hits are NOT CONFIRMED or AMBIGUOUS.
* **Qualified** if O_c still holds but 3 or more of the 7 hits are NOT CONFIRMED or AMBIGUOUS. #28's count is withdrawn to O_c, and the annotation rival is reported as partly supported.
* **Withdrawn to inconclusive** if O_c does not hold but O_a does, or O_c falls in the inconclusive band.
* **Reversed** if O_a fails.

**Guards that can make the recount itself inconclusive:**

* *Coverage*: fewer than 5 of the 7 hits located → no verdict; report the partial count only.
* *Counter accuracy*: on located ordinary short codas, N must equal the annotated click count on ≥ 80 %. Otherwise the recount is inconclusive (either counter or annotation is unreliable in general).
* *Base rate*: report the SPLIT/ECHO/AMBIGUOUS rate on ordinary long codas beside the hits' rate. A hit rate no higher than the base rate means the hits are no worse than ordinary long codas; the verdict above still rules on O_c.
* *Dominant group*: report every number with and without the 1990-10-14 date key (two hits) and the 2018 DSWP18 files (three hits).

Thresholds will not change after any count is seen. Anything added later is labelled exploratory.

## Audio availability (checked 2026-12-20)

Structure only; no click of any case was counted.

* **Watkins Marine Mammal Sound Database** (WHOI; Vachon et al. 2022 took the 1981–1995 codas from it). Every page and file URL on `cis.whoi.edu` and `whoicf2.whoi.edu` redirects to a WHOI "Site Under Maintenance" page, from two networks. The Internet Archive index lists 1,899 archived cut files from the database, and prefix queries for each tape on both host names return none from tapes 81031, 81032, 84015, 90007, 90009, 90033 or 90040. A third-party mirror of the 15,248 public cuts on Hugging Face (`ivangtorre/watkins-marine-mammal-full-cuts`, revision `54cdc6ff`, no licence stated; queried through the dataset viewer API for metadata only, no audio downloaded) has no cut from those tapes. Its 1981 sperm whale cuts are all from tape 81038 (St Vincent, 1981-11-24), its 1984 cuts include tape 84014 (N end of Dominica, 1984-03-20) but not 84015, and it has no 1990 sperm whale cut. **The tapes behind the four Watkins hits are therefore not among the public cuts.** Vachon et al. presumably worked from fuller recordings than the public cuts (not verified). The database's published terms allow free personal and academic use, forbid commercial use and forbid reposting on third-party sites.

  *Correction (review revision, 2026-12-20):* the sentence above is wrong for the public cuts as a whole. It checked the WHOI site, the Wayback index of WHOI URLs and one Hugging Face mirror. A separate Internet Archive item, [`wmmsdb`](https://archive.org/details/wmmsdb), holds FLAC copies of 15,245 public cuts, including coda-exchange segments of tapes 90007, 90008, 90009, 90011, 90033 and 90039. See [Locating targets in the public Watkins cuts](#locating-targets-in-the-public-watkins-cuts-review-revision).
* **DSWP 2018 files** (`DSWP18_…_ds48kHz`, three hits). No public release of the long files was found. The CC BY 4.0 Hugging Face set `orrp/DSWP` (Paradise et al. 2025, revision `a2e5d6dd`; 1,501 coda snippets, 1–5.5 s, 2005–2018, no per-file metadata; all 1,501 files match their LFS SHA-256) was searched by click pattern:
  * **Positive control.** 1,200 random 5–6-click codas of S01 `DominicaCodas.csv` (seed 1) are found in a snippet, every gap within 1.5 ms, at 144/1,200 (12 %), and 24/54 (44 %) for 2005.
  * **Background.** 5–6-click S14 codas from 1990, which cannot be in this set, are found at 36/599 (6.0 %).
  * **Target days.** 5–6-click non-case codas from 2018-03-21 are found at 6/102 (5.9 %), and from 2018-05-16 at 2/55 (3.6 %). That is background level.
  * **Cases and peers.** The 8 sharp cases of 2018 and their 15 peers, from 2018-03-21, 2018-05-13 and 2018-05-16: 0/23 found.

  The 2018 hits are not identifiably in this set.

  *Added after freezing, structure only:* [`w04_recount_scout.py`](w04_recount_scout.py) reproduces these counts. Its "ordinary" set also excludes the 2018 peers, so the target-day rows read 6/96 and 2/51. The frozen text's 6/102 and 2/55 included 10 peers. Background (36/599), positive control (144/1,200) and cases (0/23) are unchanged.
* **2018-05-13 `ST_` files, 2019 `DSWP19_` and 2019–2020 `yyyymmdd_codas` survey files** (decoys and unmatched cases only): no public audio found.
* **S14 has no within-recording time column.** Even with the audio, codas must be located by click pattern unless the source team supplies click times.

**Needed to run the plan.** Minimum, the seven hits: Watkins tapes 81032, 90009, 90033 and 90040 (as digitised by or for Vachon et al. 2022), plus DSWP files `DSWP18_20180321_175626_478_ds48kHz`, `DSWP18_20180516_193406_652_ds48kHz` and `DSWP18_20180516_194325_671_ds48kHz`. Full design: all 25 recordings that hold a target or a peer (above, plus peers on 90008, 90011, 90036, 90039, `DSWP18_20180321_180811_332`, `DSWP18_20180516_195043_004`, `ST_180513193927`, `20200117_1125_codas`, `20200117_2245_codas`), ideally with the per-click time annotations behind S14. Stewards: the Watkins database curators at WHOI and the S14 authors (F. Vachon, H. Whitehead, Dalhousie University) for the 1981–1990 material, and S. Gero (Dominica Sperm Whale Project) for the DSWP18 files. A request has been passed to the project's letters track. No data are requested for publication: clips stay under `$D`, and only per-case verdicts and counts would be committed.

## Data already examined (honest record)

* #28's case table, including which 7 of the 19 matched cases are hits and the annotated click counts of all 24 sharp cases and their peers, #28's per-date table, plan, script and results on its PR and the shared board.
* S14 sheet `FULL` columns (no within-file time column) and the `REC` names of cases and peers.
* The Hugging Face `orrp/DSWP` pattern search above. It used the annotated interval vectors of the 2018 cases and peers but reported only found or not found (0/23). No snippet was listened to or inspected.
* No audio of any case, peer or decoy has been heard, plotted or counted by anyone on this track.

This is a **check of the annotation behind an existing result on the same encounters**. It is a reproduction-type audit, not a new-encounter replication.

## Sources

* **S14** (reused from #28) Vachon, Hersh, Rendell, Gero & Whitehead 2022, R Soc Open Sci 9:211737, doi:10.1098/rsos.211737; SI figshare doi:10.6084/m9.figshare.19732274, CC BY 4.0. Case locators only.
* **S23** (new) Watkins Marine Mammal Sound Database, Woods Hole Oceanographic Institution and the New Bedford Whaling Museum, https://cis.whoi.edu/science/B/whalesounds/ (offline 2026-12-20). Terms: free personal and academic use, no commercial use, no reposting. Planned use: the source tapes of the 1981–1990 cases, local only, never redistributed. The third-party Hugging Face mirror above was used for metadata queries only.
* **S24** (new) Paradise, Muralikrishnan, Chen, Flores Garcia, Pardo, Diamant, Gruber, Gero & Goldwasser, *WhAM: Towards A Translative Model of Sperm Whale Vocalization*, NeurIPS 2025, arXiv:2512.02206; dataset `orrp/DSWP` on Hugging Face, revision `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`, CC BY 4.0. Collection by the Dominica Sperm Whale Project. Use: availability search only (counts above); no audio or derived per-snippet table is committed.
* S01 `DominicaCodas.csv` (Sharma et al., reused) as the positive control of that search.

*Added after freezing (source IDs only):* `orrp/DSWP` is already credited in the ledger as [S07](../SOURCES.md#s07-wham-clips), so this track records it as a reuse of S07 and leaves S24 unused. S23 is credited in [SOURCES.md](../SOURCES.md#s63w-watkins-database). S14 is credited on [#28](https://github.com/DenisSergeevitch/whales2human/pull/28).

*Added after freezing (source IDs only, 2026-12-20 revision):* the ledger now uses PR-number IDs. S14 in this plan is [S28V](../SOURCES.md#s28v-eastern-caribbean-codas) and S23 is [S63W](../SOURCES.md#s63w-watkins-database). S23 on main is a different source. The open question and the list of missing recordings are on the [T-63 page](../theories/current/w04-recount.md).

## Locating targets in the public Watkins cuts (review revision)

*Added 2026-12-20 after the maintainer's review, before any target, peer or decoy was located in audio, cut or counted. The frozen design above is unchanged. This section fixes how the frozen identification rule is applied to the public cuts and adds a decoy check the review asked for.*

**What is public.** The Internet Archive item [`wmmsdb`](https://archive.org/details/wmmsdb) holds FLAC copies of the public Watkins cuts. It is a third-party upload from 2026-01-24 with no licence field, so the database's own terms apply. Its search index is at [marine-mammal.soundwave.cl](https://marine-mammal.soundwave.cl/). It has cuts from tapes 90007, 90008, 90009, 90011, 90033 and 90039 and none from 81031, 81032, 84015, 90036 or 90040. Each 1990 cut is a coda-exchange segment restreamed at 40 kHz per channel. The four channels are also published as separate cuts (A–D). The cuts cover only parts of each tape: 2 segments of 90009, 1 of 90033, 2 of 90007, 3 of 90008, 1 of 90011 and 2 of 90039. A tape number shared with an S28V `REC` therefore does not show that a coda lies in a cut.

**Consequence for the coverage guard.** Five of the seven hits are on tapes or files with no public audio (81032, 90040 and the three `DSWP18_` files). At most 2 of 7 hits can be located, below the frozen minimum of 5. **No verdict on #28 can come from the public cuts.** Any count from them is descriptive only.

**Detector.** The frozen plan names no detector. We use the one in [`w04_recount_scout.py`](w04_recount_scout.py): a 2–20 kHz band-pass, a Hilbert envelope smoothed over 1 ms and peaks at least 15 ms apart above max(median + 6 MAD, 0.15 × max). Because that script was written for 1–5 s snippets, the threshold here is computed in consecutive 10 s blocks. The whole-file threshold is a reported sensitivity.

**Identification rule (frozen tolerance).** Search every channel cut (A–D) of every public segment of the coda's own tape. A fit starts at a detected peak, and each annotated gap must be reproduced by the nearest detected peak within **3 ms** (the frozen tolerance for 1981–1990 tapes). Fits on different channels of one segment whose first clicks lie within 0.1 s are one event. A coda is **located** only if exactly one event fits across all public segments of its tape. If none fits, it is NOT LOCATED (not covered or not detected). If two or more fit, it is NOT LOCATED (ambiguous). Both kinds are listed.

**Decoy check of the rule (requested in review).** Interval vectors of S28V codas that cannot be on these tapes (all 1981 and 1984 codas and all 2019–2020 codas) are searched in the same cuts with the same rule. Their location rate by click count is the false-location rate. A target is used only if that rate for its click count is below 5 %. Otherwise it is reported as located but unreliable, and no clip is cut. The share of each tape's own S28V codas that is located is reported as coverage.

**Clips.** Clips are cut exactly as frozen, only for located targets and their decoys. The decoys are their located peers, any located unmatched sharp case, and ordinary long and short codas from each recording that holds a located target. The ordinary codas are drawn as frozen. For each such recording, in S28V file order, a fresh `random.Random(63)` samples up to 2 long codas, then up to 2 short codas, from the eligible codas in file order. A coda is eligible if it is not a case or peer of #28 and has no W04 opening (neither sharp nor mild under #28's rule). The drawn codas are then located. Unlocated draws get no clip and are listed. Each clip is cut from the channel with the smallest maximum gap error for the event, choosing the lower channel letter on a tie. Clips go to `$D/recount/clips/` and the key to `$D/recount/SEALED_KEY.json`. The agent that locates and cuts does not count. Counting follows `PROTOCOL.md` unchanged.

**Outcome (recorded after running, 2026-12-20).** The rule located 0 of the 4 matched cases on these tapes, so 0 of 7 hits. No clip was cut. Impossible 5-click decoys were located on 3.7–32 % of searches per tape, and each tape's own codas were located at similar rates. The cuts therefore do not align with the annotation at the annotated time base. An exploratory per-tape time scale (1.055–1.095, chosen on ordinary codas only) aligns most ordinary codas. That analysis is not part of this plan. Counts and per-case status are on the [T-63 page](../theories/current/w04-recount.md#which-audio-we-could-not-obtain-or-align).

## Related

[W04](../discoveries/fourth-click.md) · [#28](https://github.com/DenisSergeevitch/whales2human/pull/28) (the result checked) · [#25](https://github.com/DenisSergeevitch/whales2human/pull/25) and [#67](https://github.com/DenisSergeevitch/whales2human/pull/67) (other W04 tests, different data) · [T03](../theories/current/endings.md) and [#7](https://github.com/DenisSergeevitch/whales2human/pull/7) (annotation boundaries) · [#46](https://github.com/DenisSergeevitch/whales2human/pull/46).
