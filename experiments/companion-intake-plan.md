# Frozen plan: Same caller, different companion — intake gate and two-recipient crossover protocol

**Status:** Frozen prior to scoring any real coda-form vs companion association. Real acoustic form distances remain strictly blind and unscored in this PR.

**Prior examination disclosure:** Before freezing this plan, we inspected the repository's merged and open PRs (`#1`–`#126` and live titles through `#154`), `S01` (`DominicaCodas.csv`, keys 1–4930), `S82R` (`Results.xlsx`, `allcodas` sheet recording IDs), and published arrival-gap tables from `F01`, `#43`, and `#68`. We ran a blind support and synthetic-form power audit on the `S01` + `S82R` join (using synthetic random forms only; never computing real coda-form distances against real companion sets). This PR publishes that blind intake audit and freezes the downstream scoring rules before any expanded archive is opened.

## 1. Scientific question and two-stage design

### Stage A — Retrospective companion-variation screen (intake gate)
- **Acoustic distinction:** Within-group coda timing vector (date means of log duration and click-count-normalized inter-click intervals) for a **fixed attributed caller `A`, fixed coda type, and fixed click count**.
- **Predictor:** Pairwise Jaccard overlap of same-recording co-caller sets (other attributed same-unit callers in the same `REC` on the same date) across dates.
- **Expected direction:** Negative correlation between pairwise companion overlap and pairwise coda-form RMS distance after residualizing both vectors on `1` and `log(1 + |days apart|)` within each `(caller, unit, coda type, click count)` group (equal group weights).
- **Unit of comparison:** Recording date (`Date` counted once across recordings), with synchronized whole-date shuffles within year and eligible caller/type roster.
- **Strongest competing explanations:** (1) Temporal drift in coda form over days/weeks (companion overlap decays with days apart); (2) Incomplete companion rosters (unlisted bystanders); (3) Vocal convergence toward a companion's own tempo rather than addressee-specific modulation; (4) Recording-effort or prior-type confounding.
- **Eligibility & exclusions:** Keys `1–4930` (2005–2012) in `S01` joined 1-to-1 with `S82R` `allcodas` on `codaNUM2018`, verifying `Date`, `Unit`, `IDN`, `nClicks`, and `ICI1`. Exclude anonymous (`0`), `9999`, multi-unit/ambiguous IDs, both sides of exact same-day cross-ID gap duplicates (`nClicks ≥ 4`), noise labels, and `nClicks > 10`. Require ≥1 other attributed same-unit caller in the same `REC` on that date, ≥3 qualifying calls per `(caller, unit, type, clicks, date)`, and ≥4 dates per group where companion sets actually vary within year.
- **Hard stop / abstention gate (must pass before unblinding real form distances):**
  1. At least **20 distinct informative whole-date permutations** (synchronized within year and exact eligible caller/type roster) so a one-sided `p ≤ 0.05` permutation test is mathematically possible.
  2. At least **50% simulated detection power** at a `1 SD` companion effect under both complete (`100%`) and incomplete (`70%`) companion-listing scenarios, with 30-day temporal drift controlled (`≤ 6%` null false-positive rate).
  - If either gate fails, **stop, publish the coverage gap, and leave real form-vs-companion distances unscored**.

### Stage B — Decisive two-recipient (`P` vs `Q`) addressee crossover (requires new synchronized archive)
- **Acoustic distinction:** Caller `A`'s `P`-like versus `Q`-like coda form learned strictly on separate training dates.
- **Prediction time:** Latest plausible direct-path arrival of the discriminating click at either independently identified exposed recipient (`P` or `Q`).
- **Recipient & behavior:** Independent vocal onset of `P` and `Q` within a `2 s` horizon with verified continuous acoustic coverage.
- **Fair forecast & baseline:** Out-of-date split; equal-date Brier loss against prior pace, recency, motion, range, received level, background noise, and shared activity.
- **Abstention & physical validity gate:** Abstain if a response is already underway before prediction time, an earlier entry occurs during the cue, arrival order is ambiguous, or the emission pair fails the geometry-free arrival-gap separation floor (`D ≥ c_min * max(0, max(g) - min(g) - 2ε) / 2`) or `#43`-class cross-sensor direct-path rejection test (`span > L / c_min + slack`).
- **Success & falsification criterion:** Positive Brier gain for `P` after `P`-like calls **and** `Q` after `Q`-like calls, surviving every leave-one-date-out deletion and beating `95%` of matched within-bout swaps. Any pre-cue effect, uncertain arrival order, viable one-source echo, unassigned source, or single-date dependence falsifies or blocks a recipient claim.

## 2. Physical arrival-gap separation floor check (included tool)
- Freeze three published `S09` fixtures (`#68` Dec 29 pooled A–D, `#68` preceding-N assignment, `F01` Jan 2 A/B/D) and the `#43` `S06` file 005 negative control (`59.6667 ms` across `≤80 m`, exceeding `58.143 ms` at `1,400 m/s` + `1 ms` slack).
- Enumerate all 16 observed current/preceding per-buoy cycle assignments and all 81 nominal ±1-cycle choices; report the **minimum** conditional separation floor (`205.051 m` for `#68`) and whether uniform-sign reply orders survive. Any accepted `#43` fixture falsifies the physical gate.
