# Do two voices correct their schedules after starting close together?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory before scoring

Measure relative separation, shared advance and a correction on the following wearer cycle. Compare with independent onset clocks and opposite or unchanged timing. Related #178, #214, #376, #409, #706 and #737.

[Shared rhythm](../theories/current/shared-rhythm.md) ·
[S19A](../SOURCES.md#s19a-retagged-deployment), reused including prior
timing tests. One tag per date, within REC. Development sw106a 114b
119a 061b 078a 085a 090a. Later sw091a 097a 100b 103a 115b 133a
134a. No fitting. B is the putative wearer, Focal 1 and local role
1. Require Focal 0 and another local number for any other role.
First flag focal claims with an equal length (≥4) focal train on
another same-day tag and every gap within 2 ms. Abstain if any
required B row is flagged. No deleting events from the timeline.
Interpret labels locally. Hearing and missing annotations unresolved.

Take adjacent A and B starts in either order, untied, at most
1.5 s apart. Each must have its own previous complete distinct,
nonoverlapping start within 12 s. Project one own period from each
current start. Decide at the second onset. Score the first respective
next starts if both untied and 0.1–8 s after decision. No skipping.
Require the two current calls complete and ended before their own
returns (retrospective eligibility). Allow intervening roles.
Clip personal projections to the scoring window for H1 and H2.

- H1 · Contraction. The next absolute separation will be half the
  separation between the two personal projections. Save ≥30 ms
  against that projected separation. Rival is retaining the current
  separation under a shared period.
- H2 · Unilateral catch-up. Only the projected laggard advances by
  half the projected separation. The mean of the two next start
  times thus advances by one quarter of the separation relative to
  the independent midpoint. Save ≥30 ms against that midpoint.
  Rival is moving the leader later instead.
- H3 · Phase correction on the following cycle. At the later of
  those returns, predict the next B start. Require first B return
  complete before its next restart. No further B may have begun.
  Require an untied B restart 0.1–8 s after this new decision. Project
  from B's return by the mean of B's last two periods. Add half
  of A-return minus B-return time. B waits longer if early. Clip
  both to the window. Save ≥30 ms against B alone. Rival applies
  the opposite sign. Check the same calculation swapping A and B
  as a role-direction diagnostic, without claiming a known A.

Show clock differences with neither initial projection clipped,
and whether either current role was still active when the other
returned. Holding the outcome pair fixed is selection on follow-up.
The targets are subsequent start times.

Each numbered prediction gets its own cases and verdict. Mean
absolute error unless stated, equal weights per contributing date.
Require ≥15 cases on ≥3 development dates for a directional decision,
else inconclusive. A supported miss of the specified margin versus
the baseline retires that update. For a positive candidate also
require positive saving omitting each development date, beating the
specified rival on shared cases and positive saving on ≥8 cases
across ≥2 later dates. Failure on a supported guard rejects stability.
Missing guard support alone leaves success unresolved. These are
exploratory decision rules without independent-trial p-values.
Report exclusions, examples, earliest row-disjoint sets and removing
cases with any selected mark within 2 ms of a different row on the
same tag. Verify primary cases independently. Replay
`python3 -I experiments/paired_clocks.py "$D/S19A/roles.csv" --details`.
