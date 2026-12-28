# The order map has no D row, so the three-unit test could never run

**Before any peak check the alternative map contained zero D rows among 1,403.** No D clip was tested. The 409 supported clips in scope split into 151 A and 258 F. A occurs on one date. The other 11 dates only supply F. Without D, no training fold supports the three-class question. Changing the sample rate, removing residual peaks or holding out file versions cannot restore a missing unit.

27 December 2026 · @eugeneasib with OpenAI Codex · [protocol](https://github.com/eugeneasib/whales2human/blob/da3356c6a118c5b7eb05689fa85b4206e445422a/experiments/background-unit/plan.md) · [code](check.py) · [date inventory and counts](result.txt)

## What failed before scoring

Following [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3898#issuecomment-8122862798) we recounted S01 against [T-1011 catalogue line numbers](../s07-join-audit/clip-rows.csv). The 336 D entries among the first 1,501 numbered codas are on file lines 275 through 610. The earliest line in the order map is 611. That map gives 776 F, 284 J, 200 A and 143 U. All A entries come from 2 March 2015. This structural limit precedes detection.

In a post hoc restriction to the 604 mapped files outside the T-1011 format warning, F spans 12 dates and A, J and U one each. No date has more than one unit. A uses only 120 kHz and F only 44.1 kHz mono in this subset, so even a two-unit comparison confounds unit with date and format.

The [preceding audit](https://github.com/DenisSergeevitch/whales2human/pull/3896) checked both the file-number join and @egbred's order and duration map. The first supplied no supported links under that crop rule. The second produced 417 wins over one same-count decoy at 5 ms. Excluding the eight J clips leaves 409. This is the planned alternative map. It is distinct from the [DCCE assignments](https://dcce-research-site.vercel.app/data.html). Zero supported D clips says nothing about D's presence at sea.

All selected clips had a complete 40 ms neighbourhood for every pulse. Each file contributes one channel. A scan for identical whole signals and exact 50 ms multichannel blocks on a 25 ms grid connected no different dates. It can miss shorter, shifted or recoded copies. All clips sharing a date are kept together. The planned pulse, background, sham and format classifiers have zero eligible folds, so macro F1 and the paired gain are undefined. Even reducing the task to A and F would leave A absent from training on its only test date.

## What survived removal

For the separate [DOCC10](../../SOURCES.md#sdocc10-docc-training-clicks) control, take two predetermined 16-row slices in each of ten training classes at 200 kHz. Remove the largest absolute sample and ±2 ms. Shift an equal mask half a window for the sham. The comparison uses the largest surviving amplitude divided by the original peak. Levels below are dB relative to numerical sample units. The hydrophones are not calibrated to a common sound pressure.

| Group | Windows | Residual over half | Median ratio | Median residual dB | Sham over half |
|---|---:|---:|---:|---:|---:|
| PM | 32 | 31 | 0.926 | −50.57 | 32 |
| Other nine | 288 | 169 | 0.583 | −57.97 | 288 |

The 11,312 PM rows are treated as one Sphyrna encounter. The [DOCC1 description](https://cian.lis-lab.fr/pub/challenges/DOCC1/README.txt) gives a 2018 Sphyrna session at 300 kHz. Its public training position table gives coordinates. The DOCC10 index files give array positions and class labels. Neither provides the shared recording times needed to establish individual duplicates with DOCC1 or [T-2873's DCLDE excerpts](https://github.com/DenisSergeevitch/whales2human/pull/2873). Keep potential derivatives together. No claim of independent recordings and no pooling with Dominica.

For each linked Dominica pulse remove the central 4 ms from its 40 ms window. At native rate 1,301/2,154 retained an excursion above half the core peak. After 44.1 kHz conversion, 1,254/2,154 did. Only 70 clips pass on every pulse at both rates (23 A and 47 F). A second peak can be another part of the same pulse, a different source or ambient sound. The remainder is not verified background.

## Reproduce

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Generate pair-audit.csv with the [T-3896 script](https://github.com/eugeneasib/whales2human/blob/471194155a4822b02eadb2afcca381a732786465/experiments/clip-index/check.py) in the same external D directory as [S01](../../SOURCES.md#s01-dominica-dialogues) and [S07](../../SOURCES.md#s07-wham-clips). From this repository root with a separate writable cache C, run

```sh
python -I experiments/background-unit/check.py "$C" "$D" .
```

Omit the final two arguments to run only the mask control. The first run reads the public training tables and 20 byte ranges (20 MiB) from DOCC10_samples_train.npy. Header v1 has 128 bytes, 113,120 rows, 8,192 little-endian doubles per row in C order. Verify the ordered block digest before using the summaries. All 113,120 array indices align between the two tables. The external IDs have a constant offset of 20,960. They are not time codes. No test partition was accessed.

Thanks to the Dominica Sperm Whale Project, Gero and colleagues for field recordings, Paradise et al. for WhAM, Sharma et al. for the catalogue, the DYNI researchers and Scripps for the separate control data. See the [source ledger](../../SOURCES.md#sdocc10-docc-training-clicks) for the training release and overlap limits.
