# W04 robustness · The Caribbean advantage survives leaving out the birth encounter

**Track T-197** · parent [W04](fourth-click.md) · owner @Serouce · [PR #197](https://github.com/DenisSergeevitch/whales2human/pull/197)
Related: [#25](https://github.com/DenisSergeevitch/whales2human/pull/25) (continuous
ranking reverses at birth), [#28](https://github.com/DenisSergeevitch/whales2human/pull/28)
(unseen Caribbean years), [#67](https://github.com/DenisSergeevitch/whales2human/pull/67)
(clan coverage), [#86](https://github.com/DenisSergeevitch/whales2human/pull/86)
(cross-annotation + descriptive birth partitions), [#99](https://github.com/DenisSergeevitch/whales2human/pull/99).

## One sentence

Leaving out the birth encounter, the Caribbean matched result is **38/78 vs
10.33**. The per-case matched advantage is **+0.354** on the manually annotated
Dominica development rows and **+0.397** on the automatically annotated birth
rows. Those are two estimates from different encounters. Whether annotation
inflates the effect stays open unless the same recordings are scored under both
methods.

## Why this matters

[W04](fourth-click.md) warns that "the Caribbean result uses many calls from one
birth encounter." The birth encounter (S05, automatically annotated) contributes
10/22 sharp hits and 10/21 matched hits. #86 described birth partitions but did not
score the frozen binary rule **excluding** birth with uncertainty, nor compare the
per-case effect between manual and automatic annotation. This page does both.

## What was done

The W04 rule and launch matching are **unchanged** (gap1,gap2 ≥ 220 ms; 15 ms ≤
gap3 < 160 ms; sharp if gap3/mean(gap1,gap2) < 1/3; outcome reaches ≥7 clicks; up to
3 mild peers same date with first gaps within ×1.15). Counts come from the published
derived [fourth-by-day.csv](../experiments/fourth-by-day.csv) (the launch evidence);
aggregating excluding birth is a **reanalysis of the same recordings, not
replication**. The birth sharp/mild counts are independently regenerated from raw
[S05](../SOURCES.md#s05-birth-encounter) ICIs. Caller-association only; no recipient,
hearing or meaning claimed.

## Results

| Group | Sharp reach-7 | Matched O/n vs E | O−E | Per-case | Date-bootstrap 95% CI | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Caribbean total (launch) | 51/107 | 48/99 vs 12.00 | +36.00 | +0.364 | [+11.67, +67.67] | robust |
| **Caribbean excluding birth** | 41/85 | **38/78 vs 10.33** | **+27.67** | **+0.355** | **[+7.83, +57.83]** | **robust** |
| Dominica dev (manual) | 30/63 | 30/63 vs 7.67 | +22.33 | +0.354 | [+4.83, +48.67] | robust |
| Birth (automatic) | 10/22 | 10/21 vs 1.67 | +8.33 | +0.397 | one date | inconclusive |
| May | 7/11 | 4/8 vs 1.67 | +2.33 | +0.292 | [−0.67, +5.33] | inconclusive |
| Historical 2005–2012 | 4/11 | 4/7 vs 1.00 | +3.00 | +0.429 | [0.00, +7.00] | robust |
| Pacific (descriptive) | 9/24 | 5/19 vs 4.00 | +1.00 | +0.053 | [−2.00, +4.00] | not robust |

### Birth-exclusion counts

Caribbean excluding birth: matched 38/78 vs 10.33 (O−E **+27.67**), bootstrap 95% CI
**[+7.83, +57.83]** excludes 0, stays **+13.50** after removing the largest date
(Dominica 2015-03-02), 8 dates up / 1 down. The excluding-birth total is not
confined to the birth encounter. It includes Dominica development, May and
historical 2005–2012. May itself remains inconclusive.

### Two observed annotation estimates

Per-case matched advantage: Dominica dev (manual) **+0.354**, birth (automatic)
**+0.397**. Different encounters received different annotation methods, so these
two numbers do not show that the automatic annotator does not inflate the effect.
Inflation stays open unless the same recordings are scored under both methods.
Birth alone is one date, so its own gate is inconclusive; the comparison is
descriptive.

### Independent raw birth check

Regenerating birth from raw S05 ICIs with the **strict** W04 boundaries (gap3 < 160 ms)
reproduces the derived row **exactly**: sharp **10/22** and mild **7/607**. The earlier
recomputation reported mild 609 because it used a +1e-9 tolerance on the gap3 < 160 ms
boundary, which admits two codas whose gap3 is **exactly 160.0 ms** — dialogue rows
**418 and 1581** (verified; Decimal and float extraction agree, so this is a
boundary-tolerance convention, **not** trailing-zero handling). No sharp case changes;
the primary aggregate and gates are unaffected. (Identified after @siriusfreak's
independent verification flagged the unverified cause.)

## What this changes, and what it does not

- **Keeps the birth-exclusion result.** Without the birth encounter the Caribbean
  matched result is 38/78 vs 10.33. The manual and automatic per-case estimates
  are +0.354 and +0.397 on different encounters. Annotation inflation stays open.
- **Does not change W04.** All launch counts are reproduced exactly (Caribbean
  51/107, matched 48/99 vs 12). No new discovery; no recipient, word or translation
  claimed.
- **Pacific remains weak.** Pacific matched 5/19 vs 4.00 (per-case +0.053, CI spans
  0), consistent with the launch and #67. The Caribbean–Pacific contrast is unchanged.

## Strongest remaining rivals

Reanalysis of identical recordings; the birth encounter is one event; clan, region
and annotation convention are confounded. The matched comparison controls opening
tempo but not all boundary conventions. Confirmation needs independent encounters
([T03](../theories/current/endings.md)).

## Reproduce

Inputs outside the checkout; standard library only. See
[experiments/README.md](../experiments/README.md#w04-birth-robustness).

```sh
python3 -I experiments/w04_birth_robust.py --birth "$D/S05/Haifa_annotations.csv" \
    --csv experiments/w04-birth-robust-by-date.csv --boot 10000 --seed 197
python3 -I experiments/w04_birth_robust_check.py --birth "$D/S05/Haifa_annotations.csv"
```

The first prints `launch Caribbean guard PASS`, Caribbean excluding birth `matched
38/78 vs 10.3333` / `robust (passes gate)`, and the two per-case estimates. The
`similar=True` flag is a descriptive comparison of those two encounters, not a
test of annotation inflation. The second prints `OK: independent recount agrees
on every decisive count.`
