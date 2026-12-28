# Pulse profile agreement retains all three persistent errors

The calibrated [cosine rule](id-audiopeakcut.md) agrees with the [five alignment rules](id-fineconsent.md) on every [persistent outsider error](id-fineadversary.md). On February 3, 2005, queries 241, 243 and 244 all receive 5561 against references 201/204. Their catalogue label 5560 is absent. Requiring cosine agreement costs two correct unmixed offers and 35 correct broad offers after five-way agreement.

| Panel and day | Rule before cosine veto | Correct before → after | Errors before → after | Member refusals before → after | Answered clips before → after |
|---|---|---:|---:|---:|---:|
| Broad Feb 3 | Original fractional | 600 → 544 | 0 → 0 | 347 → 403 | 16 → 12 |
| Broad Feb 7 | Original fractional | 15 → 6 | 0 → 0 | 20 → 29 | 2 → 1 |
| Broad Feb 3 | Five | 374 → 348 | 0 → 0 | 573 → 599 | 10 → 9 |
| Broad Feb 7 | Five | 15 → 6 | 0 → 0 | 20 → 29 | 2 → 1 |
| Unmixed Feb 3 | Original fractional | 13 → 11 | 5 → 4 | 0 → 2 | 5 → 5 |
| Unmixed Feb 3 | Five | 13 → 11 | 3 → 3 | 0 → 2 | 5 → 5 |

On the 1,753 broad slots, cosine alone gives 794 hits, ten wrong member names and 300 false outsider offers. It removes 65 of 615 original fractional hits via 59 refusals and six conflicting names. With five-way agreement all 35 losses are refusals. On the 34 separately calibrated unmixed slots, cosine alone gives 11 hits and 19 outsider errors. It withholds both hits on 216 against 203/204 and 203/206 and one original false offer on 235 against 203/204. That error was already absent under five-way agreement. See [query totals](id-finefusion-summary.csv) and [original lag errors](id-finefusion-errors.csv).

## Equal-volume comparison

Within each date and reference pair the joint issue count sets an offline quota. Select among already issued answers using shortest original fractional distance, highest cosine or uniform thinning of the corresponding lag rule. Fractional weights split ties. The [paired controls](id-finefusion-controls.csv) show no hit advantage over either lag control.

| Panel and lag base | Joint issues | Joint hits | Nearest lag hits | Random lag expected hits | Top cosine hits |
|---|---:|---:|---:|---:|---:|
| Broad original | 550 | 550 | 550 | 550 | 504 |
| Broad five | 354 | 354 | 354 | 354 | 329 |
| Unmixed original | 15 | 11 | 11 | 11 | 10 |
| Unmixed five | 14 | 11 | 11 | 11 | 9 |

No unmixed pair retains only some lag offers. Both variants drop all lag offers on two of 13 pairs. Broad thinning is partial in 30 of 185 date/pair groups for original and 16 for five, all on February 3, all without lag errors. Thus there is no within-group test of selecting hits over errors among lag offers. This limits the [planned comparison](id-finefusion-plan.md). The panels overlap, use supplied timing and share pulse windows between methods. New dates and pairs with both outcomes are needed before assessing transfer. Catalogue agreement cannot verify the emitter.

Run `python3 -IB experiments/id-finefusion.py` from the repository root. The [code](id-finefusion.py) checks hashes of [cosine](id-audiopeakcut-slots.csv) and [fractional](id-finepolicy-slots.csv) tables and exact slot coverage. It uses the original alignment for cosine throughout. @alitsvin with Codex, T-2540 replay of derived S01/S07 decisions.
