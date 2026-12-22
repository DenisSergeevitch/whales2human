# Plan: does a tag wearer join another whale's coda selectively when its opening rhythm matches?

Frozen before downloading or inspecting any input table or computing any statistic for this question. Branch commit 1. Parent track: [T02 shared rhythm](../theories/current/shared-rhythm.md). Related open/merged work: [T-737 wearer joining](../theories/current/wearer-join.md), [T-737 May 2018 holdout](../theories/current/may-wearer-join.md), [T-548 other-voice joining](../theories/current/join-cycle.md), [T-1099 last round](../theories/failed/last-round.md), [T-959 matched replies](../theories/failed/matched-wearer.md), and [Schulz et al. (2008)](../SOURCES.md#s131s-coda-matching-study).

**Status label:** **exploratory** on reused Dominica tag recordings. Both S19A (2014–2016) and S04 (May 2018) were previously scored for the overall wearer-joining timing excess in T-737 and T-1099. Neither cohort has been downloaded or examined here for opening-interval matching during joining; all rules, thresholds, controls, and verdicts are fixed before reading a single input row.

## 1. Question and competing explanations

On Dominica tag recordings, a tag wearer starts a coda within 1 s after another annotated voice begins a coda about 2.5× as often as its own calling cycle predicts on S19A (T-737: 262 of 959 starts) and 2.1× on May 2018 S04 tags (T-737 holdout: 53 of 248 starts, concentrated after 0.2 s). T-1099 showed that this joining excess survives knowing the preceding rounds of calling, while leaving open what drives it. Separately, Schulz et al. (2008) reported that overlapping codas match in type above chance, and T-548 explicitly flagged testing whether a joiner's coda matches the joined coda.

When another voice starts a coda $C_A$ at $t_{A,1}$ during the tag wearer's silence after its own previous coda $W$ (which ended at $E$ and opened with first inter-click interval $g_1(W) > 0$), $C_A$'s first click carries **no** rhythm or coda-type information. Its first inter-click interval $g_1(C_A) = t_{A,2} - t_{A,1}$ becomes observable at the wearer's tag only when click 2 arrives at $t_{A,2}$.

This separates three competing explanations:

- **$H_{\text{gate}}$ (acoustic opening-gated joining):** After hearing click 2 of $C_A$, the wearer joins more readily when $C_A$'s opening interval matches its own recent coda $W$ ($|\log(g_1(C_A) / g_1(W))| \le \log(1.25)$) than when it mismatches, beyond the wearer's own calling cycle, cue onset age, main effects of both opening durations, and recent activity. **Predictions:**
  1. Positive post-click-2 match effect ($\beta_{\text{match\_post}} > 0$), beating within-tag permutation of $W$'s opening and improving held-out partial log-likelihood on unseen dates.
  2. **Causal timing asymmetry:** Because $g_1(C_A)$ has not yet occurred before $t_{A,2}$, the post-click-2 match effect must exceed the non-causal pre-click-2 oracle effect ($\beta_{\text{match\_post}} > \beta_{\text{match\_pre}}$, with $\beta_{\text{match\_pre}}$ near zero).
  3. Beats matching $C_A$ against an older wearer coda $W_{\text{old}}$ ended $\ge 60\text{ s}$ earlier, and transfers with the same sign to May 2018 (S04).
- **$H_{\text{shared}}$ (shared bout repertoire / pre-committed chorusing):** Both whales already share a coda type during chorus bouts (e.g., `1+1+3` exchanges) and co-start without reading $C_A$'s opening interval. **Predictions:** Any raw advantage for matching pairs is already present **before click 2 arrives** ($\beta_{\text{match\_pre}} \approx \beta_{\text{match\_post}} > 0$), collapses under `tag × cluster` strata or within-tag permutation, or is matched by the $\ge 60\text{ s}$ older-coda placebo $W_{\text{old}}$.
- **$H_{\text{blind}}$ (opening-blind joining):** The wearer's joining hazard does not depend on whether $C_A$'s opening matches $W$ ($\beta_{\text{match\_post}} \approx 0$ after controlling for onset age and main effects of $g_1(C_A)$ and $g_1(W)$).

## 2. Data audit and recording split

All external inputs stay outside the checkout and are verified by SHA-256 against `experiments/join-opening-match.sha256` before reading.

| View / Archive | Source ID | Files & Release | Dates & Encounters | Role in Split | Known Overlaps & Limits |
| --- | --- | --- | --- | --- | --- |
| Dominica date key | [S01](../SOURCES.md#s01-dominica-dialogues) | `S01/DominicaCodas.csv` (`7228c8e`, SHA-256 `53dd44fb…6b45`) | 2005–2016 (`Date` joined via `codaNUM2018` only) | Date key only (never scored) | Supplies modal tag dates for S19A and validates DOY convention for S04. |
| Dominica retagged 2014–2016 | [S19A](../SOURCES.md#s19a-retagged-deployment) | `S19A/dswp-2014-2016-retagged-maor-2025.csv` (`aab40e2`, SHA-256 `17b37605…9856`) | 14 dates, 20 focal-labelled tags (`sw133b` unlabelled; duplicate screen uses all 23 tags) | **Primary (development)**, leave-one-date-out | Overlaps S01 dialogues on 7 development dates + 6 spent F04 dates + `sw103a`. Five whales wore tags on multiple dates (`IDN`: FORK 5151 on 078a/085a/090b; TBB 5759 on 091a/097a/119b; SOPH 5979 on 100b/114a; LAIUS 5981 on 100a/134a; JOCASTA 5987 on 114b/133a; `sw103a` is UNID). Leave-one-wearer-IDN-out reported alongside leave-one-date-out. Reused from T-737, T-465, T-548, T-929, T-959, T-1099. |
| May 2018 tags | [S04](../SOURCES.md#s04-may-recordings) | 27 launch `.xls` sheets (`inputs.sha256`) + 3 screen-only `.xls` sheets (`sw140b_Coda_19/21/26`, `sensor-shape.sha256`) | 2 dates: 2018-05-20 (`sw140a`, `sw140b`) and 2018-05-23 (`sw143a`); 19 focal-labelled clips scored | **Frozen secondary transfer**, scored once | Separate year, deployments and annotation team from S19A, same Dominica population (wearer identities vs 2014–2016 not verified). 3 overlapping `sw140b` views (`19, 21, 26`) are read strictly for cross-view duplicate flagging and never scored (T-516/T-738 rule). Reused from T-516, T-737 holdout, T-738, T-929, T-959, T-1099. |

All simultaneous views of a recording date stay in the same fold. No threshold, covariate, or model choice is tuned on S04; the exact frozen specification from S19A is applied to S04 once.

## 3. Acoustic validation and clock bounds

- **Putative sender A:** Annotated non-wearer row (`Focal = 0`) on the wearer's tag. Local role labels are not identified individuals and may pool animals or include mislabelled wearer codas. Pre-registered sensitivities test (i) dropping cue rows sharing any click within 1 ms of any wearer click, and (ii) requiring median coda IPI to differ from the wearer's tag median by $> 0.10\text{ ms}$.
- **Measured recipient B:** Annotated tag wearer (`Focal = 1`). Suspected tag-release times from `experiments/dive.py` (with 30 s safety margin) are tested in a pre-registered sensitivity.
- **Clock and causality:** All timestamps are arrival times at the wearer's tag hydrophone. Assuming direct propagation paths and no missed earlier clicks, click 1 of $C_A$ reaches the tag at $t_{A,1}$ and click 2 reaches the tag at $t_{A,2} = t_{A,1} + g_1(C_A)$. Because the tag rides on the recipient whale, travel time has already elapsed by arrival at the tag; therefore $t_{A,2}$ is the earliest instant at which $g_1(C_A)$ is physically available to the wearer. Any wearer start at $t \in [t_{A,1}, t_{A,2})$ occurs strictly before click 2 arrives (subject to annotation accuracy and direct paths).
- **Missing annotation is not silence:** Follow-up stops at 60 s or the end of the 30 s activity cluster.
- **No causal or intentional claim from timing alone:** Even a positive post-click-2 gain on tag annotations cannot by itself prove hearing or intent without independent localization and continuous audio verification.

## 4. Exact cohort construction and gate

### 4.1 S19A (2014–2016)
Follows `experiments/wearer-join-plan.md` exactly, with one explicit opening-gap check on $W$:
- **Time arithmetic:** Exact integer ticks in units of $U = 10^{22}$ per second (`Fraction(s.strip()) * U`).
- **Click reconstruction:** `TsTo` plus cumulative positive stored ICIs (`ICI1`–`ICI40`, stopping at first non-positive ICI). A row is **complete** iff `nClicks <= 40` and `len(clicks) == nClicks`. End `end = clicks[-1]` if complete else `None`; `reach = end` if complete else `clicks[-1]`. First gap `g1 = gaps[0]` if `len(gaps) >= 1 and gaps[0] > 0` else `None`, with second click time `c2 = clicks[1]` if `g1 is not None` else `None`.
- **Dates:** Join `S01/DominicaCodas.csv` `Date` (normalizing `/` to `-`, parsed `DD-MM-YYYY` to ISO `YYYY-MM-DD`) by `codaNUM2018`; each tag takes its modal date. Assert `sw115b`, `sw133b`, `sw134a` fall in 2016.
- **Duplicate flags:** Across all tags of the same date, any wearer row (`Focal = 1`) and any row on another tag of the same date with equal `nClicks` and every stored gap (up to `min(nClicks - 1, 40)`) within exact `2 ms` (`2 * U // 1000`) are both flagged.
- **Activity clusters:** Per tag, sort all rows by `(start, line)`. A row joins the current cluster if `start <= max_reach_so_far + 30 s`.
- **Wearer silence intervals:** For each tag with focal labels (`Focal = 1`), sort wearer rows by `(start, line)`. For each wearer row $W$ with next wearer row $W'$:
  - Blocked spans: `(r.last, r.last + 7 s)` for each non-wearer row (`Focal = 0`) with `not complete`.
  - Follow-up from $E = W.\text{end}$: initially `stop = min(E + 60 s, cluster_end)`, `event = False`. If $W'$ exists, `W'.start > E`, same cluster, `W'.start - E <= 60 s`, and `W'.start <= stop`, set `stop = W'.start, event = True`. If any blocked span starts at $s \in (E, \text{stop})$, censor at $s$ (`stop = s, event = False`). If any flagged row starts at $f_s \in (E, \text{stop}]$, censor at $f_s$ (`stop = f_s, event = False`).
  - Mutually exclusive first-failure exclusions for each candidate wearer row (plus unlabelled rows counted under `focal unknown` on tags with no wearer labels):
    1. `focal unknown`
    2. `unknown end` (`not W.complete`)
    3. `no opening gap` (`W.g1 is None`, i.e. $n < 2$)
    4. `duplicate flag` ($W$ flagged or any flagged row on the tag has `[start, reach]` intersecting `[E - 60 s, E]`)
    5. `own overlap` ($W'$ exists and `W'.start <= E`)
    6. `origin blocked` ($E \in [s, e)$ for any blocked span)
    7. `no follow-up` (`stop <= E`)
    8. `retained`
- **Cohort sanity gate (outcome-free):** Before checking opening-match outcomes, verify that excluding only `no opening gap` recovers T-737's exact 1,002 intervals / 959 starts (minus any 1-click $W$ rows, if any exist).

### 4.2 S04 (May 2018)
Follows `experiments/may_own_cycle.py` (T-516 / T-738 stricter 30-sheet screen) and `experiments/may_wearer_join.py` (all non-wearer rows in primary covariates, `shared`/`echo` as sensitivity):
- **Time arithmetic:** Exact `Fraction` of stored float click times from sheet 0 (`col 0 = Coda size`, `col 1 = Focal`, `col 3 = IPI [ms]`, `col 4+ = click times`). Date from tag day-of-year in 2018 (`sw140a`/`sw140b` -> `2018-05-20`, `sw143a` -> `2018-05-23`), cross-checked against S01/S19A convention.
- **Screen-only sheets:** `sw140b_Coda_19`, `21`, `26` participate only in cross-tag same-date duplicate flagging (equal `size`, equal `len(times)`, every gap within exact `2 ms`, matching a `Focal = 1` complete row on another tag of the same date). They supply no silences, covariates, or permutations.
- **Unknown end:** `len(times) < 2` or `size != len(times)` (so every complete row automatically has `g1 = times[1] - times[0] > 0`; still check `g1 > 0` explicitly).
- **Clusters & silence intervals:** Per scored sheet (`stem`), 30 s cluster rule, 60 s horizon, blocked spans `(first, last + 7 s)` for unknown-end rows with `times` (matching `may_wearer_join.py` / `may_own_cycle.py`; `a <= E <= b` at origin, `a > E` censor), duplicate flag censoring `fs > E` with `nxt.first < first_c` for events.
- **Cohort sanity gate (outcome-free):** Verify exact agreement with T-738 / T-929's 244 retained silences and 234 starts on S04.

## 5. Strictly causal covariates, model, and controls

Let $\mu_g = \log(0.30)$ (fixed constant in natural log seconds, never fitted to data) and let the opening-match tolerance be $\delta = \log(1.25)$ (exact ratio $g_1(C_A) / g_1(W) \in [0.8, 1.25]$, tested in exact rational arithmetic: $4 \cdot g_1(W) \le 5 \cdot g_1(C_A)$ and $4 \cdot g_1(C_A) \le 5 \cdot g_1(W)$).

At evaluation time $t = E_j + e$ for interval $j$ (opened by wearer coda $W_j$ with opening gap $g_{1,W} = g_1(W_j)$):

1. Find all eligible other-voice (`Focal = 0`) rows on that tag/sheet with first click $t_{A,1} \in (t - 1\,\text{s}, t]$.
2. If none exists, `z_on = 0` and all onset/match covariates are 0.
3. Otherwise, select the **latest** such row $C_A$ by `(first_click, line)`. Let $\tau = t - t_{A,1} \in [0, 1\,\text{s})$.
   - `on_0` $= 1$ if $0 \le \tau < 0.25\,\text{s}$ else $0$
   - `on_1` $= 1$ if $0.25\,\text{s} \le \tau < 0.55\,\text{s}$ else $0$
   - `on_2` $= 1$ if $0.55\,\text{s} \le \tau < 1.00\,\text{s}$ else $0$
   - `has_c2` $= 1$ if $C_A$ has a valid second click ($g_1(C_A) > 0$) with $t_{A,2} = t_{A,1} + g_1(C_A) \le t$, else $0$.
   - `c2_log_g1_A` $= \text{has\_c2} \cdot (\log g_1(C_A) - \mu_g)$ (0 if `has_c2 = 0`).
   - `c2_log_g1_W` $= \text{has\_c2} \cdot (\log g_{1,W} - \mu_g)$ (0 if `has_c2 = 0`).
   - **Primary cue:** `z_match_post` $= 1$ if `has_c2 == 1` and $4 g_{1,W} \le 5 g_1(C_A)$ and $4 g_1(C_A) \le 5 g_{1,W}$, else $0$.
4. Always-present base covariates (exact T-737 covariates plus wearer opening main effect):
   - `log_g1_W` $= \log g_{1,W} - \mu_g$
   - `z_end` $= 1$ if any complete eligible other-voice row has `end` in $(t - 2\,\text{s}, t]$, else $0$
   - `a` $= \log(1 + \#\{\text{complete eligible other-voice ends in } (t - 60\,\text{s}, t - 2\,\text{s}]\})$
   - `b` $= \log(1 + \#\{\text{eligible other-voice first clicks in } (t - 60\,\text{s}, t - 1\,\text{s}]\})$
   - `w` $= \log(1 + \#\{\text{complete unflagged wearer ends in } (t - 60\,\text{s}, t]\})$

### Models
Stratified Cox partial likelihood with Breslow ties, stratum = `tag`, L2 ridge penalty $\lambda = 1.0$ (unscaled), Newton–Raphson from $\beta = 0$ until $\max |\text{step}| < 10^{-10}$ (max 100 iterations, float64):
- **Base model ($M_{\text{base}}$, 11 covariates):** `(on_0, on_1, on_2, has_c2, c2_log_g1_A, c2_log_g1_W, log_g1_W, z_end, a, b, w)`.
- **Full model ($M_{\text{full}}$, 12 covariates):** `(z_match_post, ...M_base)`.
- **Pre-click-2 Oracle Comparison Model ($M_{\text{oracle}}$, 15 covariates, non-causal diagnostic):** Adds to $M_{\text{full}}$ three pre-click-2 terms defined when `pre_c2 = 1` (i.e. $z_{\text{on}} = 1$, $C_A$ has $g_1(C_A) > 0$, and $t < t_{A,2}$):
  - `z_match_pre` $= 1$ if `pre_c2 == 1` and $g_1(C_A)$ matches $g_{1,W}$ within factor $1.25$, else $0$
  - `pre_log_g1_A` $= \text{pre\_c2} \cdot (\log g_1(C_A) - \mu_g)$
  - `pre_log_g1_W` $= \text{pre\_c2} \cdot (\log g_{1,W} - \mu_g)$
  This gives the pre-click-2 oracle effect $\beta_{\text{match\_pre}}$ and the causal contrast $\Delta_{\text{causal}} = \beta_{\text{match\_post}} - \beta_{\text{match\_pre}}$ under identical main-effect controls.

### Primary statistics, nulls, and placebos
1. **Primary estimate:** $\beta_{\text{match\_post}}$ and $\text{HR}_{\text{post}} = \exp(\beta_{\text{match\_post}})$ from $M_{\text{full}}$ on all S19A dates; leave-one-date-out jackknife 95% CI (and leave-one-wearer-IDN-out jackknife CI reported alongside); refit without dominant date (`2015-03-02`).
2. **Held-out forecast gain (S19A):** Leave-one-date-out partial log-likelihood gain of $M_{\text{full}}$ minus $M_{\text{base}}$, in nats per event, plus per-date gains for scored dates ($\ge 10$ events).
3. **Descriptive counts at equal own time:** Observed starts $O_{\text{post,match}}$, $O_{\text{post,mis}}$ and expected $E_{\text{own,post,match}}$, $E_{\text{own,post,mis}}$ (and same for pre-click-2 match/mismatch).
4. **Within-tag opening permutation null (499 draws, `random.Random(20261222)`):** For each draw $r = 1 \dots 499$, loop over tags in sorted order and shuffle the list of `g1_W` values across the retained intervals of that tag (keeping every interval's timing, event status, risk sets, and every other-voice click time $t_{A,1}, t_{A,2}, g_1(C_A)$ fixed). Refit $M_{\text{full}}$ and record $\beta_{\text{match\_post}, r}$.
   - $p_{\text{upper}} = (1 + \#\{\beta_{\text{match\_post}, r} \ge \beta_{\text{match\_post}}\}) / 500$
   - $p_{\text{lower}} = (1 + \#\{\beta_{\text{match\_post}, r} \le \beta_{\text{match\_post}}\}) / 500$
   - Also compute the same permutation p-value for $\Delta_{\text{causal}} = \beta_{\text{match\_post}} - \beta_{\text{match\_pre}}$ in $M_{\text{oracle}}$ across the exact same 499 shuffles.
5. **Older-wearer-coda placebo ($W_{\text{old}}$):** Replace $g_1(W_j)$ with $g_1(W_{\text{old}})$ from the latest complete unflagged wearer coda on the same tag whose end was $\le E_j - 60\,\text{s}$ (intervals without such a coda have `z_match_post_old = 0` and an indicator `has_old = 0`, scored on the shared subset where $W_{\text{old}}$ exists for both real and placebo!).
6. **Bout-level rival (`tag × cluster` strata):** Refit $M_{\text{full}}$ and $M_{\text{oracle}}$ with stratum = `(tag, cluster_id)` so each start is compared only against silences in the same 30 s activity cluster.
7. **Frozen transfer to S04 (May 2018):**
   - Score **zero-shot held-out gain** using the frozen S19A $M_{\text{full}}$ and $M_{\text{base}}$ coefficients evaluated on S04 risk sets (nats per event, total and per date).
   - Also fit $M_{\text{full}}$ and $M_{\text{oracle}}$ directly on S04 (clip jackknife CI + 499 within-tag permutations of `g1_W`) to estimate S04's own $\beta_{\text{match\_post}}$ and $\beta_{\text{match\_pre}}$.

## 6. Frozen verdict rule (checked in strict order on S19A primary)

1. **Evidence gap:** Fewer than 40 post-click-2 joined events (`has_c2 == 1`), or fewer than 15 in either `post_match` or `post_mismatch` on S19A.
2. **Supported ($H_{\text{gate}}$ — acoustic opening-gated joining):** ALL of the following hold on S19A:
   - $\beta_{\text{match\_post}} > 0$ and permutation $p_{\text{upper}} \le 0.05$;
   - Leave-one-date-out held-out gain $> 0$, positive on at least half of scored dates ($\ge 10$ events);
   - $\beta_{\text{match\_post}} > 0$ after removing the dominant date and refitting;
   - **Causal gate:** $\Delta_{\text{causal}} = \beta_{\text{match\_post}} - \beta_{\text{match\_pre}} > 0$ with permutation $p_{\text{upper}}(\Delta_{\text{causal}}) \le 0.05$ AND $\beta_{\text{match\_post}}$ exceeds the $W_{\text{old}}$ placebo on the shared subset.
3. **Supported shared-bout pattern ($H_{\text{shared}}$, fails causal gate):** $\beta_{\text{match\_post}} > 0$ with permutation $p_{\text{upper}} \le 0.05$, BUT the causal gate fails ($\beta_{\text{match\_pre}} \ge \beta_{\text{match\_post}}$ or $p_{\text{upper}}(\Delta_{\text{causal}}) > 0.05$ or $W_{\text{old}}$ placebo $\ge \beta_{\text{match\_post}}$).
4. **Refuted ($H_{\text{gate}}$):** $\beta_{\text{match\_post}} \le 0$ and the date-jackknife 95% CI upper bound for $\text{HR}_{\text{post}}$ is $< 1.50$, OR $\beta_{\text{match\_post}} < 0$ with $p_{\text{lower}} \le 0.05$.
5. **Inconclusive:** Otherwise (e.g., wide CI including both 1.0 and 1.50, or positive point estimate failing permutation/held-out/dominant-date gates).

S04 transfer verdict (reported separately, never altering S19A verdict): **transfers** if S04 has $\ge 15$ post-click-2 events with $\ge 5$ per arm, zero-shot S19A→S04 held-out gain $> 0$, and S04-fitted $\beta_{\text{match\_post}} > 0$ with $\Delta_{\text{causal}} > 0$; **fails transfer** if zero-shot gain $\le 0$ and S04 $\beta_{\text{match\_post}} \le 0$ with clip-jackknife upper HR $< 1.50$; otherwise **inconclusive / underpowered**.

## 7. Pre-registered sensitivities (reported, not changing primary verdict)

1. **Shared-click screen:** Exclude cue rows sharing any click within 1 ms of any wearer click on the same tag (plus `echo` screen on S04).
2. **IPI caller screen:** Restrict cue rows to non-wearer rows with a measured median IPI differing by $> 0.10\text{ ms}$ from the tag's wearer median IPI (using `IPI1`–`IPI40` in `(0, 20)` ms on S19A and worksheet `IPI [ms]` on S04).
3. **Continuous similarity:** Replace binary `z_match_post` / `z_match_pre` with `z_sim_post = -has_c2 * |log(g1_A / g1_W)|` and `z_sim_pre = -pre_c2 * |log(g1_A / g1_W)|`.
4. **Threshold sweep:** Repeat binary match at tighter ($\log 1.15$) and wider ($\log 1.40$) tolerances.
5. **Latest click-2-arrived cue:** Instead of taking the latest onset in $(t - 1, t]$, take the latest other-voice row with first click in $(t - 1, t]$ whose click 2 has already arrived by $t$.
6. **Suspected tag release (S19A):** Exclude all rows with `reach >= release_flag - 30 s` using the nine `experiments/dive.py` flags (`sw061b: 26830`, `sw078a: 35600`, `sw085a: 34260`, `sw090b: 32485`, `sw106a: 30655`, `sw106b: 32175`, `sw114b: 23390`, `sw119a: 33470`, `sw119b: 31620`).
7. **Leave-one-wearer-IDN-out (S19A):** Group tags by `Focal = 1` modal `IDN` (treating `sw103a` `UNID` as its own group) for jackknife CI and held-out gain.

## 8. Pre-registered secondary diagnostic: Schulz (2008) content matching of joined codas

On the exact same S19A and S04 retained events (`event == True` with complete $W'$ having $g_1(W') > 0$), inspect every **joined start** (where an eligible other-voice onset $C_A$ occurred in $(S' - 1\,\text{s}, S']$, taking the latest such $C_A$ with $g_1(C_A) > 0$):
- Split joined starts into **Pre-click-2 joins** ($S' < t_{A,2}$) and **Post-click-2 joins** ($S' \ge t_{A,2}$).
- Score three match metrics between the joining coda $W'$ and $C_A$:
  1. **Opening-gap match:** $|\log(g_1(W') / g_1(C_A))| \le \log(1.25)$.
  2. **Exact click-count match:** $n(W') = n(C_A)$ (for complete $C_A$).
  3. **Full rhythm match (T-131 / T-959 rule):** complete $C_A$, $n(W') = n(C_A)$, and every normalized gap $|g_k/\sum g - g'_k/\sum g'| \le 0.10$.
- **Disagreement test ($C_A$ disagrees with $W$):** Restrict to joined starts where $C_A$ does NOT match the wearer's own previous coda $W$ (separately for opening-gap disagreement and full-rhythm disagreement). Report how often $W'$ matches $W$ (self-persistence) vs matches $C_A$ (switches to copy $C_A$) vs neither, separately for **Pre-click-2 joins** vs **Post-click-2 joins** (with Fisher's exact two-sided p-value on copying $C_A$ in Post vs Pre!). Under reactive content copying, Post-click-2 joins must copy $C_A$ more often than Pre-click-2 joins; under shared repertoire / persistence, Pre-click-2 and Post-click-2 match rates are similar and $W'$ repeats $W$ on disagreements.

## 9. Synthetic self-tests (`--test`, run before real data)

1. **Strict causality invariance:** Arbitrarily mutating clicks 3+ of every other-voice coda (or mutating click 2 when $t < t_{A,2}$) leaves every covariate in $M_{\text{base}}$ and $M_{\text{full}}$ at $t$ identically unchanged.
2. **Exact window boundaries:** Click 2 arriving exactly at $t$ sets `has_c2 = 1`; arriving at $t + \epsilon$ keeps `has_c2 = 0` and `pre_c2 = 1`; onset at $t - 1\,\text{s}$ is excluded (left-open).
3. **Synthetic World A (Acoustic opening-gated joiner):** Wearer joins strongly ONLY after click 2 when $g_1(C_A)$ matches $g_1(W)$, and joins at base rate before click 2 or on mismatches. Must yield $\beta_{\text{match\_post}} > 0$, $\beta_{\text{match\_pre}} \approx 0$, $\Delta_{\text{causal}} > 0$, and verdict **Supported ($H_{\text{gate}}$)**.
4. **Synthetic World B (Shared-bout chorus rival):** Alternating bouts of short-gap vs long-gap codas where both whales share the bout's opening and co-start equally before and after click 2 (no reaction to $g_1(C_A)$). Must yield $\beta_{\text{match\_pre}} > 0$, fail the causal gate, and NEVER return **Supported ($H_{\text{gate}}$)**.
5. **Synthetic World C (Type-blind joiner):** Wearer joins all codas at HR 2.5 regardless of opening gap. Must yield $\beta_{\text{match\_post}} \approx 0$ and NEVER return **Supported ($H_{\text{gate}}$)**.
6. **Optimizer verification:** Newton–Raphson solution matches brute-force coordinate optimization on a small synthetic risk-set problem to $< 10^{-8}$.

## 10. Independent blind check

A separate agent receives **only** this plan (`experiments/join-opening-match-plan.md`, without reading `experiments/join_opening_match.py`) and writes `experiments/join_opening_match_check.py` from scratch. Both implementations must agree exactly on all exclusion/reconciliation counts, event counts, $O$ counts, and disagreement tables, and within $10^{-6}$ on all $E_{\text{own}}$, $\beta$, jackknife CIs, held-out gains, and permutation p-values (using the exact same seed and tag/draw order).
