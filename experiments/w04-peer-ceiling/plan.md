# Plan · Does T-28's 7/19 versus 0.33 survive a full peer list and a five-click ceiling?

28 December 2026 · @a-sido with Auto · audit of [T-28](../../discoveries/fourth-click-new-encounters.md) · parent [W04](../../discoveries/fourth-click.md)

This is an **exploratory audit**. The published T-28 counts, the later full-list note on that page, and the derived case tables were already visible. No new recording is opened. A reproduction of the same table is not a biological replication.

## Closest result, shared encounters, rival

Closest result: T-28, [W04 outside its launch comparison](../../discoveries/fourth-click-new-encounters.md), [#28](https://github.com/DenisSergeevitch/whales2human/pull/28). The frozen fourth-click rule scored **7 of 19** matched sharp openings reaching seven clicks against **0.33** expected from up to three mild peers.

Shared encounters: every S28V row outside the W04 launch comparison (1981–1995 and 2018–2020). Those rows were already scored by T-28, the disjoint-peer audit [#1697](https://github.com/DenisSergeevitch/whales2human/pull/1697), the fifth-click rule [#1342](https://github.com/DenisSergeevitch/whales2human/pull/1342), and later W04 checks. S28V 2005–2016 overlaps S01. S28V 1981–1995 comes from the same Watkins tapes as S63W and S1818M. The 2018 hits sit on DSWP files from the same Dominica project as S01. This audit keeps every view of a date together and claims no unused encounter.

The observation that separates the explanations: if the 7/19 excess is a real length contrast among slow-starting Caribbean codas, it remains after each sharp case is compared with **every** eligible mild peer on its date key, and after the comparison is restricted to openings that already have a sixth click. If the excess is produced by the top-three restriction and by mild peers that almost always stop at five clicks, the full-list expectation rises and the restricted contrast shrinks or disappears.

## Question

Does the published T-28 matched score reproduce from the pinned S28V workbook, and does that score still meet T-28's own "transfer holds" thresholds when the comparison uses the full eligible peer list or only calls that continued past five clicks?

This is a Stage 2 timing audit. It does not forecast a listener.

## Frozen original rule (copied from T-28)

Source of the rule: [w04-transfer-plan.md](../w04-transfer-plan.md) and [fourth-click.md](../../discoveries/fourth-click.md).

- Input: S28V `rsos211737_si_002.xlsx`, sheet `FULL`, SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`. Read as zipped XML. Do not execute source macros.
- Implementation check only: S01 `DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, published older Dominica 2005–2012 row 4/11 sharp, 6/271 mild, 4/7 vs 1.00 matched. This check does not gate the audit verdict.
- Drop years 2005–2016, days 2018-05-20 and 2018-05-23, and year 2023 if present.
- Exclude a row whose count of nonzero intervals is not `NumClicks − 1`, or that has a nonpositive interval inside the coda.
- Date key: calendar date plus location label. A blank location is its own label `(blank)`.
- Duplicate view: on the same date key, drop a later coda if an already kept coda with the same click count on a **different** `REC` has every corresponding gap within 2 ms. Primary reading: absolute difference `≤ 0.002` s. Sensitivity: the strict `< 0.002` s reading used by the published program. Keep the first view in file order.
- Gaps: S28V intervals are in seconds. Convert to milliseconds by multiplying by 1000 when stating the W04 cuts. Eligibility uses the stored seconds.
- W04 opening, at click four: `NumClicks ≥ 4`, gap 1 `≥ 0.220` s, gap 2 `≥ 0.220` s, gap 3 in `[0.015, 0.160)` s. Ratio = gap 3 / mean(gap 1, gap 2). **Sharp** if ratio `< 1/3`, else **mild**.
- Outcome: annotated coda reaches seven clicks (`NumClicks ≥ 7`).
- Top-three match, the published T-28 comparison: for each sharp case, mild peers on the same date key whose first and second gaps each satisfy larger/smaller `≤ 1.15`. Rank by `(ln g1 − ln h1)² + (ln g2 − ln h2)²`. Ties keep file order. Take up to three. The case expectation is the peers' fraction reaching seven. Sum O and E; round only after summing. A sharp case with no peer abstains from the matched score.
- Known fault: S28V rows of 2005–2010 are sorted by click count, not time ([known-faults](../../tools/known-faults.md)). Those years are already dropped. This audit uses no coda order, sequence or pause.

T-28 "transfer holds" required all of: at least 10 matched cases and 4 date keys; `O ≥ 2E` and `O − E ≥ 3`; `O > E` after dropping the date key with the largest `O − E`; more date keys with `O > E` than with `O < E`. "Transfer fails" if `O − E ≤ 1` or `O ≤ 1.25E`.

## What this audit scores

Primary reproduction, same encounters:

1. Rebuild eligibility, duplicate, opening and top-three counts from the workbook.
2. Report O, E, date-key table, unmatched sharp cases, and the four T-28 gates.

Alternative baselines, frozen here, same eligible openings:

3. **Full eligible peer list.** For each sharp case that has at least one mild peer under the same 1.15 rule, the expectation is the fraction of **all** such mild peers that reach seven, not only the nearest three. O remains the number of those sharp cases that reach seven. Apply the same T-28 thresholds to this O and E.
4. **Unmatched same-key contrast.** On date keys that contain at least one sharp opening, compare the sharp seven-rate with the mild seven-rate. Report counts and the difference in rates. This does not reuse T-28's matched thresholds.
5. **Five-click ceiling.** Among kept W04 openings with `NumClicks ≥ 6`, report sharp versus mild seven-rates, pooled and by date key. Also report how many mild openings have exactly five clicks.
6. **Independent subset inside the spent table.** Score the 2019–2020 survey files whose `REC` matches `YYYYMMDD_*_codas`. These rows have named units and are not DSWP18 files. If they yield fewer than 10 matched sharp cases or fewer than 4 date keys, the subset is underpowered by T-28's own floor and cannot confirm or fail T-28. It can still show whether any labelled survey sharp opening reached seven.
7. **Era split.** Repeat the top-three and full-list scores on 1981–1995 and on 2018–2020 separately. These eras were already inside the T-28 pool.

Span at click four is recorded as a descriptive rival: among W04 openings, report the median of gap 1 + gap 2 + gap 3 for calls that reach seven and for calls that stop. No span cutoff is fitted.

## Decision

- **Reproduction failed** if the rebuilt top-three counts differ from 7/19 versus 0.33, 19 matched cases, 9 date keys, or the published eligibility totals 18,063 / 8,625 / 3 / 11 / 9,424 / 712 / 24, after the frozen duplicate reading. A difference confined to the `<` versus `≤` 2 ms duplicate cut is reported and does not by itself fail the audit if both readings give the same matched score.
- **Holds on this table** if the top-three score reproduces and the full-list comparison still meets all four T-28 "transfer holds" gates.
- **Weakened** if the top-three score reproduces and the full-list comparison misses any T-28 hold gate, or if the `NumClicks ≥ 6` contrast has sharp seven-rate no higher than the mild seven-rate.
- **Inconclusive** if the workbook hash fails, required columns are missing, or the 2019–2020 subset is the only remaining support and is underpowered.

The 2019–2020 subset cannot rescue or overturn T-28 by itself when it is underpowered.

## Uncertainty and units

The coda is the scoring unit. Uncertainty is grouped by date key. Report leave-one-date-key-out O − E for the top-three and full-list scores. Do not treat clicks, tags or files as independent encounters. Unit labels are descriptive. `UNK` does not count independent whale groups.

## What this cannot show

That a whale planned the coda length. That an annotator closed the coda correctly. That the same pattern holds on new audio. A listener response. A progress-bar check. Independence from earlier uses of these S28V rows.

## Data already examined

Published T-28 page and tables; W04 page; T-28 plan; the later full-list note on the T-28 page; S28V source entry; known-faults row for S28V row order. The workbook itself has not been opened in this audit. No T-28 outcome will be recomputed until this plan is committed.

## Commands, after the plan commit

```sh
D="$HOME/whale-inputs"
python3 tools/originals.py get "$D" 'S28V|DominicaCodas'
python3 -I experiments/w04-peer-ceiling/score.py "$D/S28V/rsos211737_si_002.xlsx" "$D/S01/DominicaCodas.csv"
python3 -I experiments/w04-peer-ceiling/check.py "$D/S28V/rsos211737_si_002.xlsx"
```

The scorer and the checker are written from this plan. The checker does not import the scorer. Expected published reproduction, if the original count is right: 7/19 versus 0.33.

## What could this study detect?

This audit can resolve whether the published arithmetic reproduces and whether the T-28 excess depends on the top-three peer cap or on five-click mild openings. It cannot detect a listener effect, a new-population transfer, or a boundary error without audio. The 2019–2020 survey subset is expected to be below T-28's 10-case floor; a miss there leaves the labelled-survey question unresolved.
