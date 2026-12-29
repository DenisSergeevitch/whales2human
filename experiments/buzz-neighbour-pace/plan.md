# Pre-Registered Plan: Neighbour Hunting Click Pace After Another Whale's Foraging Buzz (`buzz-neighbour-pace`)

- **Track:** `[NEW]` (`research/buzz-neighbour-pace`)
- **Owner:** `@hstlx` (with Gemini)
- **Date frozen:** 2026-12-29
- **Status:** Frozen before inspecting outcomes (Commit 1)

## Goal and Competing Explanations

When a sperm whale (caller $A$) produces a flagged foraging buzz on a four-hydrophone seafloor recorder, does a co-occurring hunting neighbour (recipient $B$, separated by $\ge 15^\circ$ in 3D direction) change its regular-click pace ($\ln \text{ICI}_B$) in the minute immediately following the buzz, beyond $B$'s own prior pace and shared recording context?

- **H1 (Acoustic eavesdropping / pace response):** Hearing $A$'s terminal buzz causes neighbour $B$ to shift its regular-click interval in minute $m+1$ relative to minute $m-1$ (either shortening ICI to intensify prey search, $\Delta \ln \text{ICI}_B < 0$, or lengthening ICI to pause/listen, $\Delta \ln \text{ICI}_B > 0$) beyond matched calm minutes and beyond $B$'s own prior pace.
- **H0 (Shared prey patch / dive-phase synchrony / no acute acoustic response):** Any apparent relationship between $A$'s buzz and $B$'s pace arises from shared habitat, dive phase, or recording-level context, so $B$'s pace change across the buzz ($m-1 \to m+1$) does not differ from matched calm minutes on the same recorders and does not exceed the pre-buzz placebo ($m-2 \to m-1$).

## Closest Study, Shared Encounters, and Progress Check

- **Closest merged study:** [T-4258 · Neighbours of a buzz](../../theories/failed/turn-to-hunter.md) (`#4258`, `@lemonleks`) tested whether co-occurring neighbours turn horizontally (`bearing`) toward a flagged buzz on the same ADEON/AEON seafloor archive (`SADEON`, `S-AEON`), finding no large prompt turn (`-4%`, 95% CI `-32%` to `+13%`) and explicitly noting that *"B may stay longer, dive as deep as A or begin to hunt."* Other related studies tested neighbour hunting pace after *codas* in the Gulf of Mexico ([T-4480](../../theories/failed/pace-after-a-call.md)), depth/movement after buzzes on Norwegian/Mediterranean tags ([T-2061](../../theories/failed/towards-buzz.md), [T-1655](../../theories/failed/buzz-next-move.md)), or regular-click pace copying without buzzes ([T-1171](../../theories/current/side-by-side.md), [T-2930](../../theories/failed/forward-pace.md), [T-3091](../../theories/failed/pace-change-warning.md)).
- **Shared encounters:** Reuses the committed T-2986 (`experiments/whale-minutes/`) and T-4066 (`experiments/whale-buzzes/buzzes.csv`) tables derived from `SADEON` and `S-AEON` (University of New Hampshire, JASCO Applied Sciences, NOAA NCEI); no raw audio is downloaded or redistributed.
- **Distinguishing observation:** Strictly causal minute-to-minute regular-click pace change ($\ln(\text{ICI}_{B, m+1}) - \ln(\text{ICI}_{B, m-1})$) adjusted for prior pace level and minute index, contrasted against matched calm pair-minutes on the same recorders and against the strictly pre-buzz placebo ($m-2 \to m-1$).
- **Progress bar check:** Because these recordings are reused seafloor arrays without independent recipient hearing verification, a positive result would record an exploratory/candidate listener-stage pattern (`found` only, leaving `assets/progress.json` unchanged until replicated on independent encounters with verified arrivals); a well-powered null rules out a uniform $\ge 5\%$ acute pace shift on these recorders.

## Data Sources and Exact Eligibility Rules

All inputs are committed inside this repository and verified by SHA-256 in `score.py` and `check.py`:
1. `experiments/whale-buzzes/buzzes.csv` (T-4066, `@lemonleks`; derived from `SADEON` and `S-AEON`).
2. `experiments/whale-minutes/days.csv` and per-recorder `recordings/*.csv.gz`, `whales/*.csv.gz`, `minutes/*.csv.gz` (T-2986, `@lemonleks`; derived from `SADEON` and `S-AEON`).

Exact screening rules (all constants frozen before scoring):
1. **Day and recording screen (T-2986 standard):**
   - Exclude recorder-days with `kind == "other"` in `days.csv`. (Sensitivity `S3` restricts to `kind == "sperm"` only.)
   - Exclude recordings with empty `fit` or `float(fit) < 70.0`.
   - **Independent cluster unit:** UTC calendar date `recording[:8]` (`YYYYMMDD`), which keeps co-located overlapping recorders (such as `BLE2018-384` and `BLE2019-705`, 281 m apart in autumn 2019) in the same split and bootstrap cluster.
2. **Track screen (T-2986 `paced` standard):**
   - Exclude Virginia Canyons double-click artifacts: `recorder in {"VAC2018-510", "VAC2019-510"}` with non-empty `interval` and `low` where `float(interval) >= 1.4` and `float(low) >= 0.9`.
   - Recipient track $B$ must pass the T-2986 `paced` screen: `steady >= 60` and `0.5 <= uneven < 10.0`.
   - Caller track $A$ must be a valid non-double-click track in `whales` with `A != B`.
3. **Flagged buzz selection (`buzzes.csv`):**
   - Require `both_say_buzz == "yes"` and non-empty `whale_number` (linking to caller $A$ in `whale-minutes`) on a recorder present in `experiments/whale-minutes/minutes/`.
   - Deduplicate multi-beam detections using connected components of `same_sound` (matching `experiments/whale-buzzes/check.py`); within each sound component, retain the row with highest `float(db_over_noise)` (tie-break: lexicographically smallest `buzz` ID).
   - Recording key: `buzz.split("_")[1]`. Buzz minute index: $m = \lfloor \text{float}(\text{second\_in\_recording}) / 60 \rfloor$.
   - Deduplicate multiple buzzes by the same caller $A$ in the same minute $m$ to one `(recorder, recording, A, B, m)` case (setting `firm = True` if any flagged buzz by $A$ in minute $m$ has `firm == "yes"`).
4. **Buzz pair-minute eligibility:**
   - Both $A$ and $B$ have rows in `minutes` at minute $m$ with non-empty `bearing` and `height`, and their 3D angular separation (exact `pairs.py` spherical formula) satisfies $\theta(A, B) \ge 15.0^\circ$.
   - Recipient $B$ has NO flagged buzz (`both_say_buzz == "yes"`, checked across all rows before beam deduplication) in minutes $\{m-1, m, m+1\}$ of that recording.
   - Recipient $B$ has valid positive `interval` in both minute $m-1$ (strictly before buzz onset $t_0 \ge 60m$) and minute $m+1$ (strictly after buzz onset $t_0 < 60(m+1)$).
5. **Matched calm pair-minute control:**
   - Drawn from the exact same set of recorders that contribute $\ge 1$ eligible buzz pair-minute (`active_recorders`), from recordings passing the same day/fit screen.
   - Minute $m$ is eligible for calm controls only if **no flagged buzz** (`both_say_buzz == "yes"`) occurs on any whale in that recording during minutes $\{m-1, m, m+1\}$.
   - Ordered pairs `(A, B)` must satisfy the identical track, `paced` ($B$), $\theta(A, B) \ge 15.0^\circ$, and valid `interval` at $m-1$ and $m+1$ requirements.

## Outcome, Baseline, Controls, and Decision Rule

- **Target variable:** $Y_i = \ln(\text{interval}_{B, m+1}) - \ln(\text{interval}_{B, m-1})$. Negative values mean $B$ clicks faster after minute $m$; positive values mean $B$ clicks slower.
- **Leave-One-UTC-Date-Out (LODO) baseline:** For each UTC date $d$, fit ordinary least squares $Y \sim 1 + \ln(\text{interval}_{B, m-1}) + m$ strictly on calm pair-minutes from all UTC dates $\neq d$. Score residuals $R_i = Y_i - \hat{Y}_{\text{base}}(i)$ on held-out date $d$ for both buzz and calm pair-minutes.
- **Primary estimands:**
  - **`P1` (Recorder-stratified LODO excess):** $\Delta_{\text{P1}} = \bar{R}_{\text{buzz}} - \sum_r w_r \bar{R}_{\text{calm}, r}$, where $w_r$ is the share of buzz pair-minutes on recorder $r$ (falling back to global $\bar{R}_{\text{calm}}$ if any recorder has 0 calm rows).
  - **`P2` (Equal-date-weighted within-date contrast):** Across all UTC dates $d$ containing $\ge 1$ buzz pair-minute and $\ge 1$ calm pair-minute, $D_d = \bar{R}_{\text{buzz}, d} - \bar{R}_{\text{calm}, d}$ and $\Delta_{\text{P2}} = \frac{1}{|D|} \sum_{d \in D} D_d$.
- **Uncertainty and hypothesis test (clustered by UTC date, seed `20261229`):**
  - 95% confidence intervals from `B = 4,000` cluster-bootstrap resamples of UTC dates.
  - Two-sided `p_signflip_P1` and `p_signflip_P2` from `B = 4,000` date-level Rademacher sign-flips (preserving all within-date, within-recording, and multi-neighbour correlation).
- **Pre-registered placebos and sensitivity checks:**
  - **`PL1` (Pre-buzz placebo):** Identical LODO estimator on $Y^{\text{pre}}_i = \ln(\text{interval}_{B, m-1}) - \ln(\text{interval}_{B, m-2})$ (strictly before buzz onset) for cases with valid `interval` at $m-2$.
  - **`PL2` (Rejected-candidate control):** Identical test on `buzzes.csv` rows where both readers answered `N` (`reader_one == "N"` and `reader_two == "N"`), with no flagged buzz in $\{m-1, m, m+1\}$.
  - **`S1` (Prior-step controlled):** Add $\ln(\text{interval}_{B, m-1}) - \ln(\text{interval}_{B, m-2})$ to the LODO baseline OLS.
  - **`S2` (Firm buzzes only):** Restrict to `firm == "yes"` (caller's regular clicks drop to $\le 25\%$ pace).
  - **`S3` (Strict `kind == "sperm"` days only):** Exclude empty-`kind` days.
  - **`S4` (Loud tracks only):** Restrict to $B$ with `loud >= 20` dB (T-2986 faint-whale bias guard).
  - **`S5` (Distance split):** Known 3D distance `metres <= 1000` m vs `> 1000` m.
  - **`S6` (Dominant-group sensitivity):** Leave-largest-date-out and leave-Blake-Escarpment-out (`not recorder.startswith("BLE")`).
- **Decision rule (frozen):**
  - **`SUPPORTED`:** $|\Delta_{\text{P1}}| \ge 0.03$ ($\approx 3\%$ pace shift), 95% UTC-date bootstrap CI for `P1` excludes 0, two-sided `p_signflip_P1 < 0.05`, $\Delta_{\text{P2}}$ has the same sign, leave-largest-date-out preserves the sign, AND $|\Delta_{\text{P1}}| > |\Delta_{\text{pre}}|$.
  - **`NOT_SUPPORTED`:** Fails `SUPPORTED` AND either the 95% CI for `P1` excludes $\pm 0.05$ (`max(|ci_lo|, |ci_hi|) < 0.05`) or planted-response calibration attains $\ge 80\%$ power at $|\delta| = 0.05$.
  - **`INCONCLUSIVE`:** Fails `SUPPORTED` and cannot exclude a $\pm 5\%$ pace shift.

## What Could This Study Detect?

Before scoring, we calibrate sensitivity on the exact calm/buzz date structure via a planted-response simulation (`M = 200` Monte Carlo draws, seed `20261229`, `B = 400` inner sign-flip/bootstrap draws per trial). In each draw, we sample synthetic buzz pair-minutes without replacement from calm pair-minutes on eligible dates matching the observed per-date buzz counts, inject known shifts $\delta \in \{0.00, -0.03, -0.05, -0.08, -0.10\}$ into $Y_i$ ($\approx 0\%$ to $-9.5\%$ ICI change), and run the full `P1` estimator and decision rule (reporting false-alarm rate at $\delta = 0$, detection power at each $\delta$, and any unsupported draws). Because `whale-minutes` aggregates clicks into 60-second bins and most pairs at Blake Escarpment are ~1–2 km apart, a null result here can only rule out a widespread $\ge 5\%$ minute-scale pace shift across these recorders; sub-second pauses, individual-specific reactions, or close-range ($< 500$ m) responses remain open.

## Verification Command

```sh
python3 -I experiments/buzz-neighbour-pace/score.py
python3 -I experiments/buzz-neighbour-pace/check.py
```

Both scripts use only the Python standard library, require no network access, verify input SHA-256 hashes, and `check.py` independently reconstructs all counts, residuals, CIs, p-values, placebos, sensitivities, and planted-power checks from scratch.
