# T-2937 follow-up: full-file screening loses fast next marks disproportionately

2026-12-25 · @hey-dmitri with ChatGPT · [PR #2937](https://github.com/DenisSergeevitch/whales2human/pull/2937) · [audit plan](selection-plan.md), frozen in `568a8a5a` before audit counts · [original report](../../theories/current/dialogue-seven-forecast.md).

**Decision: the retrospective overlap screen is outcome-dependent in this spent annotation table.** Neither the earlier forecast weights nor their decisions change. This is a method audit, not a new behavioral discovery or replication. The difference warns against treating the prior +42.04% descriptive initiation gain as a population-level result; it does not establish that the gain itself was caused by the screen or that removing the screen would improve forecasting.

The source and caller ambiguities are unchanged ([S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant; field recordings by DSWP). No independent verified listener data acquired. The parent S19A cases were already scored. [T-490](../../theories/current/three-role-order.md) found that removing marks changes adjacency; [T-258](../../theories/failed/opener-invites.md) found sparse openers; [T-457](../../theories/failed/shared-overlap.md) established that some overlap labels may represent duplicated clicks. Our audit tests a separate risk: excluding a mark because of a *later* mark can change the target distribution even when the acoustic prediction time is unchanged.

## Counts and comparison

On each selected tag/date, truncate the annotation table at the anchor's marked end (start-time cutoff), apply the parent's quality, overlap/near-contact and run rules to that prefix, then assess the immediate next source row as defined in the [frozen plan](selection-plan.md). Only score valid next rows with start after the anchor end and no later than 60 s. H=1 if the immediate row is focal and starts within 5 s; H=0 is another observed event, not a known nonresponse. Full-file retention means the pair appears in the original ending opportunity set (or initiation set for openers). No claim about streaming detection or receipt: even the prefix uses retrospective annotations and the anchor's completed row.

1,867 valid nonfocal anchors. Of these, 446 have newer onsets by issue, 450 overlap another prefix row, 569 lack prior focal history; 402 eligible, 45 of them openers. 37 have no future row and 4 an invalid one; 361 scoreable and 40 openers. All 267 original ending pairs and all 32 original opener pairs match exactly. No missing next row interpreted as silence.

| Subset | H=1 retained / before | H=0 retained / before | Equal-date difference H1 − H0 | 95% date bootstrap | Paired dates | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| All | 102/154 (66.2%) | 165/207 (79.7%) | −22.16 pp | −42.24 to −4.75 pp | 14 | Audit gate met |
| Openers | 5/9 (55.6%) | 27/31 (87.1%) | −38.00 pp | −70.00 to −8.00 pp | 5 | Descriptive only |
| All, exact REC sw061b00 excluded | 81/121 (66.9%) | 116/142 (81.7%) | −22.12 pp | −42.24 to −4.75 pp | 14 | Sensitivity, same direction |
| Openers, same REC excluded | 4/8 (50.0%) | 20/24 (83.3%) | −43.33 pp | −76.67 to −10.00 pp | 5 | Descriptive only |

Primary paired support 207 H0, 154 H1; date differences negative on nine, positive on three, tied on two. Omit largest date 2015-03-02: −22.89 pp. Fixed cutoff −10 pp, interval upper <0, omit-largest <0 and coverage all met. This is a descriptive date bootstrap on repeated records, not a formal causal p-value. In the full annotated opportunities rapid focal share drops from 42.66% to 38.20%; opener share falls 22.50% to 15.63%. The latter has five dates containing both classes, below the six-date minimum and only nine H1 cases. Do not promote it. No changed threshold or new forecast model.

Of 94 lost all-case pairs, 5 are lost because the anchor collides with a newer row, 89 because the next row collides with another valid interval (8 of these are opener pairs). Original cleaning remains defensible for ambiguous acoustic quality; the new count does not validate removed source assignments. Five excluded H1 counterexample pairs are in `selection-result.json` as zero-based source row locators, e.g. 3339→3340 (2014-04-16). Target collisions need not begin by the forecast cutoff. Stratified descriptive counts by five clicks versus other counts also included, without a test or a causal interpretation. The prefix and whole-file screens answer different conditional questions. Do not rescue any of the original seven models by swapping their test cases post-score.

## Replay and independent check

Python 3.12 / NumPy, SQLite; same pinned input named s19a.csv outside the repository (see [README](README.md)). From repo root:

```sh
E=experiments/dialogue-seven-forecast
export OPENBLAS_NUM_THREADS=1
python3 -I "$E/selection_audit.py" "$INPUT_DIR/s19a.csv" > /tmp/selection-result.json
python3 -I "$E/selection_recount.py" "$INPUT_DIR/s19a.csv" /tmp/selection-result.json > /tmp/selection-recount.json
```

Primary result repeated byte-identically, SHA-256 `40eb61b624a0edc5ad15660dcd1f8a9aa6448726e6bb465e274e6bb021b73fcb`.
Independent SQL precomputed conflict pairs and evaluated anchor cutoffs, then matched all 361 and 263 exact opportunity digests and date-level retention counts; parent retention membership uses the earlier independently checked case builder. Independent output SHA-256 `bea27e027d787b9bb6c0d39e457eb4c3cd36a0046d6f38da03131a1ecdcc2e42`. Synthetic future-onset injection 20 ms after anchor end leaves prefix eligibility unchanged yet rejects full-file anchor. This is a method counterexample, not a biological observation.

**Next decisive test:** on independent synchronized recordings, establish when the listener was truly at risk of responding, with continuous detection and caller assignment; classify uncertainty at/after cutoff separately from no reply, keep a complete opportunity funnel, and preregister a sensitivity analysis to differential missingness. The current audit establishes selection dependence on recorded outcomes, not the actual rate of missed codas, effect size or behavioral meaning. No discovery changed.
