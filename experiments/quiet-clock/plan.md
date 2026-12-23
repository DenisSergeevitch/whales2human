# T02 · Two edges of a common gap and a beat across it

2026-12-22 · @Nafarion with OpenAI Codex · Exploratory. After #1253
found fewer other starts in gaps than shifted, ask whether the labels
stop and resume together and whether one beat predicts both returns.
These are previously studied annotations (#1224, #1240, #1253).
No untouched data. #1027 and #1032 warn that co-starts and label
constraints can mimic interaction. #763 projected a midpoint at onset.

Use [pinned inputs](../onset-sources.tsv), one REC or sheet at a time.
Primary S01 seven development views only, as in [#1224](../onset-order/score.py).
Repeat separately on the S19A reannotations excluding the three
incomplete REC as in #1240, S19A 103a and S04 May launch sheets after
blank and disputed role exclusions as in #272. No cross-file joins.
A and B are distinct local labels. No verified continuous detection,
independent source or travel time. Score gaps between marks only.

## Descriptive tests at the second return

Use consecutive same-label series with positive gaps up to 12 s.
Exclude ambiguous ties and same-label overlap. Form all unordered
pairs of gaps overlapping by at least 1 s. Other roles may continue.
Count each intersection once. H1 predicts last clicks within 250 ms.
H2 predicts next starts within 250 ms.

* For each pair, slide one gap uniformly over all offsets giving
  at least 1 s overlap while preserving both lengths. Compute the
  exact alignment probability separately for each edge.
* Stronger control. Keep the two starting times. For H1 keep next
  starts too and individually substitute every valid duration from
  the same role and excerpt. For H2 keep both ends of the preceding
  series and substitute a start-to-start period. Replace one side at
  a time, including itself. Require the same gap bounds and overlap.
  Average valid candidates per side then both sides. This tests
  whether the alignment exceeds that inherited from shared starts
  and local duration or repetition habits. Report immovable cases.
  Reuse the original gap inventory including positive gaps below 1 s.
* Require at least 50 pairs on four dates and a 5 percentage point
  excess over **each** control. Check a 2 s overlap, two-label
  excerpts only and exclusion of cross-label clicks within 2 ms
  in the four rows. Keep both gaps bounded by observed starts.

## H3 · Predict a common beat before the restart

Issue after 2 s without marked clicks from either role since the later
last click. Both most recent starts must be within 1.5 s of one another.
Each needs a complete earlier same-role series with a start period
of 1.5 to 8 s. Use the latest visible mark per role. Verify by masking
the future. Censor an unfinished series, missing or ambiguous next
starts and gaps over 12 s. Score at most once per pair of preceding
series. These are selected gaps. A lack of marks cannot establish silence.

From the midpoint of the latest two starts advance by the mean of
the two preceding periods to the first beat strictly after issue.
Predict that beat for both. Compare mean absolute error across the two
returns against each role's own phase and period, a shared period
with own phases, shared phase with own periods and a simple restart
delay (training median time after issue, other S01 dates only, train
alternate views separately and use S01 for later dates). A fixed
delay can win if selecting long gaps simply resets the clock.
Require 30 pairs on four dates, improvement of 100 ms over own clocks
and positive gains over all rivals. Also issue after 4 s to challenge
persistence. Report how often a projected beat has already passed.

Average opportunities within dates, then dates equally. Report pooled
counts and deletion ranges, refitting after dropping any date or both
FORK dates. Reselect after ±2 ms on non-1 labels. Require positive
gains over controls on deletion, applicable stresses and later dates
with at least ten cases. Too few primary cases is inconclusive.
Otherwise retire a rule missing its gates. Sparse stress or later
panels leave transfer open. No discovery claim. Independently reconstruct
primary results. Run `python3 -I experiments/quiet-clock/run.py "$D" --details`
after [download](../onset_download.py) for cases, misses and exclusions.

## Diagnostic after the first run

On S01 the ending and restart excesses over substitution were 2.50
and 2.12 points. At two seconds own / shared-period only / common
errors were 961 / 899 / 925 ms. All missed a gate. Before further
analysis, check whether the advantage of borrowing a period can
arise from ordinary averaging. In the independent S01 reconstruction
keep each phase and average each own period with the median period
in other dates' eligible histories instead of the partner. Also
compare with cycling partner periods one case within excerpt and
ordered roles, report unchanged donors and show the pooled four-second
errors for leverage. These are exploratory controls on reused outcomes.
No changes to thresholds, cases or primary verdict.

The other-date median period diagnostic gave 819 ms on S01 after
2 s vs 899 ms borrowing the partner period. Check that same rule
on the already seen later panels with S01 periods only. Report the
raw intersection of the two edge hits and whether timing shifts
change case membership. These descriptive checks cannot confirm a
new predictor.
