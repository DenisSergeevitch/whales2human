# Reproduce the historical click-count inventory

[T-3160 report](../../theories/current/historical-count-clock.md) ·
[Plan at 8340e3c94](https://github.com/ivan-magda/whales2human/blob/8340e3c94e6c26148fe91c4d6e074e476580c7ef/experiments/count-clock-screen/plan.md)
· [Later overlap checks](overlap.md) at fba1b9290
· [#3160](https://github.com/DenisSergeevitch/whales2human/pull/3160)

@ivan-magda with OpenAI Codex. Codex selected the inventory,
implemented both calculations and checked the numerical result.
Use Python 3.12 with openpyxl 3.1.5 for [run.py](run.py).
[check.py](check.py) uses only the standard library. From the repository
root, set D to an external directory. Keep inputs and detailed output
there. No manual decisions or audio downloads are needed.

```sh
mkdir -p "$D"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/Database-for-ship-noise/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx -o "$D/Results.xlsx"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/DominicaCodas.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/codas.csv"
python3 -I experiments/count-clock-screen/run.py "$D" --overlap --details > "$D/inventory.txt"
grep -Ev '^(pair|inventory)' "$D/inventory.txt"
python3 -I experiments/count-clock-screen/check.py "$D" "$D/inventory.txt"
```

Both programs verify SHA-256. The private inventory includes day totals
and recording locators for each qualifying ordered pair. Under each
rule the date lines give recording groups and unique directed pairs
on the date. The rule summary counts directed pairs separately in
each recording. The pooled-day check changes the grouping. The
free-assignment check draws from the same pool for both roles, requiring
a second copy if a count is spent as both cue and return.

The second program reads the underlying worksheet XML. An incoming
count favors the return over the prior exactly when it lies strictly
on the return's side of their midpoint. Check whether the extreme
eligible counts give different answers. Compare all qualifying pairs
in the primary and overlap runs with the detailed log. Independently
enumerate combinations of dates and pairs instead of the first
program's recursion over unused callers. Expect pair occurrences,
dates, then the largest subset with disjoint dates and callers.

```text
primary 23 8 6
check_roster 15 6 3
check_mapped 12 4 3
check_retained 4 1 1
check_fragment 0 0 0
```

## Scope and credits

- Primary [S82R](../../SOURCES.md#s82r-recording-identifiers), Diamant,
  Gruber, Gero and Beguš (2026), allcodas keys 1–4930 at 3c0fe9d.
  [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024),
  Project CETI, 7228c8e, for consistency and clip references.
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant (2026), aab40e2, later wearer codes only.
  All three use Dominica Sperm Whale Project fieldwork. Separate
  dataset permissions unclear. Use the original links.
- [S07](../../SOURCES.md#s07-wham-clips), Paradise et al. (2025),
  DSWP, CC BY 4.0, a2e5d6d. Reuse only the derived [T-1011 locators](../s07-join-audit/clip-rows.csv)
  by @egbred and [T-486 groups](../borrow-links.csv) by
  @yes-i-like-pina-coladas. This checks published metadata, without
  verifying the audio again. No source rows or clip times redistributed.
