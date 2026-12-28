# T-3526 · Reliable `S299R` regular click trains miss the threshold for an overall median-vs-opening ICI shift before the first sonar (`12` day-clusters, `15` whales)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging biosonar; zero listener or social-call claim; reused recordings)
- **PR:** [#3526](https://github.com/DenisSergeevitch/whales2human/pull/3526)
- **Frozen plan:** [`experiments/s299r-reliable-rc-ici-first-vs-med/plan.md`](../../experiments/s299r-reliable-rc-ici-first-vs-med/plan.md) (committed in `43fcce602` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-reliable-rc-ici-first-vs-med/score.py) · [`check.py`](../../experiments/s299r-reliable-rc-ici-first-vs-med/check.py) (pure Python stdlib, max diff `0.000e+00`)
- **Dataset:** Reused `S299R` (`s299r_supplement.csv`, deduplicated on `(ind, sfromtot)`, cut strictly before each whale's first active sonar `CAS`/`HPS`/`MPS`, with a priori reliability filter `ClickN >= 5` and `ClickN / duration <= 5.0/s` per Isojunno et al. 2021 §2.3/§3.1; credits Isojunno et al. 2021 / Sea Mammal Research Unit, St Andrews & FFI Norway).

## Plain-language summary

Across `12` recording-day clusters (`15` whales, `3,172` reliable regular click trains before the first active sonar) in `S299R`, does the train's median interval differ systematically from its opening interval (`ln(ICI_med / ICI_first)`)? **The planned test did not pass (`NOT_SUPPORTED`).** Overall `P1` is `-0.0449` (exact two-sided `p_day = 0.2773`, `4/12` day-clusters positive, 95% CI `[-0.1126, +0.0092]`), and all three robustness guards also miss `p < 0.01` (`G2` deep `>= 200 m`: `-0.1093`, `p = 0.0610`; `G3` strictly before first `NS` ship approach: `-0.0389`, `p = 0.3018`; `G4` `T-316` cut `ClickN > 5`: `-0.0471`, `p = 0.2578`). Because the `95%` interval spans `-0.1126` to `+0.0092`, this null does not rule out a modest baseline shift.

In the pre-registered `nextLabel` contrast (`G1`: rows with `nextLabel == "BUZZ"` minus rows with `nextLabel == "RC"`, `3,101` trains across `12` day-clusters), `ln(ICI_med / ICI_first)` is more negative when the next labeled event is `BUZZ` (**`-0.1911`**, exact `p_day = 0.0024`, `1/12` positive / `11/12` negative, 95% CI `[-0.2877, -0.0978]`). Note that `nextLabel` is distinct from the recorded train-ending note (`9` of the `921` rows with `nextLabel == "BUZZ"` have a pause ending, e.g., `sw16_130a` at `16370.79 s` with a `12.08 s` pause), and comparing `ICI_med` to `ICI_first` by `nextLabel` cannot by itself establish a click-by-click acceleration trajectory or prey-approach mechanism.

## Observed results vs. pre-registered guards

| Spec | Day-clusters | Whales | Trains | `mean_d` | Exact `p_day` | Pos days | 95% day-boot CI |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (all reliable `RC`, before first sonar)** | 12 | 15 | 3,172 | `-0.0449` | `0.2773` | `4/12` | `[-0.1126, +0.0092]` |
| **`G1` (contrast: `nextLabel == "BUZZ"` minus `nextLabel == "RC"`)** | 12 | 15 | 3,101 | `-0.1911` | `0.0024` | `1/12` | `[-0.2877, -0.0978]` |
| **`G2` (deep `depth_first >= 200 m`)** | 12 | 14 | 2,017 | `-0.1093` | `0.0610` | `3/12` | `[-0.2097, -0.0157]` |
| **`G3` (strictly before first `NS` approach)** | 12 | 15 | 2,328 | `-0.0389` | `0.3018` | `6/12` | `[-0.1107, +0.0138]` |
| **`G4` (`T-316` cut `ClickN > 5`)** | 12 | 15 | 3,152 | `-0.0471` | `0.2578` | `4/12` | `[-0.1190, +0.0087]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** `S299R` provides only `12` independent recording-day clusters (`15` whales), leaving small baseline shifts (`[-0.11, +0.01]`) unresolved; `ln(ICI_med / ICI_first)` compares only two summary intervals rather than a full click-by-click trajectory; and `G1` groups rows by `nextLabel` rather than recorded train endings (`9/921` `nextLabel == "BUZZ"` rows end in a pause).
- **Next decisive test:** On a larger multi-region DTAG dataset with full click-by-click timestamps and explicit train-ending annotations, test click-by-click interval trajectories separately by verified train ending while controlling for vertical speed and prior pause length.

## Reproduction

```bash
python3 -I experiments/s299r-reliable-rc-ici-first-vs-med/score.py --self-test
python3 -I experiments/s299r-reliable-rc-ici-first-vs-med/score.py --data-dir "$D" --json-out "$D/t3526.json"
python3 -I experiments/s299r-reliable-rc-ici-first-vs-med/check.py --data-dir "$D" --score-json "$D/t3526.json"
```
