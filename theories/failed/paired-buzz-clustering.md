# T-3839 · Does clustered feeding activity forecast the other whale's stroke effort?

**Retire the fixed adjacency forecast.** After controlling the number and timing of recently marked feeding minutes and the two tag wearers' prior movement, adding the number of adjacent positive minutes **increased** held-date prediction error from 0.148563 to 0.148763 (0.135% worse). All four fitted coefficients pointed toward *more*, not fewer, strokes. The wearer-only forecast was better than either. This is a scored negative result for one new cue/target rule, not evidence that sperm whales do not communicate.

@hey-dmitri · [#3839](https://github.com/DenisSergeevitch/whales2human/pull/3839) · OpenAI Codex designed, implemented and independently checked the analysis. [Frozen plan](../../experiments/paired-buzz-clustering/plan.md), commit `f20a51a14d1abc4691cef3566f24a381b70731f4` · [aggregate results](../../experiments/paired-buzz-clustering/results.json). Follow-up to our four foraging forecasts [#3818](https://github.com/DenisSergeevitch/whales2human/pull/3818), but on different paired recordings; related [T-483](stroke-range.md), [T-3014](../current/pursuit-before-stroke-drop.md), [T-495](../current/stroke-high.md), [T-95](buzz-recency.md) and [T-1038](buzz-time-direction.md) used these same 2019 pairs. This is a distinct acoustic distinction: arrangement of positive minutes at controlled dose and recency, rather than a fresh buzz or another cutoff.

## What was predicted?

When A has two to four buzz-positive minutes in the latest six complete minutes, predict the log of one plus the number of tail strokes recorded during B's next minute. A consecutive pair of positive bins scores one on the adjacency cue, so a sequence with two neighboring positive bins has a larger adjacency score than two separated positive bins. Both sequences can have the same number of positive bins. The comparison already controls A's number of positive minutes, latest flag, time since latest positive, average lag of positive bins, both animals' preceding movement, depth, B's recent buzz history, and three exposure/history flags. A one-minute gap or longer between A completed marks and the decision is required. The hypothesis anticipated lower stroke effort following a clustered pattern if it indicated a stable prey patch. Shared prey, dive phase, exposure, movement and dose are strong rivals. B's stroke count is a measured minute total, not a timestamped turn or evidence of receipt.

## Scored result

Equal-receiver then equal-date means. Ridge fit on the other three pairs only; loss is MSE of log(1+fluken), lower is better. All four dates clear the stated coverage floor of ≥30 predictions and ≥10 each with zero or nonzero adjacency; both directions represented. The rows overlap, so 815 evaluations are not 815 independent encounters.

| Pair/date | Forecasts | Zero / nonzero | B own loss | Joint context | + A adjacency | Gain | Cue slope per adjacent pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241 Aug 29–30 | 395 | 85 / 310 | .154702 | .173262 | .173335 | −.042% | +.006888 |
| 244/245 Sep 2 | 141 | 35 / 106 | .168739 | .176990 | .176782 | +.117% | +.007413 |
| 255 Sep 12 | 121 | 13 / 108 | .116745 | .119313 | .120420 | −.928% | +.025987 |
| 259 Sep 16 | 158 | 20 / 138 | .115229 | .124684 | .124517 | +.134% | +.008981 |
| Equal-date mean | 815 | 153 / 662 | .138854 | .148563 | .148763 | −.135% | — |

The B-only last-count persistence benchmark was .167408. Of the 815 comparisons, 377 improved and 438 worsened (no ties at 1e-12). The largest incremental loss on a single case was .022024 transformed squared units (255b receiving). The gain on each date was tiny even on the two that improved; the intended ≥2% reduction, beating B-only, 3/4 positive dates, and 3/4 negative fitted slopes all fail. The four whole-date sign-flip tail is .625, descriptive only. Removing each date from the fixed held predictions gives three negative savings and one positive saving (−.000244, −.000337, +.000101, −.000324), also failing the desired rule. 

## Adversarial checks

In 499 conditional draws rotate adjacency within sender/direction, positive-minute dose and most recent positive age, retaining other predictors and fitted models. There are 719 of 815 rows in strata with varying adjacency; 246/499 rotations had error at most as low as the real pairing, giving corrected fraction **.494**. Mean shifted loss .148753. The shift does not guarantee exchangeability (serial correlation and prey/depth remain); there is no evidence for actual temporal arrangement carrying predictive value. Four reused dates cannot provide confirmatory uncertainty even with an exact one-sided sign test (best possible p=1/16).

| Guard | Forecasts | B-only loss | Context | + adjacency | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original flags without 257 repairs | 779 | .134351 | .139498 | .139738 | −.172% |
| Omit known affected windows | 715 | .130536 | .136115 | .136069 | +.033% |
| Chart-covered acoustic histories only (3 pairs) | 619 | .162442 | .179726 | .180176 | −.250% |
| Separate decisions ≥6 minutes apart | 194 | .142245 | .166353 | .168313 | −1.178% |
| Shift A clock −30 s | 816 | .154862 | .170376 | .170997 | −.364% |
| Shift A clock +30 s | 822 | .136944 | .146014 | .146192 | −.122% |

The minuscule +.033% on omission still loses to B-only, and slope is positive in all four folds. The repaired primary does not conceal a surviving forecast; it is consistent with all substantive guard failures. None reaches a 2% improvement. The contrary sign is **not** evidence for the opposite mechanism either; we did not fit/select a new hypothesis.

## Coverage, source and verification

8,774 potential B minute boundaries across the eight tags. All first-failure counts (gaps, masks, shallow, dose, etc.) and per-direction scores are in [results.json](../../experiments/paired-buzz-clustering/results.json). 815 scored. Respect finite mask and minute coverage; missing marks do not imply absence. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen et al. (2025), 3S-2019-OPS field and audit teams, [paper](https://doi.org/10.1016/j.marpolbul.2025.117742); [pinned Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata). Retain author minute clock, original mask, depth, strokes and marks. [T-2964](../../experiments/buzz-marks/README.md) detected missing whole dives; [T-3375](../../experiments/buzz-key/README.md) gave the compact chart reference and checked archive event times. Hash-verified index repairs exactly 140/117 flags on 244a/255b respectively, no new archive. The source schema was inspected before the frozen plan; scores computed afterwards, no parameter change. Separate dataset terms unclear, link only. Do not equate tags with verified nearby recipients: the two tags 244a and 245a were at times far apart during experimental exposures, [T-401](norway-pair-separation.md), and baseline separation unknown. No direct arrival, path, drift or receiver sound verified, and minutes cannot resolve within-minute behavior. Nominal A mark end at least 60 seconds before decision, not a proven acoustic-arrival bound. This is a conditional cross-tag forecast, not an experiment on hearing.

Independent check: use existing inert XDR reader from T-1038, direct integer millisecond lookup rather than primary row scan, independent CSV repair, independent feature calculation and augmented least-squares rather than normal equations. All 815 selected keys, features, cue values and outcomes agreed; 24 held-direction model losses and four cue slopes matched within 5e-8. Future-measurement mutation and target-count replacement at eight decision boundaries left each cue and all predictors unchanged. This establishes arithmetic reproducibility, not independent observation. No original data, positions, individual detailed rows or recordings published.

## Reproduce

From repository root, store original input outside checkout. The repair index is the existing repository file (pinned hash checked). Python 3.12; dependencies tested in requirements.txt.

```sh
D=$(mktemp -d)
curl -fL 'https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata' -o "$D/Supplementary_data.Rdata"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install -r experiments/paired-buzz-clustering/requirements.txt
"$D/env/bin/python" experiments/paired-buzz-clustering/score.py "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv > "$D/results.json"
"$D/env/bin/python" experiments/paired-buzz-clustering/check.py "$D/Supplementary_data.Rdata" experiments/buzz-key/reference.csv "$D/results.json"
```

Expect 815 forecasts and independent PASS; source SHA-256 verified before parsing. No manual matching.

**Next decisive test:** retire this exact rule. If new close, synchronized paired recordings become available, directly annotate confirmed acoustic arrivals, matched prey field and prior stroke timing, with sufficient independently recorded dates and both contiguity patterns even after matching dose/age. Do not retune these spent dates. No discovery or translation progress check changed.
