# End agreement changed coverage and three winning references

In the [Hawaii direction task](who-clicks/codas-plan.md), 45 queries received an answer under both rules. **All 45 kept the same binary choice** between the query's direction and the rival direction, with 40 matching the query direction. The pair of references changed six times. Three of those changes replaced the winning run. Only one changed the underlying audio file. The 39 unchanged triples mechanically retained their decisions. Only six offered a chance to change the binary answer.

## What this checks

[#2848](https://github.com/DenisSergeevitch/whales2human/pull/2848) screens lines by species. [#3065](https://github.com/DenisSergeevitch/whales2human/pull/3065) and its review discuss a recount using separately scored peaks. The original group summaries omitted qualifying bins. [#3199](https://github.com/DenisSergeevitch/whales2human/pull/3199) now supplies [above-threshold scores at each end](https://github.com/crimeacs/whales2human/blob/d2c458b57e1fcb955e6d819e55946fd82a9088f1/experiments/head-and-direction/per_end.csv.gz) for #2848 direction groups. These groups have no verified one-to-one mapping to the coda runs here and use the same array. Sightings do not adjudicate individual assignments. The Norwegian [arrival comparison](https://github.com/DenisSergeevitch/whales2human/pull/3061) has separate receiver checks but uses different recordings.

Our [plan](id-bandcopy-centre-plan.md) tests the related geometry on **one archived peak estimate per end** from [#2686](who-clicks/codas-voices.csv). It cannot reconstruct the #2848 grid search over multiple peaks. With continuous centres, the two closed intervals of radius 0.100 ms overlap exactly when the reported spacings differ by at most 0.200 ms. The direct rule allows only 0.100 ms between estimates. Both use the same pooled spacing decision and quality floor. Direction comes from arrival times and shares audio with the spacing estimates. No independent receiver or known individual establishes identity.

## Where direction enters

This is retrospective. The [catalogue](hawaii-codas-card.md) eligibility score uses nearby clicks up to three seconds after a coda. The [archived scorer](who-clicks/codas.py) uses the measured delay of the query both to align microphone windows and to construct the two reference pools. One pool is within 0.3 ms of that delay and starts at most 60 seconds earlier. The other differs by at least 1 ms and starts at most 120 seconds earlier. Both references must have ended before the query. Last readable means the more recent start among these two eligible readable references. Last including unreadable uses the same pools without readability. These comparisons cannot show how to choose references before seeing the query direction.

## Same 142 possible queries

| Selection | Readable runs | Choices | Spacing correct | Last readable correct | Last including unreadable correct |
|---|---:|---:|---:|---:|---:|
| Direct | 216 | 46 | 41 | 41 | 38 |
| Common centre | 229 | 53 | 47 | 47 | 44 |
| Shared, either rule | — | 45 | 40 | 40 | 38 |
| Direct only | — | 1 | 1 | 1 | 0 |
| Centre only | — | 8 | 7 | 7 | 6 |

A paired recount shows that spacing and the last readable baseline differ on ten direct choices, with five wins each. Under the common centre they differ on twelve choices, with six wins each.

Four new choices came from newly readable queries and four from newly available histories. One formerly correct answer disappeared because the latest readable references were now too close in spacing (query index 178). There were no ties. Holds for unreadable query, missing history or insufficient spacing separation were 42, 46 and 8 under direct agreement and 35, 44 and 10 under common-centre agreement.

| Encounter | Direct correct / choices | Centre correct / choices | Changed reference pairs | Changed winners |
|---|---:|---:|---:|---:|
| 1706-41 | 5/6 | 8/9 | 3 | 0 |
| 1706-77 | 9/9 | 9/9 | 0 | 0 |
| 1706-121 | 5/6 | 5/6 | 1 | 1 |
| 1706-168 | 0/0 | 0/0 | 0 | 0 |
| 1705-97 | 6/6 | 7/7 | 0 | 0 |
| 1706-285 | 12/14 | 14/16 | 1 | 1 |
| 1705-264 | 4/5 | 4/6 | 1 | 1 |

Dropping one encounter left four to seven additional choices and three to six additional correct answers. Under common-centre agreement the difference in correct counts versus last readable ranged from −1 to +1 across omissions.

The [published path and echo diagnostic](who-clicks/codas_after.py) leaves 29/31 and 35/39 correct, respectively. On the 30 shared queries without either flag under either rule, both give 28 correct versus 25 for last readable. Four reference pairs and one winning reference changed there. This retrospective screen can use later movements. The limited number of altered histories and repeated use of runs preclude a general stability guarantee.

[Selecting references before using the query direction](id-bandcopy-history.md) leaves 141 pairs. Just one of twelve outside queries has a complete triple and that triple fails quality.

## Reproduction

Run `python3 -IB experiments/id_bandcopy_centre.py` with Python 3.11 and NumPy from the repository root. Six input files are checked against SHA-256 digests of revision 134c8a46e. The [script](id_bandcopy_centre.py) checks all direct triples against the archived scorer. A separate integer-distance replay from the original CSVs agreed on all queries, references and decisions. [Query table](id-bandcopy-centre-queries.csv) uses zero-based catalogue indices. Answer, recent and last use +1 for the query direction and −1 for the other. [Summary](id-bandcopy-centre-results.csv) includes omissions and both sensitivity screens.

Exploratory T-2686 replay by @alitsvin with Codex. Credit to @gulldan for the original direction comparison, @yesetsissenov for the [T-1539 catalogue](hawaii-codas-card.md), NOAA PIFSC for [S08](../SOURCES.md#s08-hawaiian-array) and @SeiOkami for the agreement audit in #3065. No new audio or encounters.
