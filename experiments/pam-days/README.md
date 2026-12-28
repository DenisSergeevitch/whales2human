# Rebuild the click detector's split by recording and day

[T-3407 report](../../theories/current/pam-days.md) · [#3407](https://github.com/DenisSergeevitch/whales2human/pull/3407)
· @Waland2 with OpenAI Codex · 26 December 2026

Start with the [calendar](days.csv) to look up a source and day or
the [overlap table](references.csv) to check Caribbean and California
records. Only derived counts and proposed group IDs are in this directory.
The commands below also produce row-level joins outside the checkout.

## Replay

From the repository root, set `D` to an external directory and use
a fresh Python 3.12 environment. Tested with Python 3.12.16, PyTorch
2.9.1+cpu, NumPy 2.5.5 and openpyxl 3.1.5. These commands use the
PyTorch CPU wheel index for Linux or Windows.

```sh
python3 -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.9.1
python3 -m pip install numpy==2.5.5 openpyxl==3.1.5
python3 -I experiments/pam-days/get_inputs.py "$D"
python3 -I experiments/pam-days/audit.py "$D/pam" "$D/runs" "$D/s28v/rsos211737_si_002.xlsx" "$D/out"
python3 -I experiments/pam-days/check.py "$D/pam" "$D/runs" "$D/s28v/rsos211737_si_002.xlsx" "$D/out"
```

[get_inputs.py](get_inputs.py) retrieves 26 small public data files.
Existing copies at the paths in [inputs.sha256](inputs.sha256) suffice
offline. The two inputs from this repository are the T-28 cases and
T-1425 file table, checked at their Git line endings (LF and CRLF).
Zero manual matching steps. No external code, weights, tensors or audio
from the research deposits are run or required.

[audit.py](audit.py) must reproduce 7,668 assignments in each of the two
example runs before projecting the short-clip split. Expect 1,151 test
parents exposed, zero exposures with the parent fix, 1,073 still sharing
a day and source, zero after date separation. [check.py](check.py)
reconstructs the permutations by forward swaps from NumPy's MT19937
stream, checks all 105,952 child rows, rebuilds the calendar blocks and
original folds using integer weights, and verifies that the renumbering
preserves the sets. It sums the exact distribution for the random-donor
control, reads the S28V worksheet XML independently and packs the
California intervals backwards. The last line should read
`Seven public tables reproduced`. This compares all seven regenerated
CSVs with the checked-in versions after the independent checks. It is
a second calculation on the same evidence.

## Which files belong together?

- [days.csv](days.csv) has 1,142 source, date and length combinations.
  `neg` and `pos` count the supplied zero and one labels. Blank columns
  on 30 s rows indicate that only four-minute classifier manifests were
  audited. `rms_*` and `vae_*` count the saved partitions. `kept_*`
  counts what remains if the VAE test files stay fixed, excluding all
  lower-priority conflicts on a test date, then on a remaining validation
  date. `exposed` and `used_in_scaling` count distinct VAE test parents
  with linked pieces in each calculation. `train_children_from_test`
  counts pieces. `day` is a filename date, with no verified time zone.
- [scores.csv](scores.csv) reports test file counts, how many have
  same-day training donors, how many lack a different training day
  within source, and mean squared errors. Source codes keep the three
  current BAL deployments separate. A donor set with x positives in
  k files gives (x+1)/(k+2). In the shuffled comparison x has the
  hypergeometric distribution given k and that source's training labels.
  No validation or test labels enter a prediction.
- [references.csv](references.csv) covers the union of CS filenames,
  2019–20 S28V FULL and all T-28 sharp dates in one panel, and CAL plus
  T-1425 in another. `rec` counts distinct S28V recording strings that
  day. `rec_date_prefix` counts those starting with YYYYMMDD. All 274
  such strings occur on the 46 shared dates, 333 strings in all by
  day. `sharp`, `matched` and `seven` count T-28 sharp cases, those
  with peers, and all sharp cases reaching seven. The two T-1425 rows
  marked `echo_vetoed` with 113 and 49 candidates explain why the
  first plan's ten-row threshold gives five dates while the published
  comparison uses three. Both readings give zero shared days with CAL.
- [shifts.csv](shifts.csv) moves reference dates only. It counts matching
  dates and the two label classes for offsets in days. The two peer-matched
  survey dates also have two matches at either one-day offset.
  [california.csv](california.csv) tests the additional timing constraints
  below. None of these dates is reserved for new confirmation.

### Using the folds

The public day table and all three local exports give `block`, the
earliest day connected by a common study spanning successive dates.
Dates are linked globally within a day and across lengths. The BAL
deployments form one study here. Include dates from historical child
names when judging adjacency. Of 1,020 dates in this union, 970 have
current files. Of 234 blocks, 211 have current files. There are no
identical filenames across durations, yet all 67 AS and 51 MED
four-minute days recur at 30 s, covering 3,778 and 5,997 short files.

For test index i from 0 to 6 use `fold == i` for test, the next index
modulo seven for validation and the other five for training. Refit
every learned step on training only, including sound representation
and scaling. Keep all child pieces in the corresponding partition.
Exclude unlinked children. Freeze the assignment before evaluating.
Report all seven denominators and pool predictions made while each
file was held out. Give per-source results with the unsupported
comparisons visible. A fold label does not verify a new animal or date.

| Assignment | Four-minute test sizes, fold 0 to 6 | Tested source without training examples |
| --- | --- | --- |
| [fold](support.csv) | 2,863 · 1,299 · 880 · 777 · 614 · 600 · 635 | CAL and ICE in fold 0 |
| [alt](renumbered.csv) | 830 · 930 · 879 · 973 · 1,129 · 2,076 · 851 | CAL in fold 4 |

The original rule balances each source and duration by file count as
blocks allow. Ties favor smaller indices. The post hoc `alt` keeps each
cell's sets intact and renumbers them together across linked sources.
That places the two ICE blocks in folds 3 and 5 instead of 0 and 1.
CAL has only one date. No assignment can both train and test on CAL
without reusing that date. Both support tables show every role, length,
source and class including zeros. Do not mix assignments. No labels
entered either construction. All data here have been examined.

### Row joins kept outside Git

`row` starts at 2 in each input, counting the header. These locators
only apply at the pinned digests.

| Local output | Corresponding public input | Fields to use |
| --- | --- | --- |
| parents.csv | 4minDataset.csv | `rms`, `vae` original roles, `children`, `in_train`, `in_scale` counts, `reverse` and `reduced` for the two order checks, `day_split` for fixed-test exclusions |
| children.csv | short_clips.csv | `parent_row` links to parents.csv, blank if removed. `encoder` and `scaling` reconstruct the example. `parent_split` follows the parent, `day_split` also excludes date conflicts. |
| thirty.csv | 30secDataset.csv | Group keys for the separate 30 s recordings. No parent link inferred. |

For example, in a replacement run testing fold 2, choose only rows with
`fold` in {0, 1, 4, 5, 6} for all feature fitting, use 3 for validation
and keep 2 for scoring. A child marked `exclude` is never eligible.
If the dates are corrected, rebuild the grouping before any such use.

## Reconstructing the example

The [RMS config](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/experiments/experiment_HandcraftedFeatures/run_outputs/240/features=RMS/split=random,train_sources=all,min_snr=0/LR_5/0/model.batch_size=8,model.kernel_size=20,model.levels=8,model.n_hid=10/.hydra/config.yaml)
uses seed 0. The [spectrogram classifier](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/experiments/experiment_VAE/run_outputs/240/dataset=spectrogram/split=random,train_sources=all,min_snr=0/24/random_state=1/.hydra/config.yaml)
and its [variational autoencoder (VAE)](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/experiments/experiment_VAE/train_vae/run_outputs/dataset=spectrogram/random_split,sources=all/24/random_state=1/.hydra/config.yaml)
use seed 1. The [classifier](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/experiments/experiment_VAE/main.py#L33-L55)
points to the encoder by configuration. The [short-piece loader](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/weakDetector/datasets/clickDataset.py#L30-L63)
uses every row with the saved settings. The [split functions](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/weakDetector/utils/dm.py#L47-L129)
restart the seeded permutation on different sets of rows.
[Scaling](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/weakDetector/utils/mm.py#L79-L104)
takes the first 90,059 short rows in that permutation, of which 88,385
have a [current source code](https://github.com/laiagf/WeakDetector/blob/63e11b491d613bc3564c77f24f67f218d8e0288e/weakDetector/config.py).
Actual tensors and model outputs are unnecessary for these checks.

### Why 1,990 pieces lack current parents

The [June 2025 deletion](https://github.com/laiagf/WeakDetector/commit/ce4b74d3bcc22b310a5973c1f698411572169d23)
took the four-minute list from 7,825 to 7,824, removing a BAL_2 parent
with five pieces. The [April 2026 edit](https://github.com/laiagf/WeakDetector/commit/8ef6e919f982f28742274f3789afdd4495062685)
removed 156 BAL_4 parents with 1,985 pieces. All 7,668 retained names
agree on source, label and the numeric field now named PMR. The
short-piece list still names all 7,825 parents. In the reconstruction
1,377 unlinked rows are in training, 302 in validation and 311 in test.

The [JASA article](https://doi.org/10.1121/10.0044583) reports 101,210
short pieces versus 105,952 here. For four-minute files the first
two columns of Table VI sum to 3,738 against 3,838 supplied positives.
AS accounts for the difference, 157 versus 257. Thirty-second totals
agree at 4,960 positives. The supplied negative counts are 3,830 and
4,952. Both releases are close to half positive. The 7,824 in the
[transfer paper](https://doi.org/10.1111/mms.70265) matches an earlier
file count. Counts alone cannot identify the records behind a study.

### California

Use all [13 high-frequency detection CSVs](inputs.sha256) of
[Scripps and NOAA](../../SOURCES.md#sdclde15-dclde-2015-california-harps).
If each positive is a disjoint four-minute crop at one recorder starting
on the stamped UTC day, and each at least touches a Pm interval, the
number that fit is bounded. Allow any start from four minutes before
a mark to its end. Place each as early as possible. Advancing any
chosen start to the earliest allowed one cannot reduce space for
later starts. Sum across recorders. Even boundary touches count.

The literal Pm screen finds 147 rows. Trimming a trailing space on
four more gives 151 post hoc, with identical ceilings. Raw intervals
allow 399 slots because SOCAL-E row 66 spans April 2009 to April 2012.
Omitting all four intervals longer than 24 hours per the [T-1425
warnings](../../SOURCES.md#sdclde15-dclde-2015-california-harps)
leaves three relevant intervals at CINMS-C. They permit 38 disjoint
starts even allowing both neighboring days. With starts 120 or 60 s
apart the one-day ceilings are 75 and 149 against 174 positive labels.
A different cropping convention, reused segments, unlisted intervals
or a different meaning of the date could each change this conclusion.
Also keep the Mediterranean calendar provisional. The README lists
2004–05 but 146 four-minute and 787 thirty-second names say 2007.

## Audit trail and credit

The [first plan](https://github.com/Waland2/whales2human/blob/1015f59d6b5811e66c0382e00117f5c95e3c2094/experiments/pam-days/plan.md)
precedes the counts. The [dated additions](plan.md) preserve the
previously seen AS example, revision check, line-ending stop, CAL
diagnostic, date regrouping, renumbering and whitespace check.
The separate checking program and a second independent workspace
calculation agreed on the direct overlap. No new encounters were used.

Derived counts and groupings credit [Garrobé Fonollosa et al.](../../SOURCES.md#s3407p-sperm-whale-pam-labels)
and [Vachon et al.](../../SOURCES.md#s28v-caribbean-repertoires)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
See [WeakDetector](../../SOURCES.md#s3407w-weakdetector-splits),
[T-28](../../discoveries/fourth-click-new-encounters.md) and
[T-1425](../../theories/current/dclde15-pace-coupling.md) for the
other assignments. Scripps Institution of Oceanography 2024.
DCLDE 2015 Datasets. NOAA National Centers for Environmental Information.
[10.25921/shcg-1p67](https://doi.org/10.25921/shcg-1p67).
