# One frozen prediction per unseen batch

This is a synthetic rehearsal for [issue #1618](https://github.com/DenisSergeevitch/whales2human/issues/1618).
It makes no live reservations and grants no data access. The [encounter
register](encounter-register.md) checks a local split. Two contributors can
pass that check on separate copies and still request the same observations.

## Steward procedure

1. **Screen privately.** One steward keeps the authoritative inventory outside
   the repository. Link tags, dates, channels, excerpts and reannotations to
   the same encounter groups. Keep shared dates together and join recordings
   across midnight. Check prior use, development data, open drafts and
   reservations. Hold any uncertain link. Agree in advance which
   [feasibility facts](../theories/current/paired-data.md#blinded-inventory)
   may be shared. Withhold outcomes and private identifiers.
2. **Freeze in the draft PR.** Record the prediction and rival baseline,
   eligibility and exclusions, minimum usable sample, primary metric, decision
   rule and exact permitted aggregates. Link immutable plan and code revisions
   by full commit and path. Agree on the permitted outputs with the holder.
3. **Reserve serially.** The steward rechecks every group against the latest
   inventory, one request at a time. If any group overlaps prior use or an
   existing reservation, decline the whole request. Otherwise save the
   entire reservation before considering another.
   Keep the private group-to-batch mapping with the steward. Use a random
   opaque batch ID unrelated to dates or filenames. A draft alone reserves
   nothing.
4. **Account for every attempt.** Append decisions in the draft with time,
   batch ID, PR, frozen revisions and status. Retain refusals, setup failures,
   negative and inconclusive results. After a setup failure, only the identical
   request may retry, and only with verified evidence that scoring never
   started **and** no outcome was accessed. If uncertain, retire the batch.
5. **Consume before scoring.** The steward reviews the frozen code and its
   outputs, and records consumption durably before any outcome access or
   scoring. Only the holder runs the approved analysis in isolation under
   the source terms. Even a crash or missing score leaves the batch consumed.
   Release only agreed aggregates and the verdict. An independent replay
   checks reproducibility. A revised prediction needs fresh encounters.

## Private inventory

For a manual rehearsal the steward can keep one row per group outside
the public tree. These two example rows are invented. The first is a
snapshot just after approval, before any scoring.

```csv
group,views,state,batch,draft,plan,code
a,tag excerpt retagged,reserved,Q7,mock-A,P1,score_v1
d,fourth,available,,,,
```

Keep the dated decision history separately. Save all rows for one batch
together under a single writer. After an interrupted update, hold the
affected groups until the history and inventory agree. Never merge two
independently edited copies. This private worksheet is distinct from
the public register and the feasibility screen.

## Mock public record

Run the [standalone rehearsal](blinded_pilot.py) from the repository root.

```sh
python3 -I tools/blinded_pilot.py
```

The mock drafts and revision labels below refer to this document and script
at the same Git revision. Use the commit permalink for both files when
reporting a run. **P1** predicts 1 against a constant 0 on one
fabricated binary outcome per group. Exclude missing outcomes. Fewer than
three eligible groups is inconclusive. The primary metric is accuracy and
only strictly higher accuracy passes. [`score_v1`](blinded_pilot.py)
releases only the verdict. P2 proposes accepting a tie. Its proposed code
label is `score_v2`. The steward rejects the request before implementation.

| Batch | Draft | Plan / code | Decisions in order |
| --- | --- | --- | --- |
| Q7 | mock-A | P1 / score_v1 | Reserved, setup failed, retry cleared, consumed, failed |
| — | mock-B | P1 / score_v1 | Overlapping request declined despite a stale copy showing availability |
| — | mock-C | P1 / score_v1 | Prior development use declined |
| — | mock-D | P1 / score_v1 | Uncertain overlap held |
| — | mock-A | P2 / score_v2 | Revised rule on a different annotation declined |
| R8 | mock-B | P1 / score_v1 | Disjoint request reserved, consumed, no score |
| Y2 | mock-E | P1 / score_v1 | Reserved, setup failed, access uncertain, consumed |

The only real example is the public `dm119` development group in
[encounters.csv](encounters.csv). The script prints the ordered event log.
Its single in-memory inventory resets each run. It cannot provide durable
storage, coordinate separate processes or verify a steward's attestation.
