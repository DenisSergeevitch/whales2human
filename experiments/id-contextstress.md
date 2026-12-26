# A change of sign depends on which dates lose the unit restriction

[Plan d14d4cbe6](id-contextstress-plan.md) · [Code](id_contextstress.py) · [All 56 scenarios including errors and joint losses](id-contextstress.csv)

With the same 4,116 predictions as calfbounds, relaxing membership only on the six dates with several S24G units **permits a loss against own type**. Peer type still leads global search by at least 23 hits. With relaxation on dates where photographs include a different unit, a single feasible assignment can put peer behind both. These are possible outcomes under assumptions. Photographs alone establish neither the source nor even simultaneous presence at the coda.

Peer uses other calls on the same day to route a query to a unit. Own uses the query alone. Global searches without unit routing. All use the same predicted type and prior-day name templates. Peer, own and global issue 315, 483 and 403 offers. These are retrospective batches.

| Restriction lifted on | Zero rows (days) | Peer minus own hits | Peer minus global hits | Peer minus own wrong | Peer minus global wrong |
|---|---:|---:|---:|---:|---:|
| No dates |0|22 to 25|54 to 66|−193 to −190|−154 to −142|
| Several S24G units |467 (6)|−27 to 31|23 to 82|−199 to −141|−170 to −111|
| Other unit in mapped photos |1,081 (23)|−67 to 36|−14 to 141|−204 to −101|−229 to −74|
| No mapped photo units |55 (2)|22 to 25|50 to 66|−193 to −190|−154 to −138|
| Mixed photo cluster |290 (8)|17 to 30|34 to 106|−198 to −185|−194 to −122|
| Union |1,136 (25)|−67 to 36|−18 to 141|−204 to −101|−229 to −70|

Even in the union, peer must make fewer errors than both because it issues fewer names. Under fully unrestricted truth including the four five-digit cases the global error difference can reach +47. The intervals are exact marginal extrema under independent choices of one truth per row. Their endpoints need not occur jointly. To check joint losses the code retains attainable pairs of hit differences undominated in both minima after each row. Direct discordant offer counts verify both extrema. This supplies no probabilities or independent replications.

**Sensitivities.** The date rule releases all zeros on a day when any zero-bearing unit meets the condition. Limiting the photo rule to the 1,049 flagged rows gives −67 to 35 and −13 to 133, still allowing joint loss. Merging F and U for exposure and feasible membership leaves the main date intervals unchanged except mixed clusters, now 124 rows on five dates with 17 to 25 and 42 to 101 hits. No model was retrained.

Of 84 extra S01 labels, two were qualified and 82 uniquely matched four-digit labels. None of those 82 lies in the enrolled name set and 31 rows receive an offer. Fixing them as hypothetical truths leaves the mixed-date hit ranges at −14 to 31 and 26 to 82. The union gives −54 to 35 and −15 to 140, still permitting joint loss. This reuses annotations on the same recordings. The remaining zero rows and four five-digit cases retain their recorded-unit constraint outside the specified release. Pooled names are never enrolled.

## Local replay

Use the Gero, Whitehead and Rendell [S24G workbook](../SOURCES.md#s24g-identity-cues), [S01](../SOURCES.md#s01-dominica-dialogues) and sibling artifacts calfbounds dc0034e52 and contextunit 28086b731. The latter uses Konrad et al. photographs and a roster with incomplete coverage. Input hashes are checked. The frozen replay writes only to a temporary directory.

```sh
python3 -IB experiments/id_contextstress.py ../inputs experiments/id_calfbounds.py experiments/id-contextunit-days.csv
git diff --exit-code -- experiments/id-contextstress.csv
```
