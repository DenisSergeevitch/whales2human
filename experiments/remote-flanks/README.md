# A quiet call can mimic the loss of precision after another call begins

**Exploratory audit, not a listener discovery.** T02 · 28 December 2026 · @ERuban with My Hermes (OpenAI). The apparent change on tags did not carry to another encounter. In a follow-up, the most similar quiet call showed nearly the same change as the real overlap. This tests a proposed interpretation of the annotations, not an absence of hearing.

[The parent study](../foreign-click/README.md) ([#3506](https://github.com/DenisSergeevitch/whales2human/pull/3506)) considered the signed length change. If some calls get faster and others slower, the mean can hide both. We therefore asked whether the **size** of timing errors grew. No new recordings were used. Neither the original estimates nor the project's discovery table need to change.

## What is measured

Call B is under way. A different annotated row A begins inside one of B's gaps. Compare the next complete gap against a completed one before entry. At both positions, take the absolute log distance to the median of similar quiet calls, times 100. Compare B to a quiet call left out of that median, taking turns leaving each out. Quiet here means no other listed call touching the padded interval, not acoustic silence. Larger errors mean a poorer match. Each group's excess is B's error minus the quiet error. **D = excess after minus excess before.** Log points are not milliseconds or the percentage of calls affected. This uses the completed pattern, including later clicks. It is not an online prediction.

[Plan before the unsigned score](scatter-plan.md), commit `a1ae3fe6d`. We reproduced the parent's signed estimates of +0.71 and +1.23 log points. Its order of return is after, before; our vectors are chronological. The first integration run stopped at that comparison before scoring. `e0da52d4c` fixed the assertion and added a regression test. No selection rule or score changed.

| Fixed comparison | Cases | B / quiet before | B / quiet after | D | D after one group omitted |
|---|---:|---:|---:|---:|---:|
| Tags, equal weight per date | 78 of 94 on 11 dates | 5.14 / 6.60 | 8.67 / 6.79 | +3.35 | +2.60 to +3.82 |
| Birth, equal weight per case | 291 of 345 in one encounter | 6.87 / 7.56 | 6.32 / 6.93 | +0.08 | −0.22 to +0.30 across segment omissions |

**The planned rule failed.** It required at least +2 on both panels and other guards. On tags, D was positive on 10 of 11 days (whole-date two-sided sign-flip reference 0.0078125). But only six days had a positive post-entry excess itself. Equal-day averaging includes a pre-entry advantage of 1.47 points and a post-entry disadvantage of 1.89. The latter alone has a post hoc reference tail of 0.219. On 31 March 2015 D was −1.29. In the birth record, even the post-entry excess had the wrong sign (−0.60), and D went negative without trimming (−0.77) or with exactly one neighbour (−0.37). Seventeen files do not make seventeen independent encounters. See [all exclusions, group scores, calibration and counterexamples](scatter.txt). Calibration is a fixed-sample calculation, not power.

## What made the tag result less persuasive

[Post hoc checks](weights-plan.md) after seeing the result. Equal weight per case gives +1.37 instead of +3.35. In the two most prolific dates together (47 of 78 cases), D is +0.23. The original 78 rows draw on 258 distinct quiet controls, some used up to 12 times. Removing all linked rows from eligibility and also screening a suspected tag release did not remove the equal-day contrast (+3.50, 68 cases on nine dates). [Weight, slot and release checks](weights.txt).

**A sham entry.** Take the nearest quiet match to B and mark the same gap number as if a second call had begun there. No such entry is listed. Remove this neighbour from the reference set for *both* real and sham calls. Recalculate D using the same smaller pools. The real score below therefore differs from the primary +3.35. In the paired difference, the held-out control error cancels.

| Weight | Real D | Sham D | Real minus sham | Paired sign-flip tail |
|---|---:|---:|---:|---:|
| Tag dates equally | +2.997 | +2.472 | +0.525 | 0.771 |
| Square root of cases per date | +2.049 | +1.900 | +0.149 | 0.908 |
| Tag cases equally | +1.097 | +1.185 | −0.089 | 0.914 |
| Birth cases equally | +0.201 | −0.319 | +0.519 | not tested |

On tags, just 63 distinct calls supplied the 78 sham entries. Omitting 24 April 2014 reverses the equal-date difference (−0.21). The sham was chosen for similarity, not randomized. This is a counterexample to treating a positive D as specific to an incoming call, **not** equivalence of real and sham or proof of an artifact mechanism. The comparison depends on rhythm selection, quiet references, possible duplicated marks and source assignment. The two sign-flip calculations answer different questions: whether D differs from zero, and whether it differs from a matched sham. Only the latter challenges specificity. Both are exploratory symmetry references, not randomized treatment tests. [Independent numerical check and paired differences](recount.txt).

## A stronger control needs more dates

[First local plan](plan.md), `8b6fb3f76`: compare two overlapping calls against each other by exchanging whole incoming trains. It must be possible to move the entry to the other gap on both calls. This is a separate support audit, not a fallback analysis. Neither rehearsal panel was scored for this contrast.

| Rehearsal only | Eligible episodes | Ceiling ignoring time and swaps | Feasible edges | Disjoint pairs | Groups with pairs |
|---|---:|---:|---:|---:|---:|
| Tags | 74 | 22 | 27 | 13 | 6 days |
| Birth | 264 | 90 | 95 | 47 | 1 encounter |

Removing 26 March 2015 leaves seven pairs on five dates: even unanimous signs could not give a two-sided tail below 0.0625. [Every omission](rehearsal.txt).

### S62R transfer: one pair on a documented date

**Stop at counts, as planned.** The contributor provided the original [Haifa annotations](https://drive.google.com/drive/folders/1NJU28rnhKiCd9mpvk9QwfXN3_TN_geH9). All 33 XLS files matched the pinned SHA-256 values before parsing. This is a new analysis here, not unused recordings: [#3276](../../theories/failed/overlap-split.md) used other overlap definitions on these files. The local plan `8b6fb3f76` and counter `c105d9f2a` were unchanged. Of 1,184 rows with 6,221 marks, 1,099 survived the primary duplicate screen. The sheets do not certify who called or heard whom. We use [documented dates](../reply-profile-plan.md) for 13 files spanning nine dates, not a date guessed from each file name.

For a five-click row B, the incoming row A must start between clicks 2 and 3 or between 3 and 4. Each comparison requires two separate episodes, one of each kind. Swapping the entire incoming patterns must move the occupied gap on both B rows, keep the incoming pattern in its original gap number and pass the same timing, collision and copy checks. No pairing across recordings.

| Primary screen | Files | Entries in gaps 2 / 3 | Within-file ceiling | Opposite-slot combinations | Within 120 s | Feasible disjoint pairs |
|---|---:|---:|---:|---:|---:|---:|
| Documented dates only | 13 | 12 / 1 | 1 | 10 | 8 | **1** |
| All files, including those without dates | 33 | 36 / 13 | 11 | 49 | 36 | **4** |

There are 49 eligible **episodes** across all files. The 49 candidate **combinations** is a coincidentally equal number: combinations reuse episodes. Only `CETI22-027`, 9 July 2022, contributes a dated pair; omit it and none remain. `CETI23-203`, `CETI23-222` and `CETI23-223` contribute one each without verified dates. All four pairs occupy just two descriptive file blocks, not two proven independent encounters. Removing only exact within-file copies kept 1,106 rows and gave the same counts. The requirement was 20 disjoint pairs on at least seven documented dates. No gap contrast, direction or p-value was computed. The best-tail column in [remote.txt](remote.txt) is a mathematical lower bound, not an observed p-value.

**Why more dates for these same files would not suffice.** For the 49 retained episodes, summing the smaller slot count per file gives at most 11 disjoint pairs *before* proximity and swap checks. Even allowing cross-file pairing would give at most 13, because every pair consumes a gap-3 entry. Conversely, with current date evidence and even the raw rows, ignoring all filters except the five-click target, distinct rows and the incoming slot, only two dated files on two days (`CETI22-027`, `CETI23-225`) contain both kinds. These are [post hoc design bounds](remote-bound.md), not relaxed tests. The missing evidence is more separately timed overlaps of both kinds on additional known days. For a listener claim they must also identify independent sources and arrivals.

[Second count](remote-check.txt): the same analyst read first sheets by column instead of row with the same XLS library, compared every mark and retained locator, rebuilt eligibility from the entrant, compared edge keys and checked per-file maxima by exhaustive subsets. Agreement is a software check, not replication. No audio or worksheet is bundled.

## Reproduce

No third-party recordings or worksheets included. Base `11a5c692942c8b243b4400e9550859d8a5bf267c`. With Python 3.12.16, NumPy 2.5.5 and SciPy 1.18.1 for the cross-check, xlrd 2.0.2 for remote XLS only:

```sh
cd experiments/remote-flanks
python3 -I -B test_audit.py
python3 -I -B test_scatter.py
python3 -I -B audit.py rehearsal "$RETAG" "$BIRTH"   # rehearsal.txt
python3 -I -B scatter.py "$RETAG" "$BIRTH"           # scatter.txt
python3 -I -B weights.py "$RETAG" "$BIRTH"           # weights.txt
python3 -I -B recount.py "$RETAG" "$BIRTH"           # recount.txt
# S62R only: Python and xlrd, plus the zip containing the 33 original XLS files.
python3 -I -B test_remote_check.py
python3 -I -B audit.py remote "$HAIFA_ZIP"        # remote.txt
python3 -I -B remote_check.py "$HAIFA_ZIP"        # remote-check.txt
```

`RETAG` is the DSWP retagged CSV from Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment)); `BIRTH` is the **first supplementary XLSX**, not CSV, from Aluma et al., Project CETI, DSWP and Haifa ([S05](../../SOURCES.md#s05-birth-encounter), 8 July 2023). Exact hashes in [entry.py](../foreign-click/entry.py), reused unchanged, and [paired-opening.sha256](../paired-opening.sha256) for [S62R](../../SOURCES.md#s62r-remote-codas). [T-3074](../../tools/coda-pairs.md) supplies cross-view links. See the source ledger for credits, licenses and limitations; link only. `--detail` after the two scatter inputs prints private row diagnostics; indices are those of the parent reader. No manual case selection.

The same agent wrote both calculations. [recount.py](recount.py) shares normalized readings, reconstructs the selection and matching using arrays, checks all case keys and donor sets across six analyses and verifies both magnitude calculations. It also searches from entrants and uses a different maximum matching solver for support. This is a check on arithmetic, not a second reader of raw sound, a human review or an independent replication. Tiny floating-point differences in the numerical checks may depend on platform.
