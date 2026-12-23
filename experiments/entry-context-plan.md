# T02 · Does the first click stand out?

@ignatnikitenko with OpenAI Codex. Exploratory. On the same seven S01
development recordings as [#1344](../theories/failed/entry-half.md) and
[#1532](../theories/failed/gap-payback.md), test whether a first mark
predicts a larger change in B's next gap than a similarly placed ongoing
mark, holding the number of intervening marks fixed at one.
[#231](../theories/failed/within-gap-phase.md) studied ongoing phase
after regular gaps. Prior outcomes and feasibility counts (131 broad,
99 phase matched) already seen. No held-out evidence or fitting.

Use the checksum-pinned original [S01](../SOURCES.md#s01-dominica-dialogues)
dialogue CSV 7228c8e. One deployment view (all its REC excerpts) per date in order 106a 114b 119a 061b
078a 085a 090a (April 16/24/29 2014 and March 2/19/26/31 2015).
Exclude all other tags, reannotations including S19A, later, partial and
uncertain dates. Group by date. At local role B's second click, let x be
its first gap. Require exactly one other-role mark A strictly inside x.
Compare first in its annotated series with later in its series. Abstain
otherwise. Count missing third marks and score survivors only. Use exact
decimal timing. Labels are retrospective. No claim about hearing.

Within REC and B role, pair entries with ongoing cases within 10% of
entry x and 0.20 of normalized position in the gap (pilot criteria).
Take shortest B onset separations first, then entry and ongoing CSV line.
No reuse of B rows. Compare absolute change |next gap − x| in ms,
entry minus ongoing. Average pairs within date then dates equally.
Report every pair, wins, ties, date means, pooled mean and deletion range.
Below 30 pairs or four dates inconclusive. Retain as candidate only for
>=1 ms excess (same scale as #1344), positive after deleting any date,
positive without phase matching and positive on rematching with same
A role and both marks >5 ms from either boundary (at least two dates
for this check, otherwise unresolved if all other guards pass).
Otherwise retire this specific prediction. Show signed changes for context.
Preplanned coda shapes, earlier activity and marking errors could explain
a difference. Independently reconstruct pairs and scores. Replay with
`python3 -I experiments/entry_context.py ../s01.csv`.
