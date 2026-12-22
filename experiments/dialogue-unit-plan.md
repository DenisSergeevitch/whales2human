# T02 · Can the combination of two openings tell us who comes next?

Local plan, 22 December 2026 · @eugeneasib with OpenAI Codex. Exploratory.
Freeze before scoring this comparison. The records and related outcomes are
familiar from previous work. No new audio. A local commit is not public
preregistration. See S01, S19A, S06, S2L in SOURCES.md and W02.

If the same second opening plays different roles depending on the first,
then even after learning the two separate associations, their ordered pair
may improve a forecast. We test only this consequence. A successful forecast
could reflect social context or omitted history. A failure leaves other
features, actions, longer exchanges and semantic functions open.

## Acoustic test

1. Read S01. Use one fixed tag per date. Development in order is sw106a,
   sw114b, sw119a, sw061b, sw078a, sw085a, sw090a. A locked descriptive
   check uses sw091b, sw097a, sw100b, sw115b, sw133b, sw134a (six dates
   spent by F04) and sw103a only from S19A (also previously scored).
   Keep the latter tag separate in reporting. No retuning. Group by REC
   and sort by TsTo, then CSV line including header. Use exact decimal
   times reconstructed with the first nClicks-1 ICIs.
2. Apply the W02 guard 30 s before suspected release to all tags before
   comparing views. Flag role 1 if another same-date tag has a role 1 row
   of equal count with every gap differing by <2 ms. This is retrospective
   quality control, never a predictor. Keep rows as barriers. Drop a
   candidate if any of its three rows is cut, disputed, malformed or has
   a start tied with another row. One REC only. Unknown assignment and
   multipath remain. Roles are local labels.
3. A then B are consecutive, distinct roles, exactly one role 1. Start
   spacing (0,4] s. Count clicks of each in its own first 0.5 s, including
   start and endpoint. Bin into 1–2, 3–4, 5+. Decide at B start +0.5 s.
   Score only if the next row C is one of those two roles and starts
   strictly after decision and within 4 s of it. Predict 1 if C has A's
   role, 0 if B's. No dropping an intervening row to manufacture a return.
   No inference from an unmarked interval. This is a conditional task on
   annotated starts, not real-time detection. Log all exclusions in order.
4. Main rival is flexible single-opening effects with shared history.
   All forecasts see an intercept, whether A is role 1, spacing /4 and
   its square, and three counts of valid, unflagged earlier starts in
   [A-8 s,A) for A, B, others (cap at four each and divide by four).
   Fit context alone, +A, +B, +both separately, and +both and their
   interaction. Code each bin by its three indicators minus 1/3. Multiply
   the vectors by outer product for the interaction, a full 3 by 3 table
   of deviations with zero sums. Include a pooled and a signed copy
   (+ if A is role 1, else minus) of each added block, allowing effects
   to differ with role order. Minimize summed Bernoulli negative log
   likelihood in nats plus 2 times the sum of squared slopes, unpenalized
   intercept. Each training row has weight one. An intercept-only reference
   is the training fraction. No future intervals as predictors.
5. Hold out each development date in turn. Train once on all development
   dates to evaluate the later panel. Score mean log loss in bits per
   forecast within date, then give dates equal weight. Positive gain =
   separate loss minus joint loss. Report Brier and accuracy at p>=0.5
   as diagnostics. Report date gains and recompute after removing each
   training date, including all fits. Give exact whole-date sign-flip
   tail as a stability diagnostic only, folds share training and animals.
6. Require >=5 dates with >=5 cases and both target classes in each panel
   overall. Missing support makes that panel inconclusive. Require >=0.01
   bit gain (about 0.7% geometric probability improvement) in each panel,
   majority of dates positive, joint beating context and both singles,
   and positive gain on every refitted development deletion. A miss on
   supported development retires this forecast regardless of other scores.
   No model choice on the later panel.
7. Stress tests, never rescues. Repeat on earliest greedy disjoint triples
   within REC, and separately where A starts at least 0.5 s before B.
   For a decoy rotate A bins forward by one slot cyclically within REC
   and role-1 order among scored triples (last to first). Keep both real
   main effects and replace only the interaction, including in training.
   Report actually changed counts. A candidate must also beat this decoy
   and keep positive development gain in both subsets. Check representable
   effects on a balanced synthetic XOR and a main-effect-only example.
   Independently recount selections and verify main losses.
8. Diagnostic of identifiability inspired by #849. Split density at 5+
   for both voices. In each REC and role order count binary 2x2x2 tables
   permitting another allocation preserving all three two-way margins
   (including each opening vs next role). Repeat on disjoint triples.
   This checks support, not significance or the fitted three-bin model.

## External action, separate feasibility audit

Use W02's public 45-row manifest with S01 row IDs. At the tagged caller's
fifth click, will it stay below the shallow band for 20 min? Keep the
chosen view, require a clean immediately preceding different role within
4 s, with its first 0.5 s elapsed by then. No other start through click
five. Exclude release and credit flags and ties. Compare W02's published
motion forecast with the oracle ceiling for changing its decisions given
a complete pair. Require >=5 dates with a pair and errors on >=3 dates
before considering any generalizable improvement over motion. Do not fit
on these previously seen outcomes. For the opposite direction count dates
with departures and motion misses in the published S2L manifest, check
uniqueness of REC/role/fast keys. Never guess a row match. These are
feasibility bounds only. The caller is already submerged in W02. Neither
dataset documents the meaning of an exchange.
