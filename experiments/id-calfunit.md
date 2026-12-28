# Removing the supplied unit costs 74 correct names

[Plan c278d6632](id-calfunit-plan.md) · [Coverage and day omissions](id-calfunit-summary.csv) · [Paired outcomes](id-calfunit-pairs.csv) · [Code](id_calfunit.py)

On 1,537 named queries, hiding the social unit while keeping the
same predicted type reduces hits from 139 to 65 and increases errors
from 85 to 111. **59 of the 111 wrong suggestions come from other
units.** Across 38 single evaluation-day omissions the loss is
53–75 hits and the increase is 17–38 errors. The planned criterion
fails. Hiding only the type with unit supplied had cost four hits
([#2500](https://github.com/DenisSergeevitch/whales2human/pull/2500)).
These contrasts use the same previously examined S24G calls.

| Unit | Type | Named hits | Wrong within / across | First-day wrong | Pooled wrong | All issued |
|---|---|---:|---:|---:|---:|---:|
| Supplied | Manual |143|85 / 0|11|4|258|
| Supplied | Predicted |139|85 / 0|11|5|247|
| Supplied | Merged |197|138 / 0|13|46|421|
| Hidden | Manual |69|56 / 49|21|27|433|
| Hidden | Predicted |65|52 / 59|20|8|403|
| Hidden | Merged |164|95 / 111|27|31|795|

The 242 first-day calls are a subset of named queries. Pooled means
160 calls labelled 6070/6068. Neither ID is enrolled. Of 20 first-day
and eight pooled wrong suggestions under hidden unit and predicted
type, 11 and five respectively cross units. The first nine pooled
calls all receive abstentions. Omitting one date leaves three to
12 extra first-day errors and zero to three extra pooled errors.

## Where the losses arise

* Of 139 previously correct suggestions, 62 remain correct, five
  switch units and 72 become abstentions. A larger gallery can put
  a closer rival beside an existing template and shrink its radius.
* Another 242 named queries gain two or more candidates for the first
  time. Three receive correct names, 35 cross-unit errors, one a
  within-unit error and 203 abstentions.
* Across the 1,537 named queries, hiding both inputs yields 176
  suggestions, four invalid rows, 33 missing routes, 356 small rosters
  and 968 radius or tie refusals.

**All 4,116 queries enter before scoring.** The 403 global routed
suggestions include 219 on 2,415 zero-ID calls and four five-digit
labels combined. Of these 219, 208 disagree with recorded unit.
These are metadata mismatches with unknown correctness. The CSV's
wrong fields count only named and pooled errors. In the pairs table
unit comparisons run supplied to hidden. Routing comparisons run
the indicated baseline to predicted type at fixed gallery scope.

## Replay and limits

Use the verified Gero, Whitehead & Rendell [S24G workbook](../SOURCES.md#s24g-identity-cues)
from the Dominica Sperm Whale Project. Strictly earlier days fit
centroids and name templates. Final click boundaries are supplied.
All restricted baselines are checked against #2500. A separate direct
membership calculation verifies global routed counts. These catalogue
labels do not independently establish the emitter. A next test could
infer unit from other unlabelled calls, separating mixed-unit dates.

```sh
python3 -IB experiments/id_calfunit.py ../inputs
git diff --exit-code -- 'experiments/id-calfunit-*.csv'
```
