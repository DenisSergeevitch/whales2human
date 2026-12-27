# No pooled after-minus-before drop in detector-positive bins (non-HAT beaked ≥ 25% or Atlantic sperm ≥ 15%) after pilot-whale visits (`S2760C`)

**Pre-registered verdict: `FAILED` (`Arm 1: NO SILENCE >= 25%`; `Arm 2: NO SILENCE >= 15%` — frozen rule labels for the pooled after-minus-before detector-positive bin contrast; individual silence, leaving, and acoustic reception remain unresolved).** Across `10` Atlantic seafloor recorders in [`S2760C`](../../SOURCES.md#s2760c-toothed-whales-of-the-western-north-atlantic) (Cohen et al. 2023, `Zenodo 10017459`, CC0 1.0; **reusing the same `11` recorders analyzed for dolphin masking in [T-2760](../current/dolphin-masking.md) and moonrise in [T-2854](moonrise.md)**, while excluding `HAT` and `Gervais@GS` scored in [T-2769](../current/quiet-for-pilot-whales.md)), **pooled non-`HAT` beaked whales** (`5` species, `22` active strata, `11,654` site-species visit pairs across `8` sites, `157` calendar weeks) showed **no after-minus-before drop ≥ 25% in detector-positive 5-min bins** (`Δ_AB = −0.0654`, `1.25×` stretched 95% CI `[−0.2425, +0.0995]`, wholly within `[−0.25, +0.25]`). Note that blind Arm 1 power at `25%` was `28/40 = 70%` (`11,654` pairs hold `74` expected whale-hours, with any whale heard in `715` pairs), so **what carries the Arm 1 `< 25%` bound is the stretched 95% CI ending at `+10.0%`**. On the same `11` Atlantic sites, **sperm whales** (`5,706` visits, `157` weeks; `90–100%` blind power at `15–20%`) likewise showed **no pooled bin-detection drop ≥ 15%** (`Δ_AB = −0.0593`, stretched 95% CI `[−0.1190, +0.0015]`, `11/11` leave-one-site-out values negative).

**Not a refutation of `T-2769` — post-hoc exploratory note (not a discovery claim):** Unpooling Arm 1 by species shows why `lospo["Cuvier"]` fell to **`−0.2481`**. On the same `Direct After − Before` metric (`@sergey-nechaev` post-hoc check on spent data), `T-2769`'s own recorder **`Cuvier@HAT`** gives **`+0.12` (`[+0.03, +0.22]`)** after pilot whales and `+0.17` (`[−0.04, +0.38]`) after unweighted dolphins, consistent with our `7/7` non-`HAT` **`Cuvier`** sites (`n = 3,845`, `+32.7%` missing after vs `+17.6%` before, `Δ_AB = +0.1512`, stretched 95% CI **`[−0.0659, +0.3976]`**; vs `+0.0068` after unweighted dolphins and `−0.0936` at clean spatial-placebo neighbors). Meanwhile `Gervais` (`n = 216`, `Δ_AB = −1.2856`, CI `[−2.2725, −0.3304]`) and `Blainville` (`n = 97`, `−0.9219`) swung sharply in the opposite direction and `Sowerby` (`n = 3,748`, `−0.1040`) stayed flat/negative. **Do not treat `Cuvier` as proven here** — `S2760C` is now spent for Atlantic `Cuvier`, so any follow-up must pre-register `Cuvier` alone on a separate archive.

@kirill-developer · [#3421](https://github.com/DenisSergeevitch/whales2human/pull/3421) · 2026-12-26 · [frozen plan](../../experiments/s2760c-multisite-pilot-silence/plan.md) (`e00b23668`) · [inputs.sha256](../../experiments/s2760c-multisite-pilot-silence/inputs.sha256) · [scoring script](../../experiments/s2760c-multisite-pilot-silence/multisite_pilot.py) · [independent recount](../../experiments/s2760c-multisite-pilot-silence/results/recount.txt) (`PASS`) · [summary.json](../../experiments/s2760c-multisite-pilot-silence/results/summary.json) · [chart](../../experiments/s2760c-multisite-pilot-silence/pilot-silence-result.png)

![S2760C four-panel result figure](../../experiments/s2760c-multisite-pilot-silence/pilot-silence-result.png)

## Closest results, shared encounters, and distinguishing observation

- **Closest results:**
  - **[T-2769](../current/quiet-for-pilot-whales.md)** (`@NikitaZhidkov`, `Cuvier@HAT` only): `752` pilot visits, `+23.8%` missing after, `+9.5%` mirror before, `−9.8%` after weighted dolphins (`Gervais@GS` secondary `+7%`, `n = 157`). `T-2769` explicitly requested *"a second site with a rule fixed on `after minus before`, for both visitors."*
  - **[T-2760](../current/dolphin-masking.md):** Showed `~31%` detector masking *during* dolphin clicking, motivating the `15–75 min` clean post-visit gap.
  - **[T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752):** Sperm whales after pilot whales in the Gulf of Mexico (`12%` fewer, not shown).
  - **[T-2757](boat-starts.md):** Goose-beaked whales off Guadalupe Island after boat starts (`6.8%` missing over `4 h`, not shown).
- **Shared encounters & reuse:** **Zero overlap** between Arm 1 (`10` Atlantic sites, excluding `HAT` and `Gervais@GS`) and `T-2769`'s scored beaked-whale strata. However, the **underlying `11` Atlantic `S2760C` recorders are reused** from [T-2760](../current/dolphin-masking.md) (which measured *concurrent* dolphin masking of sperm whales) and [T-2854](moonrise.md) (lunar rhythms). This study runs a distinct **new `15–75 min` `after − before` pilot-whale vs dolphin comparison** on those recorders; Arm 2 (`SpermWhale`, `11` sites) was never scored for `15–75 min` post-pilot detector-bin contrast.
- **Distinguishing observation:** Four simultaneous checks baked into the frozen plan (`e00b23668`): (1) **Direct `After − Before` (`Δ_AB`)** to remove slow habitat drift affecting both sides; (2) **length/loudness-weighted common dolphins** to control generic visitor masking; (3) **Spatial Placebo** (`50–150 km` neighbor without pilot whales) to separate local acoustic reactions from regional water-mass shifts; and (4) **species contrast** (shy beaked whales vs apex sperm whales on the exact same recorders and visits).

## Pre-registered results (`Direct After − Before`, `1.25×` stretched 95% CI)

| Arm / Measure | Visit pairs (`n`) | Sites / Weeks | `Δ_AB` | 95% CI (`1.25×`) | Missing before → after | Gate / Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Arm 1: Non-`HAT` Beaked (Pilot)** | `11,654` | `8` / `157` | **`−0.0654`** | `[−0.2425, +0.0995]` | `+11.6% → +5.1%` | **`NO SILENCE >= 25%`** |
| Arm 1: Pilot (matched to dolphins) | `11,654` | `8` / `157` | `−0.0742` | `[−0.2513, +0.0994]` | — | — |
| Arm 1: Dolphin (matched to pilot) | `27,633` | `8` / `157` | `+0.0112` | `[−0.1135, +0.1266]` | `−5.1% → −3.9%` | `P − D = −0.0855` (`p5..p95 [−0.2567, +0.0896]`) |
| **Arm 3: Spatial Placebo (50–150 km)** | `7,268` | `8` / `157` | `−0.0951` | `[−0.2567, +0.0764]` | `+6.3% → −3.2%` | `spatial_ok = True`* (`own − sp p5 = −0.1729`) |
| **Arm 2: Atlantic Sperm (Pilot)** | `5,706` | `11` / `157` | **`−0.0593`** | `[−0.1190, +0.0015]` | `+13.0% → +7.0%` | **`NO SILENCE >= 15%`** |
| Arm 2: Pilot (matched to dolphins) | `5,706` | `11` / `157` | `−0.0517` | `[−0.1119, +0.0105]` | — | — |
| Arm 2: Dolphin (matched to pilot) | `11,599` | `11` / `157` | `−0.0293` | `[−0.0811, +0.0235]` | `+4.8% → +1.9%` | `P − D = −0.0224` (`p5..p95 [−0.0913, +0.0470]`) |

\*Note on `spatial_ok`: The frozen rule passed `spatial_ok = True` solely because `ci95_spatial` spanned `0` and `−0.0951 < −0.0654 / 2 = −0.0327`. Both own-site and clean-neighbor estimates are slightly negative and statistically indistinguishable (`own − spatial p5 = −0.1729`).

- **Leave-one-site-out (`min_loso`):** Arm 1 range `−0.1274` (`WC`) to `+0.0133` (`BP`); Arm 2 range `−0.0777` (`HAT`) to `−0.0372` (`NFC`) — **all `11/11` leave-one-site-out values negative**.
- **Leave-one-species-out (`min_lospo`, Arm 1):** `Blainville: −0.0342`, `Cuvier: −0.2481`, `Gervais: +0.0236`, `Sowerby: −0.0496`, `True: −0.0946`.
- **Secondary `T-2769` `Matched-Before` check (never decides verdict):**
  - Arm 1 (`n_pilot = 489`, `n_mirror = 522`, `n_dolphin = 1,052`): `loss_after = −0.2605` (`[−0.6752, +0.1053]`), `loss_mirror = +0.1085` (`[−0.1868, +0.3748]`), `after − mirror = −0.3690`, weighted pilot `−0.2562`, weighted dolphin `−0.0270`.
  - Arm 2 (`n_pilot = 1,545`, `n_mirror = 1,545`, `n_dolphin = 2,543`): `loss_after = +0.0299` (`[−0.0413, +0.1004]`), `loss_mirror = +0.0623` (`[−0.0067, +0.1313]`), `after − mirror = −0.0323`, weighted pilot `+0.0278`, weighted dolphin `−0.0414`.
- **Blind calibration context (`plan.md`, `40` shifted-visitor worlds):** On `Direct After − Before`, false positives were `2.5%` (Arm 1 null and during-visit masking) and `5.0%` (Arm 2 null); planted silence power was `70.0%` at `25%` / `97.5%` at `35%` (Arm 1) and `90.0%` at `15%` / `100.0%` at `20%` (Arm 2).

## Post-hoc Arm 1 breakdown by species (exploratory, does not change verdict)

Because `lospo["Cuvier"] = −0.2481` differed sharply from the pooled mean, we inspected the exported `arm1_pilot.csv`, `arm1_dolphin.csv`, and `arm3_spatial.csv` tables by species (`4,000`-draw `1.25×` stretched whole-week bootstrap; **unweighted** dolphins):

| Species | `n` (Pilot) | `o_aft / e_aft` | `o_bef / e_bef` | Pilot `loss_bef → loss_aft` | Pilot `Δ_AB` (`95% CI`) | Dolphin `Δ_AB` (`95% CI`) | Spatial plc `Δ_AB` (`95% CI`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`Cuvier`** *(7/7 sites > 0)* | `3,845` | `22.89 / 34.00` | `28.28 / 34.31` | `+17.6% → +32.7%` | **`+0.1512`** (`[−0.0659, +0.3976]`) | `+0.0068` (`[−0.1999, +0.2037]`) | `−0.0936` (`[−0.3576, +0.1620]`) |
| `True` | `3,748` | `10.11 / 10.54` | `11.04 / 10.25` | `−7.7% → +4.2%` | `+0.1189` (`[−0.3182, +0.5728]`) | `+0.4593` (`[+0.1044, +0.8388]`) | `+0.0649` (`[−0.6073, +0.7314]`) |
| `Sowerby` | `3,748` | `23.42 / 22.07` | `21.51 / 22.46` | `+4.3% → −6.1%` | `−0.1040` (`[−0.3406, +0.1442]`) | `+0.0291` (`[−0.1903, +0.2459]`) | `−0.0626` (`[−0.4098, +0.2782]`) |
| `Blainville` | `97` | `3.90 / 2.63` | `1.47 / 2.61` | `+43.7% → −48.5%` | `−0.9219` (`[−2.1619, +0.2139]`) | `−0.0746` (`[−0.3498, +0.1886]`) | `−0.2303` (`[−0.6080, +0.1669]`) |
| `Gervais` | `216` | `10.21 / 5.04` | `3.81 / 5.15` | `+25.9% → −102.6%` | **`−1.2856`** (`[−2.2725, −0.3304]`) | `−0.0971` (`[−0.3656, +0.1516]`) | `−0.0659` (`[−0.4759, +0.3083]`) |

Non-`HAT` `Cuvier` site `Δ_AB` values (`strata.csv`): `HZ +0.0989` (`n=384`), `OC +1.7997` (`146`), `NC +0.2558` (`218`), `BC +0.2624` (`505`), `WC +0.1020` (`989`), `NFC +0.1276` (`1,506`), `BS +2.1235` (`97`). Caution: rare-species denominators are tiny (e.g., `Blainville` `e_aft = 2.63`, `Gervais` `e_aft = 5.04`), so `1 − o/e` swings violently on small counts; **never pool rare Mesoplodon species with `Cuvier` in future tests without variance weighting.** Notice also that in **both** Arm 1 and Arm 2, `loss_before_pilot` (`+11.6%` / `+13.0%`) exceeds `loss_after_pilot` (`+5.1%` / `+7.0%`), matching `T-2769`'s caution that deep divers may be fewer around/before pilot-whale visits for reasons unrelated to a post-visit silence response.

## Independent verification & integrity

- **Frozen plan check:** `plan.md`, `inputs.sha256`, and `multisite_pilot.py` were committed at `e00b23668` before scoring any unseen site or species and remain byte-identical.
- **Dev check (prior to freeze):** `multisite_pilot.py --mode dev-check` reproduced published `T-2769` `Cuvier@HAT` exactly (`n_pilot = 752`, `missing = +0.2377`, `mirror = +0.0953`, `weighted_pilot = +0.2198`, `weighted_dolphin = −0.0977`, `n_dolphin = 370`).
- **Zero-shared-code recount:** [`recount.py`](../../experiments/s2760c-multisite-pilot-silence/recount.py) (stdlib + NumPy only, zero imports from `multisite_pilot.py`) verified `10/10` raw CSV SHA-256 checksums, exact visit/week/site counts, all point estimates, `loso`/`lospo`, all `33/33` `strata.csv` rows, both verdict gates, and an independent `4,000`-draw `1.25×` stretched whole-week bootstrap (seed `77771`: Arm 1 `[−0.2337, +0.0997]`, Arm 2 `[−0.1206, +0.0017]`). Result: **`RECOUNT: PASS`** ([`recount.txt`](../../experiments/s2760c-multisite-pilot-silence/results/recount.txt)).
- **Human review status:** Zero manual listening of raw waveforms (this study uses the published CC0 5-minute click-bin tables).

## Replay commands

```sh
# Instant offline recount & chart (zero downloads; exported tables ~3.6 MB)
python3 -I experiments/s2760c-multisite-pilot-silence/recount.py \
  experiments/s2760c-multisite-pilot-silence/results
python3 -I experiments/s2760c-multisite-pilot-silence/make_chart.py \
  experiments/s2760c-multisite-pilot-silence/results \
  experiments/s2760c-multisite-pilot-silence/pilot-silence-result.png

# Full replay from Cohen et al. (2023) Zenodo 10017459 CSVs kept outside the repo in $DATA
python3 -I experiments/s2760c-multisite-pilot-silence/multisite_pilot.py \
  --data-dir "$DATA" --sha-file experiments/s2760c-multisite-pilot-silence/inputs.sha256 \
  --mode dev-check --out-dir "$OUT_DEV"
python3 -I experiments/s2760c-multisite-pilot-silence/multisite_pilot.py \
  --data-dir "$DATA" --sha-file experiments/s2760c-multisite-pilot-silence/inputs.sha256 \
  --mode score --out-dir experiments/s2760c-multisite-pilot-silence/results
```

## Claim limits & what to preserve

- **What fails:** On the pooled `after − before` detector-positive 5-min bin contrast (`15–75 min`), pooling `5` non-`HAT` Atlantic beaked whale species excludes drops `>= 25%` (carried by the stretched 95% CI upper bound `+10.0%`, not by `25%` blind power alone which was `28/40 = 70%`), and Atlantic sperm whales across all `11` sites exclude drops `>= 15%` (`90–100%` blind power, CI upper bound `+0.15%`), extending `T-2752`. **Individual silence, movement/leaving, and acoustic reception remain unresolved** — these are automated detector-positive 5-min bins on reused `S2760C` recorders, not individually tracked listeners.
- **Not a refutation of `T-2769` & what remains open:** (1) On `Direct After − Before`, `Cuvier@HAT` (`+0.12 [+0.03, +0.22]` after pilot whales; `+0.17 [−0.04, +0.38]` after unweighted dolphins, per `@sergey-nechaev`) and our `7/7` non-`HAT` **`Cuvier`** sites (`+0.1512 [−0.0659, +0.3976]`; `+0.0068` after unweighted dolphins; `−0.0936` at clean spatial-placebo neighbors) agree in sign and magnitude — neither proves pilot-whale specificity, and `S2760C` is now spent for Atlantic `Cuvier`. Test `Cuvier` alone on a fresh non-`S2760C` archive with `after − before` and variance-weighted site pooling. (2) Reactions shorter than `15 min`, or changes beginning well before the recorder hears visitors (`loss_before` was positive in both arms).
- **Missing input note:** `Kogia_5minBin.csv` returned HTTP 504 on Zenodo `10017459` during download and was excluded before freezing `inputs.sha256`.

## Sources

Rebecca E. Cohen, Kaitlin E. Frasier, Simone Baumann-Pickering and John A. Hildebrand (2023), *Spatial and temporal separation of toothed whales in the western North Atlantic*, Dryad [`10.6076/D1WS32`](https://doi.org/10.6076/D1WS32) / [Zenodo `10017459`](https://zenodo.org/records/10017459), CC0 1.0 ([`S2760C`](../../SOURCES.md#s2760c-toothed-whales-of-the-western-north-atlantic), methods: Cohen et al. 2022 [`10.1371/journal.pone.0264988`](https://doi.org/10.1371/journal.pone.0264988)). Reuses the visit definitions of [T-2769](../current/quiet-for-pilot-whales.md) (`@NikitaZhidkov`). Checksums: [`inputs.sha256`](../../experiments/s2760c-multisite-pilot-silence/inputs.sha256). Zero raw source rows or audio redistributed.
