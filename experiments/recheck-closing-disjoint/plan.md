# Plan · Recheck of "Pacific pairs without reuse" (#2656) and three attempts to break it

W01 · re-check of [closing-disjoint](../../discoveries/closing-disjoint.md)
(#2656, @d0kukin, merged 24 December 2026) · owner @aklto
with Claude Code (Opus 5.5) · 25 December 2026 · **exploratory**
(reproduction and sensitivity analysis on spent annotations)

## What I already know

I have read the result page of #2656, its [plan](../pacific-disjoint-plan.md),
the [W01 page](../../discoveries/closing.md) with its per-source counts
and the shared-click audit numbers for S05
([overlap audit](../../theories/failed/overlap-audit.md)). So I know the
headline (71 pairs, +6 to +10; 49 pairs +4 to +8 without Galápagos 2013;
63 pairs +3 to +4 without Ogasawara 2007–08; 41 pairs +1 to +2 without
both) and the date table. I have **not** run `pacific_disjoint.py`,
`disjoint_peers.py` or `closing.py`, and I will not import or copy their
code. I have read the rule text of `closing.py` lines 37–60 and 84–160 to
copy the exact eligibility rules below. I have not computed any of B1, B2
or B3. No dates in S02 or S05 are new to W01; every result here is a
reproduction or a sensitivity check, not a confirmation.

## Inputs

- [S02](../../SOURCES.md#s02-pacific-codas) Pacific coda table v2
  (Hersh, Gero, Rendell, Cantor, Weilgart and colleagues), SHA-256
  `96bbf264…a84acf` as in [inputs.sha256](../inputs.sha256). One row = one
  annotated coda.
- [S05](../../SOURCES.md#s05-birth-encounter) Haifa annotations of the
  July 2023 birth encounter (Project CETI), SHA-256 `a5be2fc8…f1e5b7` as
  in [inputs.sha256](../inputs.sha256). One encounter, 17 recordings.

## Rules (copied from the #2656 plan and the W01 program)

Gaps are in seconds. A row's gaps are its ICI columns in order, blanks as
zero, trailing zeros trimmed.

1. **Opening.** At least eight gaps; each of the first eight ≥ 0.015 − 1e−8
   s; the first two ≤ 0.23 + 1e−7 s. Pace = median of the first six gaps,
   unless the larger of the first two (the first one on ties) is
   ≥ 0.1 − 1e−10 s; then the median of the six gaps right after it. Keep
   pace in [0.030, 0.060]. (From [closing.py `opening`](../closing.py).)
2. **Trigger.** Gap index t (0-based) is the first t ≥ 7 with gap ≥ 0.100 s
   (index 7 is the gap that ends at click nine). No such gap = abstain.
   The forecast is "at most two more annotated clicks": hit if
   (number of gaps − t − 1) ≤ 2.
3. **Peers (counting rival).** Same date, passes rule 1, has at least t+1
   gaps, none of its gaps 7..t is ≥ 0.100 s (it may trigger later).
   |elapsed difference| ≤ 0.100 s, elapsed = sum of gaps 0..t;
   |pace difference| ≤ 0.010 s. Rank by elapsed difference + 4 × pace
   difference, ties by source row; keep the first three. Peer hit: (its
   number of gaps − t − 1) ≤ 2, at the **same** t.
4. **Disjoint bound.** Candidate pair = (forecast row, one of its kept
   peers). Pair score = forecast hit − peer hit (+1, 0, −1). Within each
   date pick as many pairs as possible with no row used twice in any role.
   Fix that number; find the minimum and maximum summed score. Sum over
   dates. I solve it with `scipy.optimize.milp` (binary variable per
   candidate pair, one constraint per row), and check it with a brute-force
   search on every date with ≤ 22 candidate pairs, and with an
   independent maximum-matching count (networkx is not installed, so a
   small augmenting-path matcher I write) for the pair count.
5. **S02 specifics** ([#2656 plan](../pacific-disjoint-plan.md)): floats as
   read by Python, date column as the date, stop if a row reaching nine
   clicks has a nonpositive internal gap. Galápagos 2013 = `loc == GAL`
   and year 2013 from the date; Ogasawara 2007–08 = `loc == JPN_Og` and
   year 2007 or 2008. Removing an effort drops its rows before matching.
6. **S05 specifics** (from [closing.py](../closing.py) and the
   [overlap audit](../../theories/failed/overlap-audit.md)): ICI1–ICI39,
   each rounded to 1e−9 s from its decimal text, trailing zeros trimmed,
   internal zeros kept. Rows must pass rule 1, then gaps are rounded to 7
   decimals and rule 1 is applied again. All rows count as one date
   (2023-07-08). **Shared-time withholding:** click times = TfS + running
   sum of gaps, computed in exact decimals and compared as integer
   nanoseconds within a `Recording`; an eligible row that shares any click
   time with any other row of the same recording is withheld before peers
   are matched (rows of any length can be the "other row").

## Reproduction check (R)

My code must give on S02: 354 eligible, 285 forecasts, 268 hits,
129 matched forecasts with 123 hits against 105.17 expected, 28 matched
dates, 71 disjoint pairs and +6 to +10, then 49 / +4 to +8 (no GAL 2013),
63 / +3 to +4 (no JPN_Og 2007–08), 41 / +1 to +2 (no both), and with every
eligible peer instead of three 79 / +6 to +13. On S05 without withholding:
96 eligible, 84 forecasts, 79 hits, matched 72/76 vs 42.17; with
withholding 74/79 and matched 69/73 vs 38.83. **Any mismatch is reported
as a failure to reproduce**, traced, and shown under both readings.

## Three attempts to break it

The #2656 claim I test: *with each call used once, the side that slowed
keeps a strictly positive minimum of extra endings within two clicks.*

- **B1 · recent-tempo rival.** The slowdown may only mark a call already
  slowing down. Add one peer condition: the gap just before the trigger
  (index t−1) differs by ≤ 0.010 s between forecast and peer. Everything
  else as rule 3 (nearest three after this filter). **Breaks** if the S02
  minimum at maximum size is ≤ 0. Also reported for the no-both-efforts
  set (not a vote).
- **B2 · leave one location out.** For every `loc` value with at least one
  matched forecast, drop all its rows and rematch. **Breaks** if any
  minimum is ≤ 0 (the #2656 plan already required one-date and two-effort
  removals; whole locations across years are a different split).
- **B3 · another collection.** The same bound on the S05 birth encounter
  with shared-time rows withheld, nearest three peers. **Breaks** if the
  minimum is ≤ 0. Secondary (not a vote): S05 without withholding, and B1
  applied to S05.

Verdict: **"survives"** if none of B1, B2, B3 breaks; **"qualified"** if
any one breaks, naming which; a reproduction mismatch is reported first
and decides nothing else. No pairs or an unsolved optimum in a check gives
no verdict for that check.

## Progress bar

Stage **PATTERN**, check **settled** (the counting rival ruled out). This
study **cannot pass it**: every collection here was used for W01, S05 was
among the Caribbean data that chose the two-click allowance, and a
selection bound is not a held-out test. What would pass PATTERN settled is
a strictly positive disjoint minimum against counting **and** recent-tempo
peers on independently annotated encounters not used to choose W01. A
break here (B1 ≤ 0 in particular) would instead be reported as a
qualification of the existing PATTERN note; the level would stay at 3
because W01's held and transferred checks do not rest on #2656.

## Related open work

- #2989 (@loglapa): adding the previous ending to slowdown; one call
  reverses the gain. Different cue (previous call), not a disjoint bound.
- #2902 (@eugeneasib): the warning gap can itself be the cut; audits
  where a call ends, not peer reuse.
- #154 (@belenov-maker): W01 thresholds, start clicks and allowances; no
  disjoint pairs.
- #206 (@metravod): W01 by annotation batch or clan; not disjoint.
- Claimed (unpublished) `w01-birth-rival` uses S05 with a hazard model
  against the T-1177 rival; B3 here is a selection bound with matched
  peers, not a likelihood model.
- [#843](../../theories/current/disjoint-peers.md) did the bound on the
  seven Dominica development dates; B3 uses the birth encounter instead.

## Commands

```sh
D=~/whales-data
python3 -I experiments/recheck-closing-disjoint/recheck.py \
  "$D/pacific_coda_data.csv" "$D/S05/Haifa_annotations.csv"
```

## Notes settled while coding, before any score · 25 December 2026

- S05 rule 6 also keeps the launch check that the first two gaps are
  ≤ 0.23 + 1e−10 s before rounding to 7 decimals
  ([closing.py](../closing.py) line 114).
- The second calculation of the bounds is one lexicographic MILP per bound
  (weight 1000 per pair plus or minus the score) instead of an
  augmenting-path matcher, because a row can be forecast and peer and the
  graph need not be bipartite. Brute force on dates with ≤ 22 candidate
  pairs is kept. Both checks run on R and B1 (S02); B2 and B3 use the
  two-step MILP only.
