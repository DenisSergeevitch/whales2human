# Plan: does one whale's coda-to-coda tempo drift (rubato) predict the other's next tempo change?

Frozen before downloading or inspecting the S19A dataset. Status: **confirmatory
on the Dominica development dates for this question**, with an exploratory
transfer check on the later S19A dates (previously scored in F04 and other PRs).
A new track (`[NEW]`).

## Question

Sharma et al. (2024, *Nature Communications*, [S01](../SOURCES.md#s01-dominica-dialogues))
described **rubato** in Eastern Caribbean sperm whale dialogues: gradual
modulation of coda duration across consecutive codas, where two exchanging
whales appear to track each other's speeding up or slowing down. Earlier tests
in this repository tested whether one whale's absolute opening duration or
within-coda gap difference predicts the other's next coda ([recipient-pace](../theories/failed/recipient-pace.md),
[gap-change](../theories/failed/gap-change.md), [duration-before-entry](../theories/failed/duration-before-entry.md)),
and those rules failed against repeating the recipient's own last call.

Here we test **cross-whale rubato (coda-to-coda tempo drift)** directly: when
caller role *a* speeds up or slows down from its previous coda ($A_1 \to A_2$),
does recipient role *b*'s next coda ($B_2$) shift in the same direction relative
to *b*'s previous coda ($B_1$), beyond *b*'s own tempo inertia, mean reversion,
and shared slow bout-level drift?

- **Acoustic distinction:** caller *a*'s coda-to-coda tempo drift
  $$\Delta_A = \log_{10}\!\left(\frac{\text{pace}(A_2)}{\text{pace}(A_1)}\right),$$
  where $\text{pace}(c) = \text{duration}(c) / (n_{\text{clicks}}(c) - 1)$ is the
  mean inter-click interval of coda $c$ (in seconds). Positive $\Delta_A$ means
  caller *a* slowed down; negative $\Delta_A$ means caller *a* sped up. Using
  mean inter-click interval avoids conditioning on the recipient's future click
  count; a secondary check restricts to same-click-count transitions where
  $\Delta$ is identical to log total-duration change.
- **Caller:** local role *a* (`Whale` column in S19A) of trigger coda $A_2$,
  local to one recording `(Tag, REC)`. Local roles are not proven whale
  identities across recordings.
- **Recipient:** local role $b \neq a$ in the same `(Tag, REC)` whose most
  recent completed coda $B_1$ ended latest at or before $t_0$, provided $B_1$
  ended within 15 s of $t_0$.
- **Prediction time $t_0$:** the end of $A_2$, computed as
  `round(math.fsum([TsTo, *ICIs]), 9)` (1 ns precision, matching T-189). All
  baseline and cue features use only codas whose end is $\le t_0$.
- **Behavior and horizon:** the tempo drift of recipient *b*'s next coda $B_2$
  starting strictly after $t_0$ within $(t_0, t_0 + 15\text{ s}]$:
  $$y = \Delta_B = \log_{10}\!\left(\frac{\text{pace}(B_2)}{\text{pace}(B_1)}\right).$$
- **Expected direction:** positive ($\hat{\beta}_{\Delta_A} > 0$): when *a*
  slows down, *b* slows down; when *a* speeds up, *b* speeds up.
- **Strongest competing explanations:**
  1. *Recipient's own tempo dynamics:* mean reversion toward *b*'s local pace
     and *b*'s own recent drift ($\Delta_{B,\text{prev}}$).
  2. *Shared slow bout-level drift or reverse causality:* both whales drift
     together due to shared diving/social state, or *a* tracks *b* rather than
     *b* tracking *a*. Under shared slow drift, *a*'s **unheard future drift**
     ($A_2 \to A_3$, with $A_3$ starting after $B_2$) should predict $\Delta_B$
     as well as or better than *a*'s heard drift ($A_1 \to A_2$).

## Data, splits, and source handling

- **Input:** [S19A](../SOURCES.md#s19a-retagged-deployment)
  `dswp-2014-2016-retagged-maor-2025.csv`, verified against SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` outside the
  repository tree.
- **One primary tag per date** (avoiding duplicate cross-tag views):
  - **Development dates (7):** `sw106a`, `sw114b`, `sw119b`, `sw061b`,
    `sw078a`, `sw085a`, `sw090b`.
  - **Later transfer dates (7, previously scored in F04/other PRs, exploratory):**
    `sw091b`, `sw097a`, `sw100b`, `sw115b`, `sw133b`, `sw134a`, `sw103a`.
- **Why S05 is excluded:** PR #159 showed that S05's `SegmentWhale` column is
  reproduced by overlap order alone and does not track speaker identity. We do
  not use S05 as recipient evidence.
- **Data examined prior to freezing this plan:** None. Only `SOURCES.md`,
  `experiments/README.md`, and the CSV column schema in `experiments/identity_reply.py`
  were read before committing this plan.

## Eligibility, exclusions, and coverage

Every coda row on the primary tags is accounted for at each filter step:

1. **Valid coda timing:** A coda must have `nClicks >= 2`, all `nClicks - 1`
   `ICI` entries present (not blank or `NaN`) and strictly positive, and total
   duration $> 0$. Codas failing this check are flagged `invalid_timing` and
   cannot serve as $A_1, A_2, B_0, B_1, B_2,$ or $A_3$ (and any trigger touching
   an active coda with invalid timing is excluded).
2. **Caller prior coda ($A_1$):** Within the same `(Tag, REC)`, caller role *a*
   must have a preceding valid coda $A_1$ that ended at or before $s_{A_2}$
   with gap $0 \le s_{A_2} - e_{A_1} \le 15\text{ s}$. Otherwise exclude
   (`no_caller_prev`).
3. **Active recipient ($B_1$):** At least one other role $b \neq a$ in the same
   `(Tag, REC)` must have a valid coda $B_1$ ending at or before $t_0$ with
   $0 \le t_0 - e_{B_1} \le 15\text{ s}$. Choose the role $b$ with the latest
   $e_{B_1}$ (tie-breaker: later CSV row). Otherwise exclude (`no_recipient` or
   `recipient_inactive`).
4. **Recipient prior history ($B_0$):** Recipient *b* must have a valid coda
   $B_0$ immediately preceding $B_1$ in the same `(Tag, REC)` that ended at or
   before $s_{B_1}$ with $0 \le s_{B_1} - e_{B_0} \le 30\text{ s}$. Otherwise
   exclude (`recipient_history_short`).
5. **Response not already underway:** Exclude if recipient *b* has any coda in
   the same `(Tag, REC)` that started at or before $t_0$ and either (i) ended
   strictly after $t_0$ (active at $t_0$), (ii) started strictly after $s_{A_2}$
   and at or before $t_0$ (started during $A_2$), or (iii) has invalid/unknown
   end and started $\le t_0$. Report this count separately (`recipient_underway`).
6. **Coverage and unknown outcomes:** If no valid coda of role *b* starts in
   $(t_0, t_0 + 15\text{ s}]$, the outcome is **unknown** (`no_followup_15s`).
   Because S19A is a partial annotation, unknowns are never treated as silence
   or zero drift; they are counted and reported separately.
7. **Tie rules (1 ns precision):** Times are rounded to 9 decimal places
   (`DIGITS = 9`). A coda with `end == t0` is finished by $t_0$; a coda with
   `start == t0` does not start strictly after $t_0$.

## Models, cross-validation, and controls

All models are ordinary least squares (OLS) fit strictly on training dates:

- **Repeat baseline:** $\hat{y} = 0$ (no change from $\text{pace}(B_1)$).
- **History baseline:** OLS on
  `[1, log10(pace_B1), delta_B_prev, log10(max(t0 - e_B1, 0.001)), log10(max(s_B1 - s_B0, 0.001))]`.
- **Full (Rubato) model:** History baseline + `delta_A`.
- **Secondary Level+Drift model:** History baseline + `log10(pace_A2)` +
  `delta_A` (tests whether drift adds information beyond caller's current tempo
  level).

Evaluation and guards:

- **Split:** Leave-One-Date-Out (LODO) across the 7 development dates. Every
  recording of a date stays in the same fold.
- **Primary score:** Equal-date average of per-date MAE of $y = \Delta_B$.
  $$\text{Gain} = \text{MAE}_{\text{History}} - \text{MAE}_{\text{Full}}.$$
  We also report pooled MAE and date-level bootstrap 95% confidence intervals
  (resampling dates with replacement, 2,000 draws, seed `20261221`).
- **Within-recording shuffle control:** Permute `delta_A` among eligible scored
  triggers within each `(Tag, REC)` (1,000 permutations, seed `20261221`) and
  refit the full LODO pipeline each time. Report the 95th percentile and
  one-sided plus-one p-value.
- **Dominant-date omission:** Drop `sw061b` (2015-03-02) from training and
  testing and refit LODO across the remaining 6 development dates.
- **Future-drift placebo:** On the subset of scored triggers where caller *a*
  has a valid next coda $A_3$ starting strictly after $s_{B_2}$ with
  $0 < s_{A_3} - e_{A_2} \le 15\text{ s}$, replace `delta_A` with
  $\Delta_{A,\text{future}} = \log_{10}(\text{pace}(A_3) / \text{pace}(A_2))$
  and compare its LODO gain against the heard cue `delta_A` on the exact same
  subset.
- **Pre-cue placebo:** Fit the same LODO comparison predicting
  $\Delta_{B,\text{prev}}$ (which already happened before $t_0$) from
  `[1, log10(pace_B0), log10(max(s_B1 - s_B0, 0.001))]` vs adding `delta_A`.
- **Sensitivity checks (secondary, reported alongside primary):**
  1. *Same-click-count rubato:* restrict to transitions where
     $n(A_2) = n(A_1)$ and $n(B_2) = n(B_1)$ (exact Sharma et al. duration
     rubato within fixed click count).
  2. *Disputed-credit screen & wearer-as-recipient:* screen out role-1 rows
     matching another simultaneous S19A tag on the same date (equal click count
     $\ge 2$ and every ICI within 2 ms), and report the subset where recipient
     *b* is uncontested role 1 (putative tag wearer).
  3. *Later-date transfer:* fit once on all 7 development dates and score on
     the 7 later S19A dates (exploratory transfer check).

## Decision rule (frozen before scoring)

- **Evidence gap:** Fewer than 40 scored triggers total across development
  dates, or fewer than 4 development dates with at least 5 scored triggers.
- **Supported:** ALL five conditions hold:
  (a) Equal-date LODO Gain $> 0$ **and** strictly exceeds the 95th percentile
      of the 1,000 within-recording shuffle gains;
  (b) Per-date Gain $> 0$ on at least **5 of 7** development dates;
  (c) Fitted `delta_A` coefficient $\hat{\beta}_{\Delta_A} > 0$ in at least
      **5 of 7** LODO folds;
  (d) Condition (a) still holds after dropping `sw061b`;
  (e) On the future-drift placebo subset (if $N \ge 30$), heard-cue Gain
      strictly exceeds future-drift placebo Gain.
- **Failed (retire on these data):** Not an evidence gap, and at least one of
  (a)–(e) fails.
