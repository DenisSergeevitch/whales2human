# Plan · Is the W01 clan difference a coda-length-mix difference?

Status: **frozen before formal scoring.** Owner @Serouce. Parent
[W01](../discoveries/closing.md). Related, not duplicated:
[#46](https://github.com/DenisSergeevitch/whales2human/pull/46) (W01 within clans:
PALI 84/84 vs 74.00, SH 13/17 vs 5.83, RI 17/18 vs 17.00),
[#184](https://github.com/DenisSergeevitch/whales2human/pull/184) (pooled Pacific
length decomposition: 85% of the advantage is the ≤11-click ceiling),
[#93](https://github.com/DenisSergeevitch/whales2human/pull/93) (ceiling algebra).

## The question

#46 found W01 "dialect-specific": PALI and SH beat same-clan peers, RI ties. #184
found that, pooled across the Pacific, 85% of the matched advantage is the
structural ceiling on ≤11-click codas. Neither asked **whether the clan difference
is itself a length-mix difference.**

**Hypothesis.** PALI's advantage is entirely the counting ceiling (its codas are
short; on ≥12-click codas it ties peers), while SH carries a genuine long-coda
ending signal. If true, the "dialect-specific" label reflects repertoire length
mix, not a stronger ending cue in PALI.

## Fixed design (decided before formal scoring)

| Setting | Choice |
| --- | --- |
| Acoustic distinction | Unchanged W01 opening + first ≥100 ms gap from click nine; forecast ≤2 further clicks. No threshold/allowance changed. |
| Prediction time | At click k closing the first ≥100 ms gap (k ≥ 9). |
| Caller / recipient | Producing whale; S02 has no identity. **No recipient claim.** |
| Grouping | Clan label (constant grouping key, never an outcome) × recording date. |
| Comparison | Launch matching unchanged: up to 3 same-clan, same-date peers at the same k, not yet slowed by k, elapsed within 100 ms, pace within 10 ms, ranked by elapsed + 4·pace; expectation = mean peer fraction ending ≤2. |
| Decomposition | Split each clan's matched advantage by the **forecast's** length class: ≤11 clicks (ceiling-trivial) vs ≥12 clicks (could fail). Full launch peer pool. This partitions each clan's #46 row. |
| Expected direction | PALI long O−E ≈ 0 (ceiling-only); SH long O−E > 0 (genuine). |
| Strongest rival | Clan confounded with region/era and annotation convention (#46); length mix is the proposed mechanism, not a proven biological cause. |

### Eligibility, abstention, score

- Eligible: S02 codas passing the unchanged W01 opening, grouped by clan.
- Abstain when no ≥100 ms gap from click nine (no forecast).
- Per clan report: eligible, issued, within-two, matched O/n vs E, and the
  length decomposition (trivial O/n vs E, long O/n vs E).
- Clans scored: those with ≥15 matched forecasts on ≥4 dates (PALI, SH, RI from
  #46). Others (REG, FP, PO, SI, unassigned) reported descriptively only.
- Split by recording date; rule frozen, nothing fit. **Every S02 date was already
  used by launch and #46, so this is an exploratory reanalysis, not replication.**

### Frozen decision gates

For a clan's **long (≥12-click)** matched set, let D_long = O−E, n_long = matched:

- **Ceiling-only** if D_long ≤ 0 and the trivial D ≥ 5 (the advantage lives in the
  trivial class). PALI is the candidate.
- **Genuine long-coda signal** if D_long ≥ 3, n_long ≥ 5, and D_long stays > 0
  after removing the largest date. SH is the candidate; with few matched this may
  be inconclusive.
- **Inconclusive** otherwise (including n_long < 5).

Gates fixed now; none relaxed after scoring. The pooled #184 result and the #46
per-clan rows are reference values, reproduced as guards.

## Data already examined (exploratory scouting, labelled)

Before freezing this plan I scouted structure and ran one exploratory per-clan
decomposition to confirm the question is informative: PALI trivial 75/75 vs 65.00
(+10.00), long 9/9 vs 9.00 (0.00); SH trivial 8/8 vs 4.83 (+3.17), long 5/9 vs
1.00 (+4.00); RI trivial 17/17 vs 16.00 (+1.00), long 0/1 vs 1.00 (−1.00). These
are **exploratory**; the formal score below re-derives them from the frozen rule
and adds uncertainty and an independent check. No gate was chosen from these
numbers; the gates above are fixed independently.

## Verification plan

- `experiments/w01_clan_ceiling.py` reproduces the #46 per-clan rows and the #184
  pooled decomposition as guards, then prints the per-clan length decomposition,
  date breakdown, leave-largest-date-out and the frozen verdict. SHA-256 checked.
- `experiments/w01_clan_ceiling_check.py` is a **second implementation** (own
  parser/opening/trigger/matching; imports neither closing.py nor the analysis)
  that must agree on every published count and expectation.
- Descriptive robustness: date-bootstrap within clan, matching-tolerance
  sensitivity. No new gate.
- Inputs outside the checkout; only derived aggregates and scripts committed.

## Review correction (2026-12-21)

The maintainer asked to limit the public summary to the descriptive length split:
PALI long 9/9 vs 9.00, SH long 5/9 vs 1.00, with the SH date contributions
(+2, +2, −1). Splitting observed totals by length does not establish the cause
of the clan difference. Frozen gates and scores are unchanged.
