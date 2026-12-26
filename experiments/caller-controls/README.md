# Replay T-3359 · Stroke forecasts after a shared train

[Result](../../theories/current/caller-controls.md) · [#3359](https://github.com/DenisSergeevitch/whales2human/pull/3359)
· 26 December 2026 · @Waland2 with OpenAI Codex

## Files

Keep the three inputs and the output CSV outside the checkout.
The [inventory and SHA-256 pins](plan.md#one-group-six-views)
cover both views of one Norwegian encounter, 29–30 August 2019,
including the night across midnight. All records were used before.

* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
  Tiago A. Marques and the original tag and annotation teams.
  Retrieve `clall.txt` via Related Files in the
  [supplement at f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
  No separate file license identified. Local analysis only.
* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
  Paul J. Wensveen and colleagues, 3S-2019-OPS deployment, annotation
  and movement teams. Download the raw
  [Supplementary_data.Rdata at 0a36e4c7](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata).
  Article CC BY 4.0, separate data license unclear. We use depth,
  strokes, the baseline flag and Surface status for a sensitivity
  check. Neither tag is in the documented buzz repair. We do not
  use buzz labels.
* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
  Alec Burslem, Patrick Miller and Saana Isojunno with the same
  3S acoustic audit teams, [OSF supplement](https://doi.org/10.17605/osf.io/g698z),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Save [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
  (320,502,077 bytes). Read only primitive vectors from the event table,
  merge regular-click intervals and compare with listed detections.
  The 5 Hz movement series inspected during planning begins in July
  2017 and cannot supply 2019 stroke times.

## Run

From the repository root, with Python 3.12.16, NumPy 2.5.5, pandas
3.1.2 and rdata 1.1.0. Set D to the external folder containing the
three original files. No manual event choices. Use a checkout with
LF endings for the existing T-1338 code digest checked by T-2648.

```sh
python -I experiments/caller-controls/score.py "$D/clall.txt" "$D/Supplementary_data.Rdata" "$D/experiment_clean.RData" "$D/rows.csv" > "$D/score.txt"
python -I experiments/caller-controls/diagnostic.py "$D/clall.txt" "$D/Supplementary_data.Rdata" "$D/experiment_clean.RData" "$D/rows.csv" > "$D/diagnostic.txt"
diff -u experiments/caller-controls/score.txt "$D/score.txt"
diff -u experiments/caller-controls/diagnostic.txt "$D/diagnostic.txt"
```

[score.py](score.py) uses @alexalexalex333000-ctrl's [T-2612](../shared-effort/run.py)
including the clock and matching work of @weals-theater and @Danikanik,
and @gulldan's [T-2648 reader](../click-imprint/intervals.py).
Each input is verified before parsing. The [output](score.txt)
includes every real decision and every missed match. Rows h and k
are one-based positions in the original minute table. D is change
from h to k and P change into h. A leading c denotes the control.
The CSV contains 156 rows, 26 trains in each of six settings. Rank
counts from one on the sorted unique provisional A list. The
[diagnostic](diagnostic.py) uses the CSV, rebuilds the primary pools
and searches intervals of possible delay. Expect [9 qualifying trains,
9 at most](diagnostic.txt). All reported changes are derived values.

## Record of decisions and checks

1. [First plan, 0958e4b6](https://github.com/Waland2/whales2human/commit/0958e4b67354c32ef871caef366cff00a84b38d3)
   and [details before scoring, 028a0fe3](https://github.com/Waland2/whales2human/commit/028a0fe393a5f7c22029fe5ff45becaf3a08b528).
   In [the primary comparison](score.txt#L40-L52) the matched decline
   was −1.11 strokes against −1 required, −0.33 after prior change.
   Nine matches fell below 12. No verdict on a listener effect.
2. [Post-score plan, db2bf7bd](https://github.com/Waland2/whales2human/commit/db2bf7bda53d431c7aaa189331cf2b26983c4f31).
   Two omissions reverse the contrast. The first interval sweep
   ([9d95e384](https://github.com/Waland2/whales2human/commit/9d95e38443cd6bef7d5797c4e414111dc26f73b2))
   gave 9–11 possible matches.
3. [Refinement, bc98afa6](https://github.com/Waland2/whales2human/commit/bc98afa6f87881e291af4cb6d3101e4922bad2c9),
   after a second implementation found only nine. Requiring the
   preceding B mark to stay the same within each admissible gap
   tightened the upper bound to nine. The program still prints both.
   No change to the primary verdict.

The research agent checked each retained prefix with later and
exact-cutoff marks removed, altered movement from the forecast boundary
and clipped annotations there. This cannot undo retrospective labeling
or the control veto around a cross-list match. A separate Codex instance
rebuilt choices from the plan and original inputs before inspecting the
scorer. It matched the 26 real locators, all six sets of control choices,
coverage, contrasts and bounds. Its delay check first intersected B's
allowed movement and search windows, then sought a continuing train on
A. The nine example ranks and upper bound agreed. These are independent
calculations on the same data. The [post-score program](diagnostic.py)
itself shares the primary reader and matching code.
