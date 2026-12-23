# Were the clicks behind a pause warning available by the decision?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory
[T02](../theories/current/shared-rhythm.md) measurement check.

We have used the May sheets before. We know [#466](https://github.com/DenisSergeevitch/whales2human/pull/466)
at `6fc6acf6`: on May 23, a pause helped rank annotated wearer returns
at onset (+.002279 nats) but hurt 250 ms earlier (−.004254).
We read its sheet 7 example, clip sensitivity and the scoring rules.
We know [#296](https://github.com/DenisSergeevitch/whales2human/pull/296)
at `5094822c` reports .9691 click F1 on that day for seed 137 and
[@vezmenov's recount](https://github.com/DenisSergeevitch/whales2human/pull/296#issuecomment-7903281722)
found repeated starts and different recall by role. We inspected
the export schema and matcher. No join to the pause decisions yet.

**Prediction.** Some original warnings on the ten warned returns have
two supporting detections only if we allow crops extending past the
decision. Zero such cases defeats the prediction. The rival is missing
detections even after the deadline. The alternative explanation for
late support is the **crop schedule** itself. #466 used annotations,
not this detector. We test a possible downstream use of the exported
predictions, not a bug in either score or a new biological response.

1. Use [Gubnitsky et al., S04](../SOURCES.md#s04-may-recordings)
   `sw143a` first sheets 1–9, 2018-05-23. This is the only day
   with published predictions separate from training by encounter.
   Exclude single-role sheets and disputed 8 as in #466. Require
   ordered marks and check opposite-role collisions ≤2 ms; rely on
   #466's file duration check. Rebuild the 75 wearer (B) and 43
   other (A) rows, 70 consecutive B waits in (.25,60] s on five
   sheets. For each ending wait use all waits in its clip at least
   as long. At equal time since B's last click, use only marks
   strictly before that instant. Repeat with the cutoff 250 ms earlier.
2. Reproduce the [published weights and warning](https://github.com/DenisSergeevitch/whales2human/pull/466/files):
   a row of A needs ≥2 marks and its latest must be between .25 s
   inclusive and 2 s exclusive in age. Any such row warns. Use the
   original counts for the base and the .781 multiplier. Check 667
   slots, 127 warnings, 35 contrasts, ten warned events and both
   gains above before interpretation. Each slot is a candidate wait
   inside one comparison; also count distinct warning marks.
3. Use only #296's [3 s crops, seed 137](https://github.com/DenisSergeevitch/whales2human/pull/296/files),
   file `seed137_per_window_disjoint_sw143a.json`, Git blob
   `0b099c77843bbcaa7e439eb0b4e54e9abea29806`, SHA-256
   `bb2698721e3af5fe7b25a5b64c2acdf8cb73839872645abdea2f66538970811e`.
   Check its 172 windows and pooled click F1 under the published
   chronological, nearest unused truth rule (≤15 ms).
4. Give the detector the correct role, row, latest mark, age test
   and all base weights. Within the same stem, allow **any** predicted
   click within 15 ms of that latest A mark and one at an earlier
   mark of that same row (distinct predictions in chronological order).
   Require both reference marks inside their respective crops,
   `[t0,t0+3)`. Allow different crops, overlapping views and reuse
   across slots. No inference cost. This optimistic check only asks
   whether evidence for that pair exists. It ignores other detections
   and does not establish that there was a pause.
5. Compare using all crops with using only those **finished by** the
   cutoff (`t0+3 ≤ cutoff`). For each, also count the ceiling with
   perfect picks inside scheduled windows. Tabulate the four counts,
   actual returns and all slots separately. For any delay give the
   earliest time both picks are available. Show a concrete case and
   the complete set of warned returns. Distinguish no coverage, no
   matching picks and late support. Repeat with ±0.15 ms on the
   crop completion test as a timestamp precision check.
6. To measure leverage, keep original B clocks, A/B history and
   candidates, remove only warnings lacking that support, and
   recompute mean log gain relative to the unchanged base. Include
   every event, each clip and each clip omission. These are deletion
   diagnostics, not implementable detector forecasts. No adjustment
   on the basis of the result. Recount independently. One reused
   date (none if omitted), unknown acoustic coverage and retrospective
   assignment preclude replication or any inference of hearing.

Replay target: `python3 -I experiments/warning_deadlines.py "$D/S04" "$JSON"`
with `xlrd==2.0.2`. Keep inputs outside the checkout.
