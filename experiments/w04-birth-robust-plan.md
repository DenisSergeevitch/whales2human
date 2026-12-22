# Plan · Is the W04 Caribbean advantage robust to leaving out the birth encounter?

Status: **frozen before scoring.** Owner @Serouce. Parent
[W04](../discoveries/fourth-click.md). Related, not duplicated:
[#25](https://github.com/DenisSergeevitch/whales2human/pull/25) (continuous ranking
reverses at birth), [#28](https://github.com/DenisSergeevitch/whales2human/pull/28)
(frozen rule on unseen Caribbean years), [#67](https://github.com/DenisSergeevitch/whales2human/pull/67)
(clan coverage), [#86](https://github.com/DenisSergeevitch/whales2human/pull/86)
(cross-annotation reproduction + descriptive birth partitions),
[#99](https://github.com/DenisSergeevitch/whales2human/pull/99) (gap patterns vs span).

## The question

W04's own page warns: "The Caribbean result uses many calls from one birth
encounter." The birth encounter (S05, **automatically** annotated) contributes
10/22 sharp hits and 10/21 matched hits. #86 described birth partitions but did not
score the frozen binary rule **excluding** birth with uncertainty, nor compare the
per-case effect size between **manual** (Dominica development) and **automatic**
(birth) annotation.

**Hypothesis.** The Caribbean W04 advantage is not an artifact of the single birth
encounter or of its automatic annotation: excluding birth it stays clearly
positive, and the per-case matched advantage is similar under manual and automatic
annotation.

## Fixed design (decided before scoring)

| Setting | Choice |
| --- | --- |
| Rule | Unchanged W04: gap1,gap2 ≥ 220 ms; 15 ms ≤ gap3 < 160 ms; sharp if gap3/mean(gap1,gap2) < 1/3; outcome reaches ≥7 clicks. |
| Comparison | Launch matching: up to 3 mild peers per sharp case, same date, both first gaps within ×1.15, ranked by summed squared log differences of the two gaps; expectation = sum of peer fractions reaching seven (stored in sixths). |
| Source of counts | The published derived [fourth-by-day.csv](fourth-by-day.csv) (the launch evidence). Aggregating it excluding birth is a reanalysis of the same recordings, not replication. |
| Independent raw check | Regenerate the birth sharp/mild classification and reach-seven counts directly from [S05](../SOURCES.md#s05-birth-encounter) raw ICIs (Decimal rounding as in closing.py) and confirm they match the derived birth row (22 sharp / 10 seven; 607 mild / 7 seven). |
| Caller / recipient | Producing whale; no identity in these tables. **No recipient claim.** |
| Split | By recording date. Rule frozen, nothing fit. |

### Groups scored

- **Caribbean total** (reference): Dominica + May + birth + historical.
- **Caribbean excluding birth** (primary): Dominica + May + historical.
- **Manual vs automatic:** Dominica development (manual) per-case matched advantage
  vs birth (automatic) per-case matched advantage.
- Pacific and Galápagos reported descriptively (small).

### Score and frozen gates

Matched O/n vs expected E (sum of `expected_sixths`/6). Let D = O−E.

- **Robust to birth exclusion** if excluding-birth D ≥ 3, O ≥ 2E, and D stays > 0
  after removing the single largest date, with more dates up than down.
- **Birth-driven** if excluding-birth D ≤ 1 or O ≤ 1.25E.
- **Inconclusive** otherwise.
- Manual-vs-automatic: report both per-case advantages (D/n); "similar" if both
  ≥ 0.30 and within 0.20 of each other (descriptive, not a gate).

Gates fixed now; none relaxed after scoring.

## Data already examined (exploratory scouting, labelled)

Before freezing I scouted structure and ran one exploratory raw classification:
S05 birth sharp 22 / reach-seven 10, mild 609 / 7 (mild differs by 2 from the
derived 607 due to trailing-zero handling; sharp matches exactly). S01 Dominica raw
sharp 68 / 35, mild 381 / 19 (differs from the derived 63/30, 368/18 because the
launch removes disputed duplicate views and reconstructs row 110 from WhAM). The
primary analysis therefore uses the published derived counts; the raw check is
limited to birth, where no manual reassignment is involved. These are exploratory;
the gates above are fixed independently.

## Verification plan

- `experiments/w04_birth_robust.py` aggregates fourth-by-day.csv into the groups,
  prints matched O/n vs E, per-case advantage, date breakdown, leave-largest-date-out,
  date-bootstrap CI and the frozen verdict; regenerates birth counts from raw S05.
- `experiments/w04_birth_robust_check.py` is a **second implementation** (own CSV
  aggregation and own raw birth parser; imports neither the analysis nor closing.py)
  that must agree on every published count.
- Inputs outside the checkout; only derived aggregates and scripts committed.

## Addendum after review (cause of the mild discrepancy corrected)

The exploratory scouting above attributed the 609-vs-607 mild difference to
"trailing-zero handling". @siriusfreak's independent verification (PR #197) correctly
noted the scripts did not establish that cause. Investigation confirmed it is **not**
trailing-zero handling (Decimal and float extraction give identical 609): it is a
**boundary-tolerance convention** at gap3 = 160 ms. The strict W04 rule (gap3 < 160 ms)
reproduces the derived 607 exactly; a +1e-9 tolerance admits two codas with gap3 exactly
160.0 ms — dialogue rows **418 and 1581**. The scripts now use the strict boundary and
report these rows. No gate, sharp count, primary aggregate or verdict changed.
