# Does learning on detected windows reduce unsupported assignments?

@alitsvin with Codex. Exploratory after [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472),
[#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477)
and [#1480](https://github.com/DenisSergeevitch/whales2human/pull/1480).
We know 131 of 426 alerts matched and 291 lacked a corresponding
worksheet window. A local post hoc check ranked existing alerts by
minimum event score and missed 53 of the 131 hits at half coverage.
Here train the partition model on all detected windows, including
unmatched examples, before deciding whether to emit anything.
[Unlisted calls](../theories/failed/quiet-overlap.md) could resemble
annotation errors. Predict exact worksheet agreement only, without
inferring caller identity, hearing or behavior. No new scores seen.

## Entire groups held out twice

Pin id_bootstrap.py at cb5466deb, id_detector.py at e70c8a0ba and
id_clutter.py at 1bd77d724 by digest. Keep all [S04](../SOURCES.md#s04-may-recordings)
and [S62R](../SOURCES.md#s62r-remote-codas) hashes, file checks,
retrospective deduplication and 14 Remote recording groups. These
are proxies for encounters. Use all 33 Remote files offline including
future audio for peak selection. Never use annotated coverage to
restrict search. No threshold fitting or selection on held labels.

For each outer group G, reproduce the #1480 event filter trained
only on the other 13 groups, including its training-only scaling
and 80% training match retention rule. Assemble every four consecutive
retained peaks in G under the same span, quality and duplicate rules.
Require pooled reproduction of 45,026 raw peaks, 7,922 retained,
4,084 test windows, 592 true partitions and the original S04-trained
TLS result (131/426 at 0.80) on these exact test windows.

To create the training windows for G, hold each remaining group H
out in turn. Refit the entire event filter without G or H, using
the other 12 groups only. Apply to H and assemble as above. Reuse
the same fit for the opposite direction when H is outer. Cache only
file-local signal features and matching inputs or results keyed by
the full exclusion set and destination. Never reuse ordinary #1480
predictions on H for training the model tested on G.

Within H use #1477 one-to-one alignment within ±2 ms. Assign ABAB or
ABBA only when the four detections match four consecutive eligible
worksheet marks in order with that partition. Assign Other to every
remaining window, including unmatched detections. Train on all 13
inner predictions pooled. Omit no negative examples. Apply the same
alignment to G for evaluation only after locking predictions.

## Fixed comparison

Use #1472's unweighted three-class softmax regression, train-only
standardization, free intercept and half the summed squared slopes
as penalty. Fit timing, level and shape (TLS, original 15 features)
and TLS plus the four chronological event logits, their minimum
and their mean (TLSQ). Logits come from the corresponding excluded
fit. No identifiers or absolute timestamps enter. Both new models
emit a pairing only if its probability exceeds 0.50, requiring that
pairing to outweigh the other two outcomes combined. No tuning.
Also report both at 0.80 as a fixed threshold sensitivity.

Primary metric is pooled exact F1, twice correct alerts divided by
alerts plus all 592 true partitions. Require at least 50 TLSQ alerts
in at least five groups or report insufficient support. Require TLSQ
precision ≥50%, recall ≥15%, fewer nonmatching alerts per original
minute than #1480 and higher F1 than both #1480 and retrained TLS,
overall and on each single-group score deletion with predictions
fixed for the F1 comparisons. Otherwise retire the proposed advantage.
Report retrained TLS versus #1480 separately to distinguish training
on detected windows from adding quality features. Show group counts,
abstentions, unmatched, Other and wrong-partition errors, misses
before classification, new and lost hits, and performance without
shared-time positives as in #1477. Training overlaps across folds.
Next seek independently adjudicated continuous recordings.
