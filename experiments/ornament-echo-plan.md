# Plan · Ornament echo: does one whale's extra final click forecast another whale's next coda carrying one too?

Owner @aklto. Analysis by Claude Code (Claude Opus 5.5) in the `listener-reply` lane, 25 December 2026. Track `[NEW]`. **Exploratory**: all 13 S01 dates have been used before, including by the ornament studies listed below.

## Stage and check

- **Stage 4 · Listener, check "found"** (currently 0 of 4). The outcome is the *sound* a second whale makes next, not its timing.
- **What would pass it.** All five readings in [Decision](#decision) hold on the authors' ornament labels. Then this would be the first listener pattern on record in which one whale's coda forecasts a property of another whale's next coda beyond that whale's own recent codas, its ornament habit, the recording's ornament rate, block position and the time since its own last coda, with the time-reversed (unheard) mirror doing worse.
- **What it could not show.** That B heard A (a recorder hearing a sound does not show a whale heard it), that A caused B's ornament, that the ornament means anything, or that roles are distinct animals throughout (roles are retrospective labels). It would not pass "held": the dates are spent. A timing correlation is not involved; the cue and outcome are click-count properties.

## Closest work and how this differs

Searched open-prs.tsv (25 Dec 2026) for ornament, extra/added/terminal click, copy, type, tempo, reply, next coda, and read the [coda-choice guide](../theories/current/coda-choice-summary.md).

| PR / page | What it found | How this differs |
| --- | --- | --- |
| [T-1034](../theories/current/ornament-change.md) (#1034) and #115 (@vdor, open) | Published ornament → *chorusing change* association survives position strata pooled, not within date; with two roles required 86 vs 78.4, p = 0.16. | Outcome there is overlap timing (a flag flip). Here the outcome is whether the other role's next coda is itself ornamented. |
| #125 (@AlexVolkov31, open) "Ornament on a repeat" | No qualifying ornament in its repeat test; five broader pairs on one date. | Asks about ornaments on repeated codas; does not score a forecast of another role's ornament against that role's own history across dates. |
| #134 (@AlexVolkov31, open) ornament timing on other days; #116 (@crimeacs) pairing audit; #392 (T-392 [extra-click](../theories/current/extra-click.md)) | Timing of entries after ornaments. | Timing outcomes; here a sound outcome. |
| #317 (@hege17, open), [T-252](../theories/failed/cross-transition.md), [T-1443](../theories/failed/wearer-heard-type.md), #4 | Heard coda *type* adds nothing to B's next type. | Type labels fold an ornament into the type or ignore it; none isolates the extra final click as cue and outcome. |
| [T-1242](../theories/failed/count-convergence.md), [T-34](../theories/failed/rubato-following.md), [T-269](../theories/current/tempo-following.md) | Count convergence and tempo following not established; T-34's unheard mirror did better than the heard coda. | Same mirror logic (T-34) applied to a different property. |

Encounters shared: all S01 deployments (and S19A, same Dominica recordings 2014–2016). The observation that separates "B answers A's ornament" from "both whales ornament in the same moment" is the mirror: A's *next* coda after B's target, which B cannot yet have heard, should forecast B's ornament less well than the coda B just heard.

## Data

- **S01** `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf…5da2` (as in [experiments/inputs.sha256](inputs.sha256)); columns `REC`, `nClicks`, `Duration`, `Whale`, `TsTo`.
- **S01 authors' ornament labels** `data/ornaments.p` at [sw-combinatoriality 7228c8e](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data), SHA-256 `8e37ba3e…5f1d` (same as T-1034). Read without unpickling with the opcode walker copied from [`experiments/ornament_change.py`](ornament_change.py) `load_labels`. Row i of the label list belongs to row i of the dialogue table (T-1034 checked the lengths agree).
- **S19A** `dswp-2014-2016-retagged-maor-2025.csv` (local name `retag.csv`), SHA-256 `17b37605…9856`, only for the credit check (`Focal`, `IPI1`).
- Dates per deployment and the 7 development dates are copied from `DATES` in [`experiments/ornament_change.py`](ornament_change.py).

Data already examined: the T-1034 page (150 ornamented codas in the published comparison, their date counts). I have not seen any count of ornament after ornament.

## Who makes a sound (credit)

Roles are the authors' `Whale` numbers, local to a recording (`REC`). Role 1 is the tag wearer. How reliable: role 1 agreed with the S19A `Focal` flag on 134/134 rows of sw103a (SOURCES S19A); 25 of 882 close pairs on the development dates have the same role on both codas (terminal-ornament page); in `sw061b00` label 2 probably holds two voices (T-2524). The scorer reports (i) how many S01 rows join an S19A row (same `REC`, `TsTo` within 1 ms) and how often role 1 ⇔ `Focal` = 1 there, and (ii) for scored turns where both H and T join S19A rows with a nonzero `IPI1`, how many differ by ≥ 0.2 ms (two different body sizes). A wearer-credited subset (A or B is role 1) is a sensitivity.

## Units and rules (every constant)

Codas are grouped by `REC` and ordered by `TsTo` (ties keep file order). End of a coda = `TsTo + Duration`.

- **Target T**: a coda of role B, any click count.
- **Heard cue H**: among codas in the same REC of a role ≠ B that **end at or before T starts**, the one that ends last. Require `start(T) − end(H) ≤ 10 s`.
- **Clean turn**: no coda of B starts in `(start(H), start(T))` (T is B's first coda after H began), and no coda of any role ≠ B starts before `start(T)` and ends after `start(T)` (no other voice running when T begins).
- **Own history P**: B's latest coda starting before `start(H)`. Require `start(T) − start(P) ≤ 60 s`.
- **Unheard mirror F**: the first coda of H's role starting after `start(T)` with `start(F) − end(T) ≤ 10 s`. Missing F does not exclude T from the primary score.
- **Block**: consecutive codas of one REC with < 12 s between starts (as in T-1034). `pos` = index of T in its block.
- Exclusions are counted at each step and printed.

**Outcome** y = authors' ornament label of T. **Cue** x = authors' label of H. **Mirror** f = label of F.

**Baseline features** (known when T starts), standardized on the training fold:
1. label of P;
2. B's ornamented share among its codas in the REC that started before T (P included);
3. log(1 + number of those codas);
4. ornamented share among all codas of the REC that started before T;
5. log(start(T) − start(P));
6. log(1 + pos);
7. click count class of P: one-hot ≤3, 4, 5, 6, 7, ≥8 (≤3 is the reference).

**Model**: logistic regression with an L2 penalty λ = 1 on all weights except the intercept, fit by Newton steps (≤ 50, tolerance 1e-8). Cue model = baseline + x (x is 0/1, not standardized).

**Score**: leave-one-date-out over the 13 dates; summed log-loss of held-out predictions; gain = (loss_baseline − loss_cue) / N / ln 2, bits per target.

## Decision

"Found" passes only if all five hold (authors' labels, all dates):

1. LODO gain > 0 and the cue coefficient fitted on all units > 0.
2. Within-date permutation: x shuffled among units of the same date and the same label of P, 2,000 shuffles, seed 2512, LODO refit each time; one-sided p = (1 + #shuffled gain ≥ observed) / 2001 < 0.05.
3. Heard beats unheard: on units with an F, the LODO gain of baseline + x exceeds the LODO gain of baseline + f.
4. Per-date: among dates with ≥ 3 ornamented cues, the held-out gain is positive on more than half.
5. Wearer-credited subset (A or B role 1): cue coefficient > 0.

Abstain (inconclusive, not "failed") if fewer than 20 targets with an ornamented cue are eligible, or fewer than 5 of those targets are themselves ornamented. Otherwise, failing any reading = not found.

## Sensitivities (reported, do not decide)

- **S1 · causal recomputed labels.** Cue x' = nClicks(H) = nClicks(A's previous coda) + 1, where A's previous coda started ≤ 10 s before H. Outcome y' = nClicks(T) = nClicks(P) + 1 ("B added a click to its own last coda"). Same baseline with features 1–2 recomputed from y'-style increments. This avoids the authors' label for H using codas after H.
- **S2 · label dependence.** Count cue-positive turns where |nClicks(H) − nClicks(T)| = 1, since a neighbour-based label of one could depend on the other.
- **S3 · without 2015-03-02** (the date holding 67 of 150 ornaments in T-1034).
- **S4 · development dates only / later dates only**, the 7/6 split above.
- **S5 · both labels together**: baseline + x + f on units with F, report both coefficients.

## Strongest rival

Shared moment: ornaments cluster at the starts and ends of sequences (Sharma et al. 2024; T-1034), so both whales may ornament in the same phase without either responding. Block position and the recording's running rate are in the baseline, but sequence ends are unknown when T starts. The mirror F tests this: shared phase predicts F as well as H. The mirror needs A to call again after T, which is less likely right at a sequence end; this cannot be removed and will be stated.

## Repeat

```sh
D="$HOME/whales-data"
python3 -I experiments/ornament_echo.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p" --retag "$D/S01/retag.csv"
python3 -I experiments/ornament_echo_check.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --ornaments "$D/S01/ornaments.p"
```

The second script is a separately written recount of the eligible units, the cross-table of cue by outcome per date and the pooled verdict inputs.
