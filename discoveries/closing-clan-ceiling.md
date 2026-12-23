# W01 qualification · Per-clan length split of the matched ending rows

**Track T-193** · parent [W01](closing.md) · owner @Serouce · [PR #193](https://github.com/DenisSergeevitch/whales2human/pull/193)
Synthesizes [#46](https://github.com/DenisSergeevitch/whales2human/pull/46) (W01 by
clan) and [#184](https://github.com/DenisSergeevitch/whales2human/pull/184) (pooled
Pacific length decomposition); related [#93](https://github.com/DenisSergeevitch/whales2human/pull/93)
(ceiling algebra).

## One sentence

On the 129 matched cases, the long subset gives **SH 5/9 vs 1.00** and
**PALI 9/9 vs 9.00**. The SH excess includes **+2** on each of 2007-10-11 and
2008-09-23 and **−1** on 2013-05-22. Splitting the observed totals by length
describes these samples. It does not establish what caused the difference
between clans.

## Why this matters

[#46](https://github.com/DenisSergeevitch/whales2human/pull/46) found W01 beats
same-clan peers in PALI (84/84 vs 74.00) and SH (13/17 vs 5.83) but ties in RI
(17/18 vs 17.00), and labelled this "dialect-specific" (with an RI ceiling
caveat). [#184](https://github.com/DenisSergeevitch/whales2human/pull/184) found
that, pooled across the Pacific, 85% of the advantage is the structural ceiling on
≤11-click codas. This page splits each clan's #46 row by forecast length.
That split describes these samples. It does not establish the cause of the
clan difference.

## What was done

The W01 rule and launch matching are **unchanged** (same clan, same date, up to
three peers at the trigger click number, elapsed within 100 ms, pace within 10 ms).
For each clan the matched advantage is split by the **forecast's** length class:
≤11 clicks (ceiling-trivial, guaranteed hit) vs ≥12 clicks (could fail). This
cleanly partitions each clan's #46 total. [S02](../SOURCES.md#s02-pacific-codas)
Pacific v2; every date already used by launch and #46, so this is an **exploratory
reanalysis, not replication**. Caller-association only; no recipient, hearing or
meaning claimed. Clan is a constant grouping key, never an outcome.

## Results

| Clan | Eligible | Within two | Trivial ≤11 O/n vs E (O−E) | Long ≥12 O/n vs E (O−E) | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| **PALI** | 152 | 141/142 | 75/75 vs 65.00 (**+10.00**) | 9/9 vs 9.00 (**0.00**) | long subset ties peers |
| **SH** | 68 | 42/51 | 8/8 vs 4.83 (+3.17) | 5/9 vs 1.00 (**+4.00**) | long subset +4.00, underpowered |
| **RI** | 67 | 46/51 | 17/17 vs 16.00 (+1.00) | 0/1 vs 1.00 (−1.00) | inconclusive (1 long) |
| REG | 21 | 4/4 | 0/0 | 2/2 vs 1.33 (+0.67) | descriptive |
| FP | 16 | 14/15 | 2/2 vs 1.00 (+1.00) | 0/1 vs 1.00 (−1.00) | descriptive |
| unassigned | 30 | 21/22 | 3/3 vs 3.00 (0.00) | 2/2 vs 2.00 (0.00) | descriptive |

Each row's trivial + long reproduces the #46 total exactly (PALI 84/84 vs 74.00;
SH 13/17 vs 5.83; RI 17/18 vs 17.00), and the pooled sum reproduces #184
(123/129 vs 105.17; trivial +15.17, long +2.67).

### PALI long subset

PALI's long-coda matched set is **9/9 vs 9.00 — an exact tie** on both dates that
have long matches (2000-08-05: 8/8 vs 8.00; 2000-08-06: 1/1 vs 1.00; both `ESP`).
Date-bootstrap 95% CI for the long O−E is **[0.00, 0.00]**. PALI's +10.00 matched
advantage sits in the ≤11-click class. That is a description of this sample, not
a demonstrated cause of the clan difference.

### SH long subset

SH's long-coda matched set is 5/9 vs 1.00 (O−E **+4.00**). The excess includes
**+2.00** on 2007-10-11, **+2.00** on 2008-09-23, +1.00 on 2008-09-25, 0.00 on
2007-10-15 and **−1.00** on `MID` 2013-05-22. It stays positive after removing
the largest date (O−E +2.00). The date-bootstrap 95% CI is **[−1.00, +9.00]**
and spans 0. Only 9 long matched forecasts on 5 dates are available. The frozen
gate label is a point-estimate rule; the interval keeps the uncertainty visible.

## Robustness (descriptive; frozen gates unchanged)

- **Matching sensitivity** (elapsed 50–200 ms, pace 5–20 ms): PALI long O−E stays
  ≈0 at launch tolerances (0.00) and only +0.5…+1.83 at the loosest. Across the
  full grid SH long O−E runs **+1.00 to +6.67**. The matched count also changes,
  so these are nearby tolerances, not the same matched cases.
- **Independent recount** (`w01_clan_ceiling_check.py`, separate implementation)
  agrees on all 26 decisive counts, including the #46 per-clan totals and the #184
  pooled guard.

## What this changes, and what it does not

- **Describes #46's matched rows by forecast length.** On these
  matched cases, PALI long is 9/9 vs 9.00 and SH long is 5/9 vs 1.00. Splitting
  the observed totals by length does not establish what caused the difference
  between clans. A mechanism claim would need clans compared under a common
  length mix on adequately supported independent encounters.
- **Does not withdraw W01 or #46.** All launch and #46 counts are reproduced
  exactly. No biological boundary, word, listener response or translation is
  claimed or ruled out.
- **SH is underpowered.** The long-coda interval spans 0. More independent
  long-coda encounters with blind annotation would be needed
  ([T03](../theories/current/endings.md)).

## Strongest remaining rivals

Clan is confounded with region, era and annotation convention (#46): PALI's long
matches are all `ESP` 2000, SH's are Ogasawara 2007–2008 plus one `MID` 2013. The
length split is descriptive. A reanalysis of identical recordings cannot separate
these from biology.

## Reproduce

Inputs outside the checkout; standard library only; SHA-256 checked. See
[experiments/README.md](../experiments/README.md#w01-clan-ceiling).

```sh
python3 -I experiments/w01_clan_ceiling.py --pacific "$D/S02/pacific_coda_data.csv" \
    --csv experiments/w01-clan-ceiling-by-date.csv --boot 10000 --seed 193
python3 -I experiments/w01_clan_ceiling_check.py --pacific "$D/S02/pacific_coda_data.csv"
```

The first prints `pooled guard PASS`, PALI long 9/9 vs 9.00, SH long 5/9 vs 1.00,
RI `inconclusive`, and the matching-sensitivity grid. The frozen script labels
`ceiling-only` and `genuine long-coda signal` are the pre-registered point-estimate
rules; they are not a causal claim. The second prints `OK: independent recount
agrees on every decisive count.`
