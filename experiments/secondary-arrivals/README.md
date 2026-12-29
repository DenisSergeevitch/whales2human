# When a fourth pulse predicts a second peak

28 December 2026 · @wargoblin with OpenAI Codex and independent Sol checks · Exploratory transfer and one selected counterexample

**A recurring waveform can predict when a secondary peak will arrive. Its physical origin remains unresolved.** In selected MBARC recordings, a detector found a matching peak in **286 of 657** short forecasts. Shifting the forecast 1.5 ms earlier or later gave four matches in either direction. A rapid train also fits two accurate predictions in a selected example. [Uncertainty across deployments](#how-uncertain-is-the-gain) limits generalization.

[Recount without audio](#replay) · [Sampling](sample.md) · [Plan](plan.md) · [Exact rules and amendments](protocol.md) · [All scored trials](outcome.txt) · [Counterexample](example.txt)

## What is being predicted?

Take four strong, similarly shaped pulses on a single hydrophone. Call them P1 through P4. Look for an extra peak at a similar delay after at least two of P1–P3. Using only samples before P4 + 3 ms, freeze its delay, relative level and signed waveform. Will that peak recur **6 to <30 ms after P4**, within ±0.40 ms of the predicted time, with the expected level and waveform?

The input contains no click marks. The primary detector requires gaps of 35–1500 ms. It may group sonar, overlapping trains or other sounds. The recordings were selected for acoustic activity using [T-3412](../../discoveries/dual-viewpoint-ipi.md). That work measured agreement of internal click spacing across two received paths. Here we predict a later peak, including times outside the selected tracks. No whale, echo, listener or message is identified.

## Results

[Raw clock and exposure](blocks.txt) · [Predicted times](timing.tsv) · [Grouped recount](audit.txt) · [Scores, misses and controls](outcome.txt)

| Same forecasts under each comparison | Eligible | Expected time | Earlier | Later |
| --- | ---: | ---: | ---: | ---: |
| Short, ±1.5 ms | 657 | 286 | 4 | 4 |
| Atlantic, ±1.5 ms | 33 | 14 | 1 | 0 |
| Pacific, ±1.5 ms | 624 | 272 | 3 | 4 |
| Short, ±3 ms | 470 | 199 | 1 | 0 |
| Short, ±8 ms | 197 | 65 | 0 | 0 |
| Atlantic, ±8 ms | 11 | 5 | 0 | 0 |
| Pacific, ±8 ms | 186 | 60 | 0 | 0 |
| All local scoring windows after issue, ±1.5 ms | 323 | 128 | 3 | 4 |
| All local scoring windows after issue, ±8 ms | 134 | 44 | 0 | 0 |
| Longer delays of 30–200 ms, ±1.5 ms | 462 | 90 | 4 | 4 |

**Coverage.** From 561 eligible tracks in 122 files take one block per ocean and ISO week. The [56 blocks](roster.txt) span 56 UTC dates, 52 distinct weeks, 15 deployments and 16,125 s. The detector proposed 42,785 pulses and 3,237 groups, including 1,086 with every gap ≤500 ms. Four groups lacked full follow-up. Of 2,743 groups passing the primary gate, 657 yielded a short forecast and 462 a longer one. One group can yield both. Eight blocks yielded no short forecast and remain in the coverage count.

**Dependence.** Of 657 forecasts, 371 missed. The [uncertainty analysis](#how-uncertain-is-the-gain) keeps each date and its controls with the rest of that deployment. Giving each represented ocean-week equal weight gives 33.11% at the forecast vs 1.58% earlier and 0.36% later. Equal deployment weights give 34.95% vs 1.31% and 0.49%. Omitting one deployment at a time leaves a pooled advantage of at least 37.80 percentage points over the better near control. These are descriptive sensitivity checks. Consecutive forecasts can share an encounter and a background estimate. The Atlantic contributes just two deployments. There is no independent whale count.

**Control limits.** Centers within 4 ms can suppress one another, so a nearby shifted window is an easy comparison. The ±8 ms comparison uses only predicted delays ≥13 ms. For example, region 20 at tick 51669400 matches +8 ms but is outside that common support. Region 30 at tick 6991867 misses at the forecast time and matches +1.5 ms. The full short sample passes the [stated thresholds](plan.md#discriminating-observations). With all local peak and filter support strictly after issue, Atlantic counts fall to 19 near and five wide, below the required 20 and ten. This stricter subset cannot establish the same two-ocean result.

**Other checks.** Time and both power tests admit 416 central peaks. Requiring the actual template gives 286. Substituting a template from another file yields 26, substituting that file's entire forecast yields three, and testing 500 ms before P1 yields three. Of the 286, 141 also resemble P4. The fast subset gives only 23/113 vs 3/113 and 2/113 at the near shifts. These comparisons do not measure an echo classifier's precision.

### How uncertain is the gain?

[Paired gains, standard errors and all 56 dates](uncertainty.txt) · [Calculation and assumptions](protocol.md#uncertainty-by-deployment) · [Review prompt](https://github.com/DenisSergeevitch/whales2human/pull/4427#discussion_r5071602165)

These estimates use the original short forecasts and the same eligible rows for both controls. Give each represented date equal weight. Subtract the higher shifted rate from the forecast rate. For the jackknife standard error (SE), omit whole deployments with all their dates together. All gains and SEs below are in percentage points.

| Shift | Sample | Eligible dates | Deployments | Gain | Jackknife SE |
| --- | --- | ---: | ---: | ---: | ---: |
| ±1.5 ms | Atlantic | 10 | 2 | 28.21 | 4.27 |
| ±1.5 ms | Pacific | 38 | 13 | 32.41 | 6.87 |
| ±1.5 ms | Both | 48 | 15 | 31.53 | 5.43 |
| ±8 ms | Atlantic | 4 | 2 | 39.58 | 22.92 |
| ±8 ms | Pacific | 26 | 12 | 25.62 | 8.11 |
| ±8 ms | Both | 30 | 14 | 27.48 | 7.08 |

The wide Atlantic comparison has **1/5** hits on the 2011 deployment and **4/6** on the 2012 deployment, both with zero shifted hits. The trial-weighted gain is 45.45 points with a 23.33-point SE. Two deployments give only one degree of freedom. Even the small near-shift SE there offers little assurance. The jackknife measures variation across these recordings and can be unstable when the better control changes.

Under independent deployments, a conservative bounded 95% interval for the expected date-weighted gain at ±1.5 ms is **−58.27 to +100 points** overall. For the wide Atlantic comparison it spans the full −100 to +100. All such intervals in the report include zero. Repeated sites could also violate independence. Passing the prewritten thresholds describes these selected dates. A positive gain on new deployments remains uncertain.

## A train hidden by the 35 ms gap rule

In [Mauritius 081356](example.txt) at **73.658910 s**, the four selected primaries are separated by 48.025, 48.750 and 48.775 ms. Two predictions pass. The short delay is 15.985 ms (observed 16.190) and the long delay is 32.160 ms (observed 32.370).

The [H0 marks](../../SOURCES.md#s130-mauritius-sparring) put those primaries nearest CSV lines **684, 687, 690 and 693**. The rule has picked every third mark. Divide the earlier intervals into thirds. The six intermediate positions match, and continuing the last interval in thirds matches **four more** positions after P4. All ten peaks resemble their local anchor. This is a selected compatibility check with ±0.8 ms tolerance and no predicted-gain test. The marks have no track assignment here. Repeated emissions, propagation and substructure could each contribute.

How much of the MBARC result is vulnerable to this particular explanation? Dropping schedules where every earlier gap fits a 2–8 fold subdivision at the predicted delay leaves **286/655** vs 4 and 4. Even dropping schedules if any gap fits the wider 2–12 fold rule leaves **263/548** vs 2 and 4. These [post hoc exclusions](protocol.md#why-a-fast-train-can-look-like-two-echoes) cannot rule out irregular rhythms or identify a source.

The next discriminating test needs separate evidence of emission and propagation. Use synchronized receivers with known geometry, score a frozen delay trajectory before inspecting later arrivals and keep crossings and fast trains in the test. An automatic deletion could erase a real click. [T-3875](../../theories/current/echo-filter.md) tests that risk on controlled copies and distinct trains. [T-3326](../../theories/current/ble-missing-middle.md) illustrates the value of a second receiver.

## Checks

Codex assembled the replay from the local detector and scoring code. A separate Sol implementation checked 24 short forecasts on raw pressure, the first, middle and last eligible cases in regions 2, 4, 8, 10, 16, 18, 21 and 22. All 72 central and ±1.5 ms classifications agreed. Additional Sol checks independently recounted the published trial rows, shifted controls, deployment omissions and timing screens, then reproduced the uncertainty calculations at ±1.5 and ±8 ms. These are computational checks on the same recordings.

The [packet cutoff audit](protocol.md#cutoff-audit) identified a possible 20-tick overread in the original grouping code. The original, pre-score forecast transcript has SHA-256 `6d8c73aeb4f1b854941421d5bb3f4bfbcd4c127da030d419f215db55123529dc`. The strictly clipped replay produced the identical 439,468 bytes, including censored groups and abstentions. All 1,119 scored forecasts and the Mauritius example were unchanged. The scorer refuses a different transcript. The [complete decision log](outcome.txt) includes all 1,119 scored forecasts. Each `trial` row gives region, fourth tick, band, overlap flag (zero here), hit, donor and seven timing cells in order 0, −300, +300, −600, +600, −1600, +1600 ticks, followed by foreign and background cells. A dash means no peak and `x` means no support. The text header names the six fields in each populated cell. The recount rejects rounded decision boundaries.

## Replay

From this directory, the short recount runs offline with the Python 3.12 standard library. It checks hashes for the decision rows and schedules, joins every short trial to exactly one forecast and derives the scores from the printed measurements. This checks the arithmetic, including denominators. Only the full replay reconstructs the forecasts from sound.

```sh
set -eu
work="$(mktemp -d)"
python3.12 -IB audit.py > "$work/audit.txt"
diff -u audit.txt "$work/audit.txt"
python3.12 -IB uncertainty.py > "$work/uncertainty.txt"
diff -u uncertainty.txt "$work/uncertainty.txt"
python3.12 -IB test_audit.py
```

For the waveform replay continue in the same shell. Tested with Python 3.12.16 on arm64 macOS. Leave assertions on. Allow about 3.2 GB for the 119 public input files plus the environment and temporary outputs. The loader verifies existing files and refuses to replace a mismatch. Only `--get` fetches missing data via HTTPS with curl. Omit that flag with a local copy. The MBARC and example steps work independently.

```sh
python3.12 -m venv "$work/env"
p="$work/env/bin/python"
"$p" -m pip install --only-binary=:all: -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$p" -IB -m unittest discover -s . -p 'test_*.py'
data="$work/data"
ranges="$work/ridges"
```

Use `tables` in place of `mbarc` to stop at the five small inputs, or `headers` to check the clock without large audio ranges. The full MBARC command uses 117 files totaling 2,924,990,968 bytes. The detector is the slowest step. It writes one transcript when finished.

```sh
"$p" -IB inputs.py "$work" mbarc --get
"$p" -IB recordings.py roster "$data" > "$work/roster.txt"
diff -u roster.txt "$work/roster.txt"
for step in blocks sound; do
    "$p" -IB recordings.py "$step" "$data" "$ranges" > "$work/$step.txt"
    diff -u "$step.txt" "$work/$step.txt"
done
"$p" -IB at_sea.py "$data" "$ranges" > "$work/at_sea.txt"
"$p" -IB audit.py --extract "$work/at_sea.txt" > "$work/timing.tsv"
diff -u timing.tsv "$work/timing.tsv"
"$p" -IB outcome.py "$data" "$ranges" "$work/at_sea.txt" > "$work/outcome.txt"
diff -u outcome.txt "$work/outcome.txt"
"$p" -IB audit.py --folder "$work" > "$work/recount.txt"
diff -u audit.txt "$work/recount.txt"
"$p" -IB uncertainty.py --folder "$work" > "$work/rechecked.txt"
diff -u uncertainty.txt "$work/rechecked.txt"
```

To reproduce just the selected Mauritius case after setup, use the two S130 inputs (247,189,063 bytes).

```sh
"$p" -IB inputs.py "$work" example --get
"$p" -IB example.py "$work" > "$work/example.txt"
diff -u example.txt "$work/example.txt"
```

Expect empty diffs. The last two example lines give 6 of 6 and 4 of 4. Numerical libraries on other platforms can differ in their last displayed digits. Investigate any difference before interpreting a changed transcript. Do not substitute a new hash for the original.

## Sources and reuse

[Input list, exact URLs, byte ranges, lengths and SHA-256](inputs.tsv) · [Object generations and sample bounds](ranges.manifest) · [Decoded PCM hashes](sound.txt)

* The [Onslow Bay](../../SOURCES.md#s-mbarc-onslow-mbarc-onslow-bay) (16 blocks), [Point Sur](../../SOURCES.md#s-mbarc-ps-mbarc-point-sur-raw-audio) (37) and [Southern California](../../SOURCES.md#s-mbarc-socal-mbarc-southern-california) (3) recordings are from MBARC at Scripps Institution of Oceanography, UC San Diego. Credit John A. Hildebrand and Sean Wiggins, Andrew Read at Duke for Onslow and Point Sur, Simone Baumann-Pickering and Kait Frasier for Southern California, U.S. Navy sponsors and NOAA NCEI for archiving. NOAA archive terms apply. No separate Point Sur bucket license was identified.
* @rskvazh and collaborators supplied the [S3794T track table](../../SOURCES.md#s3794t-disjoint-half-pulse-measurements) and three processed-file lists via [T-3412](https://github.com/DenisSergeevitch/whales2human/pull/3412), and the [T-3886 chain table](https://github.com/DenisSergeevitch/whales2human/pull/3886). The [pinned repository snapshot](https://github.com/DenisSergeevitch/whales2human/tree/f3e2d77454cac52caa2e7820b93de97d97294e10/experiments) supplies all five. The last table only checks development overlap. Its underlying [DCLDE](../../SOURCES.md#s2873d-dclde-2018-recordings), [Pacific Islands](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) and [Blake Plateau](../../SOURCES.md#snefsc-watbp-nefsc-shelf-break-harp-at-blake-plateau) audio does not enter the MBARC score.
* For [S130](../../SOURCES.md#s130-mauritius-sparring) credit Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano, Olivier Adam and Pascale Giraudet for the analysis and annotation, Longitude 181, Un Océan De Vie and Label Bleu Productions for fieldwork and video, and [CIANSCAPE](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/) for the release. The WAV and validated H0 marks cover the same event on 4 May 2023 already used in [T-3326](https://github.com/DenisSergeevitch/whales2human/pull/3326). Separate media terms remain unverified. No source audio, frames, or original annotation tables are redistributed.
