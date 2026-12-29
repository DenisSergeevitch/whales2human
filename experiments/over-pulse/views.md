# Nine held views cover six candidate events

The [recount](views-plan.md) leaves the [primary conclusion](plan.md) intact. Giving each covered group one vote split equally among eligible views, pulses recover 5/6, timing 6/6 and the tracker 1/6. On sw091 pulses recover 2/3 and timing 3/3. Both recover 3/3 on sw119. Three groups have two eligible views. Neither the reference partitions by merged click index nor correctness disagrees between these views. No held rule ties.

| Date | Views | Groups | Missing / partial / complete | Covered groups per 600 s block, sorted |
|---|---:|---:|---:|---|
| sw090 development | 56 | 28 | 3 / 5 / 20 | 1 1 2 2 4 6 9 |
| sw091 held | 7 | 4 | 1 / 0 / 3 | 1 2 |
| sw119 held | 6 | 3 | 0 / 2 / 1 | 1 2 |

On sw090 only, six covered groups mix right and wrong pulse outcomes, one includes a pulse tie and one mixes right and wrong timing outcomes. No reference partitions conflict. Equal-group credit is 74% for pulses, 14% for timing and 8% for the tracker, counting abstention as zero.

We joined different tags within 0.3 s on the [#3479 clock](../hear-overlap-crossview/run.py) before pulse exclusions. No component crosses a block, repeats a tag or spans more than 0.3 s. Proximity can merge distinct overlaps or miss repeated views. Four occupied held blocks across two reused dates give little evidence for transfer. These counts establish neither independent events nor caller identity.

Run `python -IB experiments/over-pulse/views.py /path/to/retagged.csv` with [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant using Dominica Sperm Whale Project recordings. An optional second argument selects the pinned split.py. [Aggregate counts](views.csv) include coverage before and after exclusions.
