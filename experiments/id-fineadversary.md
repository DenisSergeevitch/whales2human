# Three outsider errors survive every tied alignment

All 6,912 combinations retain **the same 13 hits** and at least three false offers among 34 calibrated unmixed comparisons. The [earlier bounds](id-audioguardfinebound.md) already guaranteed those slots. This exploratory #2540 replay establishes joint attainability. The minimum falls from five errors under the [five common policies](id-finepolicy.md) to three when each clip can resolve its own alignment ties.

Queries 241, 243 and 244 always receive 5561 against references 201 and 204. All three carry catalogue label 5560, absent from that pair. The references are the same February 2 clips every time. The 13 hits reuse just two queries, six on 216 and seven on 235. No represented query receives a wrong name. All errors are outsider offers of 5561 on three or four query clips.

| Hits | Errors | Holds | Assignments | Fewest clips changed from high/high |
|---:|---:|---:|---:|---:|
|13|3|18|864|1|
|13|4|17|1,152|2|
|13|5|16|2,016|0|
|13|6|15|2,304|1|
|13|7|14|576|3|

The [eight attainable patterns](id-fineadversary-patterns.csv) explain why four variable slots do not give 16 patterns. Query 235 changes together against 201/204 and 203/204. Selecting [lag row](id-audioguardfineties-lags.csv) 206 for clip 235 alone removes both original errors while preserving its hits. Queries 243 and 244 can each also fail against 201/206. Changing 170, 243 and 244 to rows 133, 223 and 225 reaches seven errors. These [witnesses](id-fineadversary-joint.csv) describe sensitivity. The counts supply no probabilities for alignments.

## Scope and replay

Of 69 unmixed slots, 14 on February 1, nine on February 2 and 12 on February 3 lack two eligible earlier calibration dates. The remaining six query clips all come from February 3, 2005. Of 109 screened triples, 23 enter at least one of 13 calibration groups after component exclusions, using February 1 and 2. Across histories and tests, 18 clips have one choice, eight have two and three have three. Each clip keeps one lag throughout. All active center choices have distinct lags within clip.

The [script](id_fineadversary.py) verifies frozen input hashes, recomputes cutoffs for every combination and checks [slot outcomes](id-fineadversary-slots.csv) against prior bounds. Separate scalar replay verifies every witness and every published policy including the original implementation check. Follow the [plan](id-fineadversary-plan.md) and obtain the [three replay tables](id-fineminimal.md#replay). Python 3.11.6 with NumPy 2.4.6 prints 6,912 lag vectors, 6,912 center choices and eight patterns.

```sh
python3 -IB experiments/id_fineadversary.py ../inputs
```

This reuses [S07](../SOURCES.md#s07-wham-clips) clips and [S01](../SOURCES.md#s01-dominica-dialogues) catalogue labels from Paradise et al., Sharma et al. and the Dominica Sperm Whale Project. One date and a repeated reference pair cannot validate emitter identity or a population error rate. Independent reference recordings and source verification on another encounter would test transfer. @alitsvin with Codex.

[Pulse profile agreement](id-finefusion.md) keeps all three persistent false offers and 11 of 13 correct ones. [Click spectrum agreement](id-finechannel.md) keeps two false offers and eight correct ones. The comparison uses six query clips on one date.
