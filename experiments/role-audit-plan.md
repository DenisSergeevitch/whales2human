# Can two tags both claim the same opening? · @nickspopov

Exploratory source audit, not a new behavioral forecast. Before any new scoring:
read launch work, #14 (45 double credits in 273 links by four gaps), #15
(own vs other count), S01 roles and timestamps in that earlier analysis.
No claim to independent dates. Is the shortcut “1 always means this tag's
wearer” coherent even across a run of distinctive, independently timed calls?
If not, which published forecast inputs actually collide? W02 predicts 20 min
away at click five; W03 compares starts within 1.5 s; #15 predicts the next
marked wearer's 500 ms count up to 8 s after the other voice. Audit credit
only, not outcomes or selection. No silent relabeling or rescoring.

Use [S01](../SOURCES.md#s01-dominica-dialogues) development dates only,
all same-day tag pairs. Require >=5 clicks, equal length, positive gaps,
every corresponding gap within 1 ms inclusive, unique partner in each
direction across that tag pair all day. No role or time in this match.
For each pair count mutually unique links within ±100 ms of each candidate
clock offset (right minus left start). Require >=5 in densest neighborhood;
use its median offset (tie: smallest center). Score within ±100 ms of median.
Compare 20 displaced centers (±1 through ±10 s). Withhold conflicting marks
(any click within 2 ms of a different annotated train on its tag) for the
strict test. Count one physical candidate once across views; report ambiguous
multi-tag components separately. No fitting of a forecast. Peak selection
favors real links; decoys are diagnostics, not significance tests.

Primary counterexample: at least three strict double-1 links for one tag pair
within 60 s, distinct gap vectors, with start offsets spanning <=20 ms,
and more such triples than at every displaced center. A common pattern or
chance pairing is the rival; exact duplicated annotation is not independent
acoustic evidence. Report whether any triple survives requiring each link's
gaps to differ measurably (at least one gap differs by >=0.1 ms). Without
a qualifying run, inconclusive. Even one valid contradiction is conditional
on two distinct wearers and matching direct events. Never infer which is wrong.
Show all links, date counts, remove the dominant date and tighten to 0.5 ms.

Intersect double credits with the W02 manifest, W03 event rows and #15
triples (regenerate using pinned commit 7912d41 on the contributor fork).
Report missing support separately; no match cannot verify identity. No training,
no spent dates, no animal contact. Independently recount key cases.

Replay: `python3 -I experiments/role_audit.py "$D/S01/sperm-whale-dialogues.csv" --rows`
with the [pinned download](README.md#start-with-one-file). Include optional
#15 row input for that intersection. No external files committed.

## Follow-up after primary results: could a local renumbering fix this?

42 strict double credits among 225 links; 37 on 29 April. Saw role pairs
1/1 and 2/1 in nearby links there. A constant relabeling could explain a
shared role number. It cannot change whether two successive calls keep or
switch roles. Test that invariant, exploratory, before counting transitions.

Use the strict matches above. Require the same two trains to be consecutive
in both full tag timelines (all roles and lengths), same order, same REC
within each view, no start tie, first train finished before the next start,
start separation <=8 s on both. Compare equality of successive Whale labels
within each view. Report the full 2x2 by date and discordant lines. One
mismatch refutes reconciliation by a fixed one-to-one relabeling within
those excerpts, conditional on correct links. Report a stricter check with
both gap-vector errors <=0.5 ms, both >=0.1 ms, and a margin of >=100 ms
between trains. If none qualify, leave this stricter test inconclusive.
No mismatches does not establish identity. Do not select a new cutoff.
