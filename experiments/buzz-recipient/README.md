# Replay the absolute buzz forecasts

[T-1286 · #3917](https://github.com/DenisSergeevitch/whales2human/pull/3917)
· [Result](../../theories/failed/buzz-recipient.md)
· [Plan at 408cbb5cb](https://github.com/rocketmandrey/whales2human/commit/408cbb5cb40d087b436b45de9dc57fa9dc6c0964)
· [Plan with pre-score mixture check](plan.md)
· [Post-score weight challenge](weight-plan.md)

## Inputs and commands

From the repository root use Python 3.12.16 and set D to an empty
directory outside the checkout. Download the three files once.
The readers verify their SHA-256 values before parsing data. There
are no manual choices in this replay. Keep the individual predictions
outside the repository.

```sh
python3.12 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 pandas==3.1.2 scipy==1.17.1 rdata==1.1.0 xarray==2026.9.0
curl -fLsS --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
curl -fLsS --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
curl -fLsS --retry 2 'https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1' -o "$D/experiment_clean.RData"
"$P" -I experiments/buzz-recipient/score.py "$D" --details "$D/cases.csv"
"$P" -I experiments/buzz-recipient/check.py "$D" "$D/cases.csv"
"$P" -I experiments/buzz-recipient/weight.py "$D"
"$P" -I experiments/buzz-recipient/training.py "$D"
```

Expect **RETIRE**, 729 training and 1,121 evaluation windows. H/C/F/G
losses are .520585/.530247/.524585/.529767. The details give both
original R target row names per pair, latest flags x, target flags y,
probabilities by model and direction, and average shifted log losses.
To list all 642 F misses (use H, C or G in place of F for the others):

```sh
"$P" -I - "$D/cases.csv" <<'PY'
import csv, sys
with open(sys.argv[1], newline="") as f:
    for r in csv.DictReader(f):
        for b in "LR":
            if (float(r["F_"+b]) >= .5) != int(r["y"+b]):
                print(r["group"], r["left"], r["right"], b)
PY
```

## Which records count?

Use the [parent's grid inventory](../buzz-side/README.md#views-and-screening)
and [split and clocks](plan.md#records-and-cutoff). All views of
each deployment remain together. Apply exclusions in column order.
History includes missing boundary depth. Later mask includes the
hidden and target minutes. No further target flags were missing.

| Pair | Left rows | No match | History | Shallow | Later mask | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 1,539 | 740 | 6 | 374 | 0 | 419 |
| 182 | 1,208 | 465 | 466 | 132 | 0 | 145 |
| 186 | 1,004 | 280 | 459 | 98 | 2 | 165 |
| 241 | 1,406 | 152 | 278 | 467 | 6 | 503 |
| 244/245 | 2,075 | 1,443 | 338 | 109 | 4 | 181 |
| 255 | 1,059 | 567 | 23 | 210 | 0 | 259 |
| 259 | 363 | 63 | 63 | 59 | 0 | 178 |

Late exclusions by L/R cue in order 00/10/01/11 were 2/0/0/0
on 186, 2/2/1/1 on 241 and 0/3/0/1 on 244/245. The [parent
reader](../buzz-side/score.py) removes marks from the hidden minute
onwards and reconstructs each history as a cutoff check. This tests
the minute-table inputs. It cannot show that a human could assign
buzzes or calibrate the stroke detector in real time.

## Checks and exceptions

[T-1286](../../theories/failed/buzz-side.md#what-did-the-update-add)
already reported the full losses for H, F and D on the original flags
(half the unrounded H − F gives −.006827 per recipient below), while
this audit scores the corrected flags and compares F with G.

| Alternative on the same recordings | Paired windows | H − F | C − F | G − F |
| --- | ---: | ---: | ---: | ---: |
| Repaired UTC | 1,121 | −.004000 | +.005662 | +.005182 |
| Original flags | 1,121 | −.006827 | +.003649 | +.011133 |
| Exclude affected dives | 948 | −.004962 | +.005581 | +.004429 |
| Events −1 s | 1,121 | −.004289 | +.005165 | +.004245 |
| Events +1 s | 1,121 | −.005242 | +.004848 | +.004557 |
| Right clock −15 s | 1,121 | −.003770 | +.005693 | +.005182 |
| Right clock +15 s | 1,128 | −.006758 | +.003649 | +.003609 |

The first run stopped on an incorrect assertion of five affected
dives per tag. Five lost **all** their marks on each tag. The planned
≥5 lost minutes also includes one partially affected dive on each
([published breakdown](../buzz-marks/output.txt)). We corrected the
assertion to six per tag and kept the original inclusion rule.

OpenAI Codex implemented the analysis and an independent check. The
[main replay](score.py) uses [archived events](../buzz-side/clock.py),
Newton fits and exact shift averages from group prevalence.
[The second computation](check.py) uses [chart keys](../buzz-key/reference.csv)
and a [second match and least-squares fit](../buzz-side/check.py),
then explicitly cycles flags. They share the minute decoder and
observations. On the nominal run all 1,121 keys, 4,484 flags, 8,968
probabilities and 2,242 shift losses agreed within 1e−9. The independent
scalar search reproduced the [convex minima](weight.py) to six decimals.
An earlier environment with NumPy 2.2.6 reported matrix multiplication
warnings on macOS. The pinned environment reproduced the scores without
those warnings. The sensitivity runs use the main implementation alone.

## Training sensitivity

[training.py](training.py) repeats the post hoc check suggested by
[@valeriyischenko](https://github.com/DenisSergeevitch/whales2human/pull/3917#issuecomment-8122736156).
After the usual screening it matches each target minute k to its
original [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
row. Drop both directions if either tag has `UPAS_tsince == 0`
anywhere from k−6 through k inclusive. This excludes the first 132
eligible windows of 199a/b (419 to 287) and none on the other tags.
Refit on 597 windows instead of 729. Keep the same 1,121 corrected
test windows and give each test pair equal weight.

The [output](training.txt) gives losses in nats per recipient and
their differences for both fits. On the smaller training set F loses
to H on all four pairs (.535688 against .527724 overall). C combines
the partner's depth, depth changes, strokes and earlier starts with
the pair's depth gap and timing offset. The [model definitions](plan.md#two-competing-updates)
explain why C − H cannot isolate any one input. This check reuses
the original encounters.

## Credit and limits

* [S148M](../../SOURCES.md#s148m-norwegian-minute-records), Saana
  Isojunno and the 2005 and 3S teams (2020, CC BY 4.0). Training minutes.
* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen et
  al. and 3S-2019-OPS (2025), study archive revision
  `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`. Link only, separate archive
  terms unclear. Test minutes, strokes and original flags. The authors
  identified wearer trains from tag audio and spectrograms. Baseline
  may include later hours after sonar.
* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem,
  Miller and Isojunno, OSF v1 (2026 file, CC BY 4.0), with the acoustic
  audit and field teams. We read deployment, UTC and label.
  [T-3375](../../theories/current/buzz-key.md) confirms the
  [T-2964 repair](../buzz-marks/README.md) from Kvadsheim et al.'s
  [S300F](../../SOURCES.md#s300f-norwegian-depth-plots) charts (2021,
  link only). We used their derived keys. These views can share labels.
* Kvadsheim, Lam and the cruise team, [S164F](../../SOURCES.md#s164f-double-deployments)
  (2020, link only), Table 3.8 and Fig. 3.5. Use tag IDs given the
  disagreement on which 241 animal was focal. The printed release time
  for 259b precedes deployment. We used the published minute grids
  without inferring a new release time. Omitting 259 leaves H − F
  at −.004352. Continuous attachment and acoustic arrival are unresolved.
