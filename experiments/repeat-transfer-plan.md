# Which features of two calls by the same role carry into a wearer reply?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory before scoring

Test count adoption, attraction to an opening range, a distinctive final stretch and possession of the following turn. Contrast recent wearer history, rival source cues and competing clocks. Related #45, #110, #204, #298, #310, #684, #718 and #741.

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

At each untied B onset require the immediately preceding role A to
be nonfocal. In 20 s within REC require its last two starts U,V
and the preceding B start P. U and V need not be adjacent. Use
the actual latest rows, distinct untied starts. Require U,V,P
complete, U ended before V started, all three ended before B.
B is already starting, no forecast of its arrival. Report cases
where P began between U and V. For H1–3 require B complete.
Use natural logs for gaps. Each hypothesis picks different cues.

- H1 · Count adoption. Where U and V agree on click count and P
  differs, predict B copies their number instead of P's. Require
  .10 fewer absolute clicks in error than P. Rival is the rounded
  median of up to three recent complete B rows from history.
- H2 · Range attraction. When P's first gap falls outside both A
  gaps, move it one quarter in log space toward the nearer edge of
  A's range. Predict B's first gap. Require .005 lower absolute log
  error than repeating P. Rival uses the farther edge. Also report
  the fraction of B openings that actually enter the interval.
- H3 · Echo of a marked ending. Define stretch as log(last gap /
  median of all earlier gaps), ≥4 clicks per row. When both A
  stretches are positive but P's is nonpositive, forecast B's
  stretch as the mean of P's and the smaller A stretch. Require
  .01 lower absolute error than repeating P. Rival is no stretch
  (zero). Target qualification at four clicks is retrospective.
- H4 · Yielding the floor. At B onset, when A changed count across
  U,V, predict that A will resume before B can repeat. Start with
  P(B repeats) .75 if B is projected earlier and .25 if A is,
  .5 tie. Project B by B−P, A by V−U, flooring A's restart at
  decision. Halve B's odds. Require .005 less Brier loss vs those
  clocks, beating doubling B's odds. Score only if the next
  marked start belongs to A or B, untied and 0.1–8 s later.
  Do not skip other starts or B self-overlap. Abstain on a
  conflicting focal target. Compare unchanged source counts
  descriptively to challenge specificity.

No separation by morphology, depth or non-acoustic movement.
All four questions concern conditional annotated behavior.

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
`python3 -I experiments/repeat_transfer.py "$D/S19A/roles.csv" --details`.
