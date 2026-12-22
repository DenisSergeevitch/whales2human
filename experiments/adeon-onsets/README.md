# T-1152 · Two speed-ups on ADEON

@weals-theater · [#1152](https://github.com/DenisSergeevitch/whales2human/pull/1152) · LISTENER

[Result and limits](../../theories/current/adeon-onsets.md) · [Initial plan](PLAN.md) · [Scorer freeze](FREEZE.md) · [Credits](../../SOURCES.md#saon-adeon-onsets)

**Insufficient data.** In 72 reserved clips the known exposed denominator is 2. Read the [date ledger](results/days.csv) alongside the [decisions](results/decisions.csv). Each row is one opportunity, with repeated opportunities per recording. No audio or source worksheets are included.

## Replay

Use a checkout of this contribution. Run from the repository root. Python 3.14.6, NumPy 2.5.5, SciPy 1.18.1, SoundFile 0.13.1, libsndfile 1.2.2 and curl were used. For the statistical check alone, Python and NumPy suffice. Use an environment with the dependencies installed and assertions enabled.

```sh
cd experiments/adeon-onsets
python3 validate.py
python3 -I independent.py results/decisions.csv
```

Expect 98 known training and 19 known test rows, coefficient +0.07623858, Brier scores 0.16899571 and 0.16956210, gain −0.00056639. The checker fits logistic models with its own Newton solver on common decision rows. It compares arithmetic, with no independent source discovery.

For the full public-data rebuild choose an empty external directory. The example creates one. Allow at least 4 GB there for 2.827 GB of audio and intermediates. The run contacts Figshare and NOAA GCS. No key, manual annotation or uploaded data required.

```sh
D=$(mktemp -d)
sh replay.sh "$D"
```

The run checks the inventory, metadata hashes, audio sizes, cloud MD5s and SHA-256s before scoring, then checks calibration, prefix invariance, waveform examples, probabilities, influence, controls, simulations and gates. All new files go under the chosen directory. A metadata change stops the pinned replay. Inspect the upstream version before proceeding. File paths are relative to [the NOAA bucket](https://storage.googleapis.com/noaa-passive-bioacoustic/). Original archive rights remain with the stewards. Acquisition here used bounded temporary storage and retained only necessary local clips for further checks. The replay keeps inputs externally for inspection.

## Reading the tables

- [Spent](spent.csv) covers all reviewed dates of #1060. [Hours](hours.csv) indexes 210 validated deployment/station hours with Figshare row locators. A question mark denotes a missing field. A candidate is a sampling-hour candidate. Only [files](files.csv) with hashes in [audio.sha256](audio.sha256) were consumed. The 9-minute midnight guard also removes the WIL candidate on 2018-12-19 and HAT on 2019-07-29. [Metadata](metadata.csv) pins the ZIP, 14 worksheets and 28 device records. [Legacy](results/legacy.csv) pins only the first 42 FLAC bytes in 14 other prefixes.
- [Hardware](results/hardware.csv) and [training calibration](calibration.csv) summarize the channel metadata, sample-equivalent arm lengths, included angles in degrees, design condition number and coefficient of variation. A single channel shift and a staggered shift are separate destructive controls. [Training](results/train-clips.csv) and [test](results/test-clips.csv) give every clip, including ineligible deployments. The shifted column is the sum of decision counts in both training controls. Missing means untested.
- [Days](results/days.csv) includes all consumed dates. Files and calibrated counts are distinct. Only calibrated clips contribute to starts, pairs and outcomes. Brier values on training dates are in-sample. Blank scores are undefined. An omitted zero-row group leaves the fit and predictions identical. [Influence](results/influence.csv) covers every group with a decision, including groups with unknown outcomes only.
- In [decisions](results/decisions.csv), t is the decision in seconds from file start. A and B are local indices. ia and ib are zero-based click indices. The end index belongs to the B crossing, or −1 if none was marked. y is 1 for a qualifying new crossing, 0 for covered follow-up or an earlier competing crossing, ? for uncertainty. m is B's median gap, trend compares last two versus four earlier gaps divided by m, cv is standard deviation divided by m, age is seconds since last click, since is seconds since last declaration capped at 60 including left-censored histories. Rate is B clicks over 10 s, activity is log(1 + local clicks on tracks already reaching ten marks in the available prefix, counted over 10 s), deep is a site indicator. Match identifies a prior ordinary row chosen without its label. Probabilities p0 and p1 include unknown rows. The lag and future flags are diagnostics only.
- [Train](results/train-prefix.csv) and [test](results/test-prefix.csv) prefix checks compare all decisions and features through first, median and last distinct stop among the first/last decision and exposure times per decision-bearing clip. [Train](results/train-audit.csv) and [test](results/test-audit.csv) waveform audits include uncalibrated examples too. Join on event. For a B crossing the ten marks end at that crossing, otherwise at the last available pre-decision B click. [Follow-up](results/followup.csv) is a retrospective fixed-cone sensitivity only.
- [Shift and lead controls](results/controls.csv), [waveform injections](results/injection.csv) and [design simulations](results/power.csv) answer different questions. The simulations preserve the observed masks. The common-driver scenario regenerates A, so its denominator differs. No extrapolation to an acoustic effect in the population.
