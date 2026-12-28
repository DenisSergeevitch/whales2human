# Were the test recordings kept out of the click detector?

26 December 2026 · @Waland2 with OpenAI Codex · Before counting overlaps

[Garrobé Fonollosa et al., §II.D](https://doi.org/10.1121/10.0044583)
describe a random file split of the six collections in
[Zenodo 22879232](https://doi.org/10.5281/zenodo.22879232), potentially
sharing the 2019–20 survey with [T-28](../../discoveries/fourth-click-new-encounters.md)
and California 2009–13 with [T-1425](../../theories/current/dclde15-pace-coupling.md),
and **a short training clip from the exact test filename**, as opposed
to a different file on the same day, would distinguish direct reuse of
the recording from a shared acoustic setting.

This audit can test what the released split code and tables imply, and
how to keep files apart. It cannot determine the original runs behind a
paper from an example configuration, measure accuracy inflation, or
credit a listener. A future test could ask if A's change in click pace
forecasts B's next 10 s beyond B's preceding pace as in T-1425. Here a
label covers an entire 240 s or 30 s recording, available only after it
ends. No marks at issue, direct arrivals, echo check, separate callers,
prior movement, or continuous coverage of B. Abstain on every behavioral
prediction, including absence, order and hearing. No audio, networks,
checkpoints or reserved tests. No progress check or power claim.

## What was visible

[The data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7952089093)
suggested a Caribbean overlap. [S2072Z](../paired-bank-archive.md) inventories
the deposit. [A later comment](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8038166567)
noted about half positive. We read the README, methods, metadata, headers
and initial AS examples. The same first AS row shows test and validation
in the two example runs, so cross-run agreement is exploratory. The
[WeakDetector snapshot](https://github.com/laiagf/WeakDetector/tree/63e11b491d613bc3564c77f24f67f218d8e0288e)
has run manifests, which make a direct audit stronger than the originally
considered hypothetical file split. Inspected the configuration and
source as text. No score or aggregate from those files yet.

The JASA paper reports 7,668 four-minute files, 9,912 thirty-second files
and 101,210 much shorter training clips. Check the binary counts against
Table VI's first two versus last two columns per source. The
[transfer paper, §2.2](https://doi.org/10.1111/mms.70265) reports 7,824
four-minute files. Do not assume equal versions, annotation categories
or membership. [T-28's 24 cases](../w04-transfer-cases.csv) are public.
The four matched hits in 1981–90 and three in 2018 are outside CS's stated
years. All 24 [T-1425 dates](../dclde15-pace-coupling-files.tsv) are
screened or spent. No new encounter is claimed.

## Primary audit

1. Pin the two Zenodo CSVs and README, both released classifier
   `dataset.csv` tables (handcrafted RMS and spectrogram VAE) and
   `files/short_clips.csv`. Verify that WeakDetector's two duration
   tables are byte-identical to Zenodo. Count rows, exact filename
   repeats, source, label and split conflicts and uncovered names.
   Require unique four-minute filenames and an exact name, Dataset and
   binary Label match in each manifest. Use FileName as written,
   case-sensitive, and the original row order. Check unique Tensor_name,
   matching ParentFile and Dataset and whether each tensor name starts
   with its stated parent stem plus an underscore. Keep every short
   input row for permutation. Credit a child to a parent only on exact
   filename and source. Flag failures. No match by row number or date.
2. Read [split_sw_dataset and split_click_dataset](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/weakDetector/utils/dm.py#L47-L129).
   Reconstruct CPU PyTorch 2.9.1 random_split of row indices with a new
   generator each time, seeds 0 for RMS and 1 for VAE according to the
   saved configs. Training is the first floor(0.70 N) permuted indices,
   validation the next floor(0.15 N) and test the rest. **Require every
   classifier assignment by filename to match** both saved manifests
   before interpreting any derived assignment as the intended rule.
   Count the cross-run split matrix. No effort to guess a missing seed.
3. Apply the same configured seed 1 afresh to the short rows as the
   [encoder](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/experiments/experiment_VAE/train_vae/train_vae.py#L46-L53)
   does under `random`, all sources, minimum SNR zero. Separately
   examine the first floor(0.85 N) of this same permutation per
   [standardisation](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/weakDetector/utils/mm.py#L79-L92).
   Primary numerator is the number of **distinct VAE test parents**
   with at least one child in encoder training. Denominator is *every*
   VAE test file, including those with no linked child. Report counts by
   source, date and label, missing parents, child counts, standardisation
   separately and validation as a diagnostic. No classifier test label
   is needed by the encoder. No proof of which tensors ran historically.
4. Zero is strict parent separation. One exact example refutes it for
   this reconstruction. Predict **more than half** of test parents
   exposed, also after omitting each source and the busiest test date
   (by number of VAE test files, earliest tie, fixed assignments).
   A miss retires the majority claim. Failed calibration makes actual
   exposure unresolved. For order sensitivity reverse short-row order
   before assigning the same split. Also compute the expected count
   under every uniform permutation via probability of missing all c
   children of a parent, choose(N−c,m) / choose(N,m), m training rows.
   For a deterministic lower bound even with adversarial order, fill
   training first with everything outside test parents then use the
   largest remaining test families first. These are finite inventory
   checks, not independent-whale error bars.
5. Reroute each short row by the split of its parent, holding the VAE
   test list fixed, discarding unmatched parents. Count training rows,
   exact parent collisions and exposure to a *different* training parent
   in the same source and day. Then hold the same test list fixed but
   quarantine every training or validation file and its children on a
   test date across sources. Also quarantine training files sharing a
   validation date still in use. Report retained sizes and zero checks.
   These are candidate data partitions. Existing model weights cannot
   be treated as refitted.

## Is the day informative without the recording?

Check both saved runs separately. For each test file estimate its label
from **training** files of the same Dataset and date using (positives+1)
divided by (files+2). Missing donors give 1/2. Evaluate squared probability
error averaged over all test files. Compare on identical targets against
1/2, the same rule on the entire training source, and all training files
on the nearest different date of the same source (pool ties). Also
replace the same-day donors by an equally large uniform sample without
replacement from that training source. Average this control exactly
using the hypergeometric mean and variance. No use of validation,
outputs, PMR or the order within a day. Only a descriptive shortcut if
the date rule beats each rival in both runs. Give per-source scores,
loss without the largest test day of each run, and no-donor misses.
Other same-day clips may come later. This is a split diagnostic.

## Calendar and controls

Use valid YYYYMMDD in the penultimate underscore field of FileName and
Dataset as supplied. Check the prefix, label and missing dates, stopping
for a dated clarification before scoring if the schema fails. Treat the
three BAL codes separately if distinguished. Make a row per duration,
source and date. Count AS and MED dates and files shared across lengths.
Provide an alternative label-blind grouping across both lengths and all
children. Keep the same day together across sources and join consecutive
days when one study spans both (combine BAL here), taking transitive
links. Key blocks by earliest date. Missing clocks, different crops,
other instruments or repeated animals can link still more days. Mark all
groups as audited.

For CS compare all [S28V](../../SOURCES.md#s28v-caribbean-repertoires)
FULL rows from 2019–20 by Year, Month and Day. Count distinct REC names
and those starting with that day's YYYYMMDD. Mark all T-28 sharp cases,
matched if peer_codas nonempty, hit if seven is 1. For CAL use date_utc
and file from T-1425 ([SDCLDE15](../../SOURCES.md#sdclde15-dclde-2015-california-harps)),
including both skipped dates and separately dates with at least ten
A-to-B rows. Check full stems against CS or CAL ignoring case and .wav
or .x.flac. Count days and clips of both classes on reference dates
and after moving the dates by −7, −1, +1 and +7 days. Week shifts probe
crowded calendars, one-day shifts date conventions. Include unmatched
days. Even an equal name needs a clock or waveform to establish a call.
Never publish positions, raw inputs or third-party model files.

## Verification

SHA-256 in order for 4minDataset.csv, 30secDataset.csv, README.md,
hc-dataset.csv, vae-dataset.csv, short_clips.csv, S28V workbook v1,
T-28 cases and T-1425 file table (LF for the last two).

```
94be0a69d52e191f5843bb81cb7ffab691134a95c8ba9d4ebcc7460b38dfd454
9ceaa34d4dbb0673dea5617136e540ae3b681985ce35a25e0844428c809f4cfc
8cd226e958e004ec98fafa15cfa5ea42fdf5a4a178331e863b3ca048c370e696
9e3beaedac851ca4de1be5876671f75fd6eec20bddacac01ae2ee1171a8b5ca7
983daae5448ff08d617eb7e650494313f88cf9ea01bdb5c947b90ef580b1e9b8
674cbc9700d8bf2d3658cef5061a079e1092850f904e1f72332ae4f5c6b33599
0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8
71aa89c761d3f69995dafb7bbffcacdb37212b0186289ee23790bb9ee556ac60
65946908c78c1aae477fb12bb9d0dbe0917499bcda0f65ec0a785d0e97fb889d
```

Use Python 3.12 and external directories. Independently reconstruct
and recount the decisive joins from the original tables.

```sh
python3 -I experiments/pam-days/audit.py "$PAM" "$RUNS" "$XLSX" "$OUT"
python3 -I experiments/pam-days/check.py "$PAM" "$RUNS" "$XLSX" "$OUT"
```

## 26 December · Source revision and implementation notes

After the plan and schema check, **before the primary author ran the
overlap score**, we saw 105,952 short rows and a BAL_4 prefix outside
the eight current sources. An independent check had already reproduced
the classifier splits, found 1,990 unlinked rows and reported 156 extra
BAL_4 parents in an earlier 7,824-file release. Treat that explanation
as retrospective. Check it directly. Compare both sides of the 30 April
edit by exact filename, Dataset, Label and numeric SNR_999 versus PMR.
Track the parent membership of every short clip through this edit. Both
snapshots have the *same* short-clip Git blob as today's release.

| Additional file in RUNS | Commit for files/4minDataset.csv | SHA-256 |
| --- | --- | --- |
| 4min-6f3a1e2f.csv | `6f3a1e2f5285f8593802790a1022f02a709879ef` | `1762a79091af15b583c868595b20923a9737e4a28a9c297ca06e19a1207c4ca7` |
| 4min-8ef6e919.csv | `8ef6e919f982f28742274f3789afdd4495062685` | `4e74cef36467979470efc8668cac435945e021b370673fd45dfae70395bd909e` |

Retain every short input before permutation. For scaling only, after
taking the 85% prefix, use the [configured source list](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/weakDetector/config.py)
as in mm.py. It omits BAL_4. As a separate stress test first remove
all unlinked short rows, then permute the remaining list with seed 1.
Report exact-parent training exposure again. Preserve the primary
denominator. For the alternative regrouping, give unlinked rows no
partition, count different-file exposure both with and without requiring
the other training parent to have a linked child, and include dates from
unlinked children when building the conservative adjacent-day blocks.

26 December, before primary scoring. The first input check stopped on
the T-1425 table. Its pinned hash matches the Git blob, which has CRLF
line endings. Restore those for its digest and LF for the T-28 CSV.
The quoted hashes stand.

## 26 December · Follow-up after the primary count

All 1,151 VAE test files had a training child in the reconstruction.
All 348 CAL filenames (174 positive) carried the single date 2012-04-13.
This overlaps T-1425's screened CINMS-C file by calendar, while that
one file is only 1,312.5 s. The names do not establish a UTC clock. We
also saw 2007 in MED despite the stated 2004–05. Keep both readings
visible. The independent check identified the last five unmatched
children with the one parent deleted in [June 2025](https://github.com/laiagf/WeakDetector/commit/ce4b74d3bcc22b310a5973c1f698411572169d23).
Recount its before/after releases by exact name as for April. No change
to the primary calculation.

**New conditional check before reading the CAL day intervals.** Can
the 174 positives fit if the stamp means UTC start day, every positive
touches a recorded Pm interval and four-minute clips do not overlap
at a recorder? Take all 13 high-frequency detection CSVs in NOAA's
DCLDE 2015 directory. Their names, hashes and first rows are visible.
For every row with third field Pm parse the fourth and fifth as ISO
times. Pool development and evaluation by site in the first two fields.
On each site allow any start between the earlier endpoint minus 240 s
and the later endpoint, *including* mere touches, intersected with
the stamped day from midnight through the next midnight inclusive.
Place a start at the earliest allowed time, then the earliest at
least 240 s later, and continue. This gives a generous upper bound
regardless of alignment. Sum over sites. Repeat dropping reversed
or longer-than-24-hour rows given the T-1425 date warnings. Also
try the union of the day and its two neighbors, then all stamped-day
sites allowing starts 120 s or 60 s apart. Report each ceiling against
174. A shortfall contradicts the joint assumptions only. A sufficient
ceiling provides no evidence for the dates, crops or identities.

The additional SHA-256 pins are in [inputs.sha256](inputs.sha256).
No hunt pace or listener outcomes will be scored.

## 26 December · Replacement partitions after seeing overlap

Keeping all 1,151 VAE test files fixed and isolating their days left
624 training parents. Both classifier examples allowed a day-only
shortcut. After these results, try a different use of the 234 adjacent
date blocks. Every row has now been inspected or counted. These are
candidate partitions for a future **refit**, never a new blind batch.

Assign each block with current labels to one of seven folds. This gives
five training folds, one validation fold and one test fold, close to
the original fractions. Balance file counts within each of the ten
source and duration combinations. Do not consult Label, amplitude, any
archived split or output. For each cell j let N_j be total files and
x_j the number in the block. Visit blocks by decreasing sum of
(x_j/N_j)², earlier anchor date first on ties. Assign to the fold
minimizing the sum over j of (x_j times n_j) / N_j², where n_j is
that fold's count to date. This minimizes the increase in total squared
shares. Use rational arithmetic and smallest fold index on ties. Fold
0 through 6 each serves once as test, next cyclic fold as validation.
Route each linked child by its parent's fold. Always exclude unlinked
children. Report counts and both-class support by role and cell. Any
split parent, date or block, or missing current file, invalidates this
construction. A missing source or class limits transfer claims. No
selection between folds, label balancing or accuracy claim.

Also resolve an inconsistency in the first plan. The count criterion
of at least ten rows retained five T-1425 dates, while three went to
the actual score. Report the count-only comparison and the one also
requiring status beginning with ok. Both use the same date controls.

## 26 December · Sensitivity to arbitrary fold numbers

The planned partitions put 600 to 2,863 four-minute files in one
fold. Several large blocks all went to the lowest index. ICE occurs
only in 0 and 1, so taking them as test and validation together leaves
no ICE training files. Keep that result. Check whether the fold names
matter even when every source keeps the same seven sets of members.

Connect blocks sharing a source-duration cell, transitively. Visit
these separate families by decreasing number of four-minute files,
earliest block first on ties. Within each family try all permutations
of 0–6 as new numbers for original folds 0–6 in order. First minimize
the number of cell and test-fold pairs with positive test count but
no training after setting aside the next fold for validation. Break
ties by minimizing the sum over the seven folds and two lengths of
the squared cumulative file count divided by the squared total for
that length across the release. Then use lexicographically smallest
permutation. Preserve all memberships within each cell, route every
child as before. Report all seven folds, class support and residual
imbalance. No labels in the assignment. This is a post hoc partition
check only.

26 December, after the 147 exact Pm rows were scored. Four DCPP-C rows
carry a trailing space in that field. The T-1425 description counts
151. Keep literal matching and repeat the same limits stripping leading
and trailing whitespace only from the species code.
