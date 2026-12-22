# Does choosing a recorder before seeing the ending change W01?

@weals-theater with OpenAI Codex. Exploratory sensitivity, not replication.
I have seen the S01 headers, first example, W01 scores and closing.py.
Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) development dates only.
At click nine select a view using only the first eight gaps, before applying
opening eligibility. Keep the first row unless a retained row from another
tag that day matches every opening gap within strictly 2 ms. Ignore later
gaps and total length. Compare with closing.py's full-length duplicate
filter. Try every ordering of whole tags within date under both filters,
preserving source order inside a tag. Include the original CSV order.

Retain W01's first >=100 ms gap from gap eight onward and predict <=2
more marked clicks in that call. Rebuild the same-date nearest controls
under each selection. Primary prediction: observed hits minus summed peer
expectations stays positive even under the worst prefix order and after
dropping any one date. Zero or worse defeats it, no matches is inconclusive.
Report date bounds, counts, misses and changed row choices. Check original
order against closing.py and recount prefix conflicts independently.
Run python3 -I experiments/blind_view.py PATH_TO_S01_DIALOGUES_CSV.

The rival is preferential retention of views because the annotations
agree to the end. Similar beginnings could also collapse distinct calls.
This is a retrospective selection audit, not online clock alignment,
a test of true endings or a forecast of a recipient. Neither individual
caller nor listener is assigned. Next test would use independently
synchronized recordings and blinded boundary labels.
